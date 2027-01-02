import os
from pathlib import Path

from langchain_chroma import Chroma
from app.services.embedding_service import get_embedding_model


DEFAULT_DB_PATH = Path(__file__).resolve().parents[2] / "chroma_db"

DB_PATH = Path(
    os.getenv("CHROMA_DB_PATH", str(DEFAULT_DB_PATH))
).expanduser()

COLLECTION_NAME = "documents"

# Keep the active collection pointer outside the ChromaDB directory.
ACTIVE_COLLECTION_FILE = DB_PATH.parent / (
    f"{DB_PATH.name}_active_collection.txt"
)


def create_vector_store(chunks, collection_name):
    """Create and populate a separate collection for a new document."""

    if not chunks:
        raise ValueError("No document chunks available for indexing.")

    DB_PATH.mkdir(parents=True, exist_ok=True)

    embeddings = get_embedding_model()

    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=str(DB_PATH),
        collection_name=collection_name
    )

    total_chunks = vector_store._collection.count()

    print("Collection created:", collection_name)
    print("Chunks indexed:", total_chunks)

    return vector_store


def set_active_collection(collection_name):
    """Switch to the new collection only after successful indexing."""

    ACTIVE_COLLECTION_FILE.parent.mkdir(parents=True, exist_ok=True)

    temp_file = ACTIVE_COLLECTION_FILE.with_suffix(".tmp")
    temp_file.write_text(collection_name, encoding="utf-8")

    # Atomic replacement of the active collection pointer.
    os.replace(temp_file, ACTIVE_COLLECTION_FILE)

    print("Active collection switched to:", collection_name)


def get_vector_store():
    """Load the currently active document collection."""

    if not ACTIVE_COLLECTION_FILE.exists():
        raise ValueError("No document has been uploaded yet.")

    collection_name = ACTIVE_COLLECTION_FILE.read_text(
        encoding="utf-8"
    ).strip()

    if not collection_name:
        raise ValueError("Active document collection is not configured.")

    if not DB_PATH.exists():
        raise ValueError("Vector database does not exist.")

    return Chroma(
        persist_directory=str(DB_PATH),
        embedding_function=get_embedding_model(),
        collection_name=collection_name
    )