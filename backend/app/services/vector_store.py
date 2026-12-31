
from pathlib import Path
import shutil

from langchain_chroma import Chroma
from app.services.embedding_service import get_embedding_model


DB_PATH = Path(__file__).resolve().parents[2] / "chroma_db"
COLLECTION_NAME = "documents"


def clear_vector_store():
    """
    Remove all previously indexed document data.
    """

    if DB_PATH.exists():
        shutil.rmtree(DB_PATH)

    print("Previous ChromaDB data cleared.")


def create_vector_store(chunks):
    """
    Create a fresh vector database for the latest upload.
    """

    if not chunks:
        raise ValueError("No document chunks available for indexing.")

    embeddings = get_embedding_model()

    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=str(DB_PATH),
        collection_name=COLLECTION_NAME
    )

    print("Fresh document indexed successfully.")
    print("Total indexed chunks:", vector_store._collection.count())

    return vector_store


def get_vector_store():

    if not DB_PATH.exists():
        raise ValueError("No document has been uploaded yet.")

    return Chroma(
        persist_directory=str(DB_PATH),
        embedding_function=get_embedding_model(),
        collection_name=COLLECTION_NAME
    )
