import requests
from app.config import settings


def generate_answer(question: str, context: str) -> str:
    prompt = f"""You are a helpful question-answering assistant.
Answer the question using ONLY the supplied document context.
If the context does not contain the answer, say:
"I could not find that information in the uploaded document."

DOCUMENT CONTEXT:
{context}

QUESTION:
{question}

ANSWER:"""

    url = f"{settings.ollama_base_url.rstrip('/')}/api/generate"
    try:
        response = requests.post(
            url,
            json={
                "model": settings.ollama_model,
                "prompt": prompt,
                "stream": False,
            },
            timeout=180,
        )
        response.raise_for_status()
    except requests.RequestException as exc:
        raise RuntimeError(
            "Could not connect to Ollama. Start Ollama and confirm the model is installed."
        ) from exc

    answer = response.json().get("response", "").strip()
    if not answer:
        raise RuntimeError("Ollama returned an empty response.")
    return answer
