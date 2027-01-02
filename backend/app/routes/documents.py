import os
import shutil
import uuid
import traceback
from pathlib import Path

from fastapi import APIRouter, UploadFile, File, HTTPException

from app.services.document_processor import process_document
from app.services.vector_store import (
    create_vector_store,
    set_active_collection
)

router = APIRouter()

DEFAULT_UPLOAD_DIR = Path(__file__).resolve().parents[2] / "uploads"

UPLOAD_DIR = Path(
    os.getenv("UPLOAD_DIR", str(DEFAULT_UPLOAD_DIR))
).expanduser()

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@router.post("/upload")
def upload_document(file: UploadFile = File(...)):

    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported."
        )

    document_id = str(uuid.uuid4())
    file_path = UPLOAD_DIR / f"{document_id}.pdf"

    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        print("Processing PDF:", file.filename)
        print("Document ID:", document_id)

        chunks = process_document(str(file_path))

        if not chunks:
            raise ValueError("No readable content found in PDF.")

        for chunk in chunks:
            chunk.metadata["document_id"] = document_id
            chunk.metadata["file_name"] = file.filename

        # Create a separate collection for this PDF.
        collection_name = f"doc_{document_id.replace('-', '')}"

        vector_store = create_vector_store(
            chunks,
            collection_name
        )

        total_chunks = vector_store._collection.count()

        if total_chunks != len(chunks):
            raise ValueError(
                "Indexed chunk count does not match expected chunk count."
            )

        # Switch active collection only after indexing succeeds.
        set_active_collection(collection_name)

        return {
            "success": True,
            "message": "PDF uploaded and indexed successfully.",
            "document_id": document_id,
            "file_name": file.filename,
            "total_chunks": total_chunks
        }

    except Exception as error:
        print("Upload error:", repr(error))
        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail="Document processing or indexing failed."
        )

    finally:
        file.file.close()