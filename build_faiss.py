
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
FAQ_DIR = BASE_DIR / "data" / "faq_docs"
FAISS_DIR = BASE_DIR / "data" / "faiss"

EMBEDDING_MODEL = os.getenv(
    "EMBEDDING_MODEL",
    "text-embedding-3-small"
)


def build_faiss_index():

    if not os.getenv("OPENAI_API_KEY"):
        raise ValueError("OpenAI API key is missing.")

    files = sorted(FAQ_DIR.glob("*.md"))

    if not files:
        raise FileNotFoundError("No FAQ documents found.")

    documents = []

    print("=" * 55)
    print("ECOMMERCE FAQ - FAISS KNOWLEDGE BASE")
    print("=" * 55)

    for file in files:

        content = file.read_text(encoding="utf-8")

        if not content.strip():
            continue

        documents.append(
            Document(
                page_content=content,
                metadata={
                    "source": file.name,
                    "category": file.stem
                }
            )
        )

        print(f"Loaded: {file.name}")

    if not documents:
        raise ValueError("All FAQ documents are empty.")

    print(f"\nTotal documents loaded: {len(documents)}")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=120,
        separators=["\n## ", "\n\n", "\n", " ", ""]
    )

    chunks = splitter.split_documents(documents)

    print(f"Total text chunks: {len(chunks)}")
    print(f"Embedding model: {EMBEDDING_MODEL}")

    embeddings = OpenAIEmbeddings(
        model=EMBEDDING_MODEL
    )

    print("\nCreating FAISS vector database...")

    vector_store = FAISS.from_documents(
        chunks,
        embeddings
    )

    FAISS_DIR.mkdir(parents=True, exist_ok=True)

    vector_store.save_local(str(FAISS_DIR))

    print("\nFAISS index created successfully.")
    print(f"Saved location: {FAISS_DIR}")
    print(f"Total vectors: {vector_store.index.ntotal}")
    print("=" * 55)


if __name__ == "__main__":
    build_faiss_index()
