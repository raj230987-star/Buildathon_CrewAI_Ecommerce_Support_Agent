
import os
from pathlib import Path
from functools import lru_cache

from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
FAISS_DIR = BASE_DIR / "data" / "faiss"

EMBEDDING_MODEL = os.getenv(
    "EMBEDDING_MODEL",
    "text-embedding-3-small"
)


@lru_cache(maxsize=1)
def load_vector_store():

    if not (FAISS_DIR / "index.faiss").exists():
        raise FileNotFoundError(
            "FAISS index not found. Run build_faiss.py first."
        )

    embeddings = OpenAIEmbeddings(
        model=EMBEDDING_MODEL
    )

    # Load only the trusted index generated locally.
    vector_store = FAISS.load_local(
        str(FAISS_DIR),
        embeddings,
        allow_dangerous_deserialization=True
    )

    return vector_store


def faq_rag_search(query: str, k: int = 3) -> dict:
    """Retrieve relevant ecommerce FAQ information."""

    query = query.strip()

    if not query:
        return {
            "success": False,
            "message": "Please enter a valid question."
        }

    try:

        vector_store = load_vector_store()

        results = vector_store.similarity_search_with_score(
            query,
            k=max(1, min(k, 5))
        )

        matches = []

        for document, score in results:

            matches.append({
                "content": document.page_content,
                "source": document.metadata.get(
                    "source", "Unknown"
                ),
                "category": document.metadata.get(
                    "category", "General"
                ),
                "distance_score": round(float(score), 4)
            })

        sources = sorted({
            item["source"] for item in matches
        })

        return {
            "success": True,
            "query": query,
            "total_results": len(matches),
            "results": matches,
            "sources": sources
        }

    except Exception as error:

        return {
            "success": False,
            "message": f"FAQ search failed: {error}"
        }
