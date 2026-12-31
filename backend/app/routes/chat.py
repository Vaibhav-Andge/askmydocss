
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services.rag_service import ask_question

router = APIRouter()


class ChatRequest(BaseModel):
    question: str = Field(min_length=2, max_length=2000)


@router.post("/chat")
def chat(request: ChatRequest):
    try:
        result = ask_question(request.question)

        return {
            "success": True,
            "question": request.question,
            "answer": result["answer"],
            "sources": result["sources"]
        }

    except Exception as error:
        print("Chat API error:", repr(error))
        raise HTTPException(
            status_code=500,
            detail="Unable to generate an answer. Please check the backend logs."
        )
