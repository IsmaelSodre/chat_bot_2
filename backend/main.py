"""
FastAPI Application - Microsoft Agent Framework
API REST para Chatbot usando Microsoft Agent Framework + Gemini AI + CSV (Vendas)
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from models.schemas import (
    ChatRequest,
    ChatResponse,
    Message,
    ConversationListItem,
    HealthCheck
)
from services.conversation_service import ConversationService
from database.connection import init_database
from typing import List
import os
import json
from dotenv import load_dotenv
import asyncio
from contextlib import asynccontextmanager

load_dotenv()

# Lifespan manager para substituir @app.on_event
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    global conversation_service
    print("\n" + "=" * 70)
    print("   CHATBOT AGENT SYSTEM - Microsoft Agent Framework + Gemini + CSV")
    print("=" * 70)
    print(" Inicializando componentes:")
    print("   • Banco de Dados MySQL")
    print("   • Microsoft Agent Framework")
    print("   • Gemini AI Integration")
    print("   • Agente CSV Inteligente (VendasAgent)")
    print()

    try:
        init_database()
        print("   ✅ Banco de dados inicializado com sucesso.")
    except Exception as e:
        print(f"   ❌ Erro ao inicializar database: {e}")
        yield
        return

    try:
        conversation_service = ConversationService()
        print("   ✅ Serviço de conversa iniciado com sucesso.")
    except Exception as e:
        print(f"   ❌ Erro ao inicializar ConversationService: {e}")
        yield
        return

    print("\n✅ Sistema pronto! Endpoints disponíveis:")
    print("   • GET  /                   → Health check")
    print("   • POST /api/chat/start     → Nova conversa")
    print("   • POST /api/chat/{id}      → Continuar conversa")
    print("   • GET  /api/chat           → Listar conversas")
    print("   • GET  /api/chat/{id}      → Histórico")
    print("=" * 70 + "\n")
    
    yield
    # Shutdown
    print("\n🔴 Encerrando aplicação...")

app = FastAPI(
    title="Chatbot Agent System",
    description="Sistema conversacional usando Microsoft Agent Framework + Gemini API + CSV Inteligente",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan  # Adicionado lifespan moderno
)

# Configuração CORS
cors_origins = os.getenv("CORS_ORIGINS", "http://localhost:8080,http://localhost:3000").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

conversation_service = None

@app.get("/", response_model=HealthCheck)
async def root():
    return {
        "status": "online",
        "message": "Chatbot Agent System API",
        "framework": "Microsoft Agent Framework",
        "version": "1.0.0"
    }

@app.get("/api/chat", response_model=List[ConversationListItem])
async def get_conversations():
    try:
        if conversation_service is None:
            raise HTTPException(status_code=500, detail="Serviço não inicializado")
        return conversation_service.get_user_conversations()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/chat/{conversation_id}", response_model=List[Message])
async def get_conversation_history(conversation_id: str):
    try:
        if conversation_service is None:
            raise HTTPException(status_code=500, detail="Serviço não inicializado")
        messages = conversation_service.get_conversation_history(conversation_id)
        if not messages:
            raise HTTPException(status_code=404, detail="Conversa não encontrada")
        return messages
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/chat/{conversation_id}")
async def delete_conversation(conversation_id: str):
    try:
        if conversation_service is None:
            raise HTTPException(status_code=500, detail="Serviço não inicializado")
        conversation_service.delete_conversation(conversation_id)
        return {"status": "ok"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/chat/start", response_model=ChatResponse)
async def start_conversation(request: ChatRequest):
    try:
        if conversation_service is None:
            raise HTTPException(status_code=500, detail="Serviço não inicializado")
        result = await conversation_service.start_new_conversation(request.message)
        return ChatResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/chat/{conversation_id}", response_model=ChatResponse)
async def continue_conversation(conversation_id: str, request: ChatRequest):
    try:
        if conversation_service is None:
            raise HTTPException(status_code=500, detail="Serviço não inicializado")
        result = await conversation_service.continue_conversation(conversation_id, request.message)
        return ChatResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=5000, reload=True)