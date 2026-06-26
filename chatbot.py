from fastapi import APIRouter
from pydantic import BaseModel

from backend.services.chatbot_service import ask_ai

router = APIRouter(prefix="/chatbot", tags=["AI Chatbot"])


class ChatRequest(BaseModel):
    question: str


@router.post("/ask")
def chatbot(request: ChatRequest):
    answer = ask_ai(request.question)
    return {
        "answer": answer
    }