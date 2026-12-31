
from pathlib import Path
import shutil

from langchain_chroma import Chroma
from app.services.embedding_service import get_embedding_model


DB_PATH = Path(__file__).resolve().parents[2] / "chroma_db"
COLLECTION_NAME = "documents"


def clear_vector_store():
    """
    Remove previously indexed document data.
    """

    if DB_PATH.exists():
        shutil.rmtree(DB_PATH)

    print("Previous ChromaDB data cleared.")


def create_vector_store(chunks):
    """
    Create a vector database from document chunks.
    """

    if not chunks:
        raise ValueError("No document chunks available for indexing.")

    print("\n========== VECTOR STORE ==========")
    print("Initializing embedding model...")

    embeddings = get_embedding_model()

    print("Embedding model initialized.")
    print("Creating ChromaDB collection...")
    print("Chunks to index:", len(chunks))

    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=str(DB_PATH),
        collection_name=COLLECTION_NAME
    )

    total_chunks = vector_store._collection.count()

    print("Vector store created successfully.")
    print("Total indexed chunks:", total_chunks)
    print("==================================\n")

    return vector_store


def get_vector_store():
    """
    Load the existing ChromaDB collection.
    """

    if not DB_PATH.exists():
        raise ValueError("No document has been uploaded yet.")

    return Chroma(
        persist_directory=str(DB_PATH),
        embedding_function=get_embedding_model(),
        collection_name=COLLECTION_NAME
    )
