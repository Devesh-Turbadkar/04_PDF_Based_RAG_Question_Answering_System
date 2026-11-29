from sqlalchemy.orm import Session
from app.config import settings
from app.services.embeddings import embedding_service
from app.services.vector_store import retrieve_similar_chunks
from app.services.ollama_client import generate_answer


def answer_question(db: Session, question: str) -> tuple[str, list[dict]]:
    query_vector = embedding_service.embed_query(question)
    matches = retrieve_similar_chunks(db, query_vector, settings.top_k)

    if not matches:
        return (
            "No document content is available yet. Upload a PDF before asking a question.",
            [],
        )

    context = "\n\n".join(
        f"[Source: {item['filename']}, chunk {item['chunk_index']}]\n{item['content']}"
        for item in matches
    )
    answer = generate_answer(question, context)
    return answer, matches
