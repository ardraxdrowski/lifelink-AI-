from fastapi import APIRouter, Depends, Request, Form
from fastapi.responses import PlainTextResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel
from database import get_db
from bot.handler import handle_incoming_message
from middleware.auth import get_current_user
from models.user import User

router = APIRouter(prefix="/bot", tags=["bot"])


class ChatMessage(BaseModel):
    message: str
    phone:   str = ""


class ChatResponse(BaseModel):
    reply: str
    role:  str


@router.post("/chat", response_model=ChatResponse)
def web_chat(payload: ChatMessage, db: Session = Depends(get_db),
             current_user: User = Depends(get_current_user)):
    phone  = current_user.phone or payload.phone or f"web_{str(current_user.id)[:8]}"
    result = handle_incoming_message(phone=phone, message=payload.message, db=db, source="web")
    return ChatResponse(reply=result["reply"], role=result["role"])


@router.post("/sms", response_class=PlainTextResponse)
async def sms_webhook(From: str = Form(...), Body: str = Form(...), db: Session = Depends(get_db)):
    result = handle_incoming_message(phone=From, message=Body, db=db, source="sms")
    return f'<?xml version="1.0" encoding="UTF-8"?><Response><Message>{result["reply"][:160]}</Message></Response>'