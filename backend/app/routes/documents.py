
from fastapi import APIRouter, UploadFile, File, HTTPException
from pathlib import Path
import shutil
import uuid
import traceback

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

    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported."
        )

    document_id = str(uuid.uuid4())
    file_path = UPLOAD_DIR / f"{document_id}.pdf"

    try:
        # Step 1: Save uploaded PDF
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        print("\n========== DOCUMENT UPLOAD ==========")
        print("File name:", file.filename)
        print("Document ID:", document_id)

        # Step 2: Extract and split PDF content
        chunks = process_document(str(file_path))

        if not chunks:
            raise ValueError("No readable content found in PDF.")

        print("Total chunks:", len(chunks))

        # Step 3: Add document metadata
        for chunk in chunks:
            chunk.metadata["document_id"] = document_id
            chunk.metadata["file_name"] = file.filename

        # Step 4: Create vector store
        # NOTE: Current implementation clears the old store first.
        clear_vector_store()

        vector_store = create_vector_store(chunks)

        # Step 5: Return upload response
        total_chunks = vector_store._collection.count()

        print("Successfully indexed:", total_chunks)
        print("=====================================\n")

        return {
            "success": True,
            "message": "PDF uploaded and indexed successfully.",
            "document_id": document_id,
            "file_name": file.filename,
            "total_chunks": total_chunks
        }

    except Exception as error:

        print("\n========== FULL UPLOAD ERROR ==========")
        print("Error:", repr(error))
        traceback.print_exc()
        print("=======================================\n")

        raise HTTPException(
            status_code=500,
            detail=f"Document processing or indexing failed: {str(error)}"
        )

    finally:
        file.file.close()

        # Remove temporary uploaded PDF after processing
        if file_path.exists():
            file_path.unlink()

