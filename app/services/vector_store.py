from sqlalchemy import text
from sqlalchemy.orm import Session

from app.models import Document, DocumentChunk


def save_document_chunks(
    db: Session,
    filename: str,
    total_pages: int,
    chunks: list[str],
    embeddings: list[list[float]]
) -> Document:

    # Create document record
    # total_pages belongs to Document
    document = Document(
        filename=filename,
        total_pages=total_pages
    )

    db.add(document)
    db.flush()

    # Create individual document chunks
    rows = [
        DocumentChunk(
            document_id=document.id,
            chunk_index=index,
            content=chunk,
            embedding=embedding
        )
        for index, (chunk, embedding) in enumerate(
            zip(chunks, embeddings)
        )
    ]

    db.add_all(rows)
    db.commit()
    db.refresh(document)

    return document


def retrieve_similar_chunks(
    db: Session,
    query_embedding: list[float],
    top_k: int
) -> list[dict]:

    sql = text("""
        SELECT
            dc.content,
            dc.chunk_index,
            d.filename,
            dc.embedding <=> CAST(:embedding AS vector) AS distance
        FROM document_chunks AS dc
        JOIN documents AS d ON d.id = dc.document_id
        ORDER BY dc.embedding <=> CAST(:embedding AS vector)
        LIMIT :top_k
    """)

    result = db.execute(
        sql,
        {
            "embedding": str(query_embedding),
            "top_k": top_k
        }
    ).mappings().all()

    return [dict(row) for row in result]