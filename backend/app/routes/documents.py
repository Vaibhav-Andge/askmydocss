
from fastapi import APIRouter, UploadFile, File, HTTPException
from pathlib import Path
import shutil
import uuid

from app.services.document_processor import process_document
from app.services.vector_store import (
    clear_vector_store,
    create_vector_store
)

router = APIRouter()

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)


@router.post("/upload")
def upload_document(file: UploadFile = File(...)):

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported."
        )

    document_id = str(uuid.uuid4())
    file_path = UPLOAD_DIR / f"{document_id}.pdf"

    try:
        # Save uploaded PDF
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Extract and chunk the new PDF
        chunks = process_document(str(file_path))

        if not chunks:
            raise ValueError("No readable content found in PDF.")

        # Add document metadata
        for chunk in chunks:
            chunk.metadata["document_id"] = document_id
            chunk.metadata["file_name"] = file.filename

        # Clear previous indexed data
        clear_vector_store()

        # Index only the newly uploaded PDF
        vector_store = create_vector_store(chunks)

        return {
            "success": True,
            "message": "Previous document cleared. New PDF indexed successfully.",
            "document_id": document_id,
            "file_name": file.filename,
            "total_chunks": vector_store._collection.count()
        }

    except Exception as error:
        print("Upload error:", repr(error))

        raise HTTPException(
            status_code=500,
            detail="Document processing or indexing failed."
        )

    finally:
        file.file.close()
