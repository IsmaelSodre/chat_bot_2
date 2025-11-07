# models/schemas.py
"""
Schemas Pydantic - Modelos de Dados
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List

class ChatRequest(BaseModel):
    """
    Requisição de mensagem do usuário
    """
    message: str = Field(..., min_length=1, max_length=2000, description="Mensagem do usuário")

class ChatResponse(BaseModel):
    """
    Resposta do chatbot
    """
    conversation_id: str = Field(..., description="UUID da conversa")
    response: str = Field(..., description="Resposta gerada pelo agente de IA")
    title: Optional[str] = Field(None, description="Título da conversa (apenas na criação)")

class Message(BaseModel):
    """
    Mensagem individual do Thread
    """
    message_id: int
    conversation_id: str
    role: str = Field(..., pattern="^(user|assistant)$")
    content: str
    tokens_used: int = 0
    created_at: datetime

class ConversationListItem(BaseModel):
    """
    Item de lista de conversas
    """
    conversation_id: str
    title: str
    updated_at: datetime

class HealthCheck(BaseModel):
    """
    Health check da API
    """
    status: str = "online"
    message: str
    framework: str = "Microsoft Agent Framework"
    version: str = "1.0.0"
