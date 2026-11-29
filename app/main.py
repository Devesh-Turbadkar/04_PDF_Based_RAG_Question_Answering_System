from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI, Depends, File, UploadFile, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import text, select, func, delete
from sqlalchemy.orm import Session

from app.config import settings
from app.database import Base, engine, get_db
from app.models import Document, DocumentChunk
from app.schemas import ChatRequest, ChatResponse, SourceItem, DocumentItem
from app.services.pdf_reader import extract_pdf_text
from app.services.chunking import split_into_chunks
from app.services.embeddings import embedding_service
from app.services.vector_store import save_document_chunks
from app.services.rag import answer_question


@asynccontextmanager
async def lifespan(app: FastAPI):
    # PostgreSQL must have the pgvector extension installed.
    with engine.begin() as connection:
        connection.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        Base.metadata.create_all(bind=connection)
    yield


app = FastAPI(title=settings.app_name, version="1.0.0", lifespan=lifespan)
ROOT = Path(__file__).resolve().parent
app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")
templates = Jinja2Templates(directory=ROOT / "templates")


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/health")
def health():
    return {"status": "ok", "application": settings.app_name}


@app.post("/api/documents/upload", response_model=DocumentItem)
async def upload_document(
    file: UploadFile = File(...), db: Session = Depends(get_db)
):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Please upload a PDF file.")

    pdf_bytes = await file.read()

    if not pdf_bytes:
        raise HTTPException(status_code=400, detail="The uploaded file is empty.")

    if len(pdf_bytes) > 15 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Maximum PDF size is 15 MB.")

    try:
        # 1. Extract PDF text and count pages
        text_content, total_pages = extract_pdf_text(pdf_bytes)

        # 2. Split extracted text into chunks
        chunks = split_into_chunks(
            text_content,
            settings.chunk_size,
            settings.chunk_overlap
        )

        # 3. Generate embeddings
        vectors = embedding_service.embed_texts(chunks)

        # 4. Save document, page count and chunks in PostgreSQL
        document = save_document_chunks(
            db=db,
            filename=file.filename,
            total_pages=total_pages,  # NEW
            chunks=chunks,
            embeddings=vectors
        )

    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    except Exception as exc:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Could not process PDF: {exc}"
        ) from exc

    # 5. Return uploaded document information
    return DocumentItem(
        id=document.id,
        filename=document.filename,
        chunk_count=len(chunks),
        created_at=document.created_at.isoformat(),
    )


@app.get("/api/documents", response_model=list[DocumentItem])
def list_documents(db: Session = Depends(get_db)):
    documents = db.execute(
        select(
            Document.id,
            Document.filename,
            Document.created_at,
            func.count(DocumentChunk.id).label("chunk_count"),
        )
        .outerjoin(DocumentChunk, Document.id == DocumentChunk.document_id)
        .group_by(Document.id)
        .order_by(Document.created_at.desc())
    ).all()
    return [
        DocumentItem(
            id=row.id,
            filename=row.filename,
            chunk_count=row.chunk_count,
            created_at=row.created_at.isoformat(),
        )
        for row in documents
    ]


@app.post("/api/chat", response_model=ChatResponse)
def chat(payload: ChatRequest, db: Session = Depends(get_db)):
    try:
        answer, matches = answer_question(db, payload.question)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Question processing failed: {exc}") from exc

    sources = [
        SourceItem(
            filename=item["filename"],
            chunk_index=item["chunk_index"],
            excerpt=item["content"][:240],
        )
        for item in matches
    ]
    return ChatResponse(answer=answer, sources=sources)

@app.delete("/api/documents/{document_id}")
def delete_document(document_id: int, db: Session = Depends(get_db)):

    document = db.get(Document, document_id)

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    # First delete all chunks belonging to this PDF
    db.execute(
        delete(DocumentChunk).where(
            DocumentChunk.document_id == document_id
        )
    )

    # Then delete the PDF's database record
    db.delete(document)

    db.commit()

    return {"message": "Document deleted successfully"}
