# agents/memory_agent.py
"""
Memory Agent - Microsoft Agent Framework
Agente responsável por gerenciar o Thread (contexto conversacional)
Implementa o Context Provider (janela deslizante) usando MySQL Repository.
"""
from typing import List, Dict, Optional
import os
from database.repository import ConversationRepository

class MemoryAgent:
    """
    Agente de Memória usando Thread do Microsoft Agent Framework
    """

    def __init__(self, agent_name: str = "MemoryProvider"):
        self.repository = ConversationRepository()
        self.agent_name = agent_name
        self.max_context_messages = int(os.getenv("MAX_CONTEXT_MESSAGES", "10"))
        print(f"   Agente '{self.agent_name}' inicializado")
        print(f"   Janela de contexto: {self.max_context_messages} mensagens")

    def get_thread_context(
        self,
        conversation_id: str,
        max_messages: Optional[int] = None
    ) -> List[Dict]:
        """
        Recupera contexto do Thread com janela deslizante.
        """
        try:
            limit = max_messages or self.max_context_messages
            all_messages = self.repository.get_conversation_messages(conversation_id)
            recent_messages = all_messages[-limit:] if len(all_messages) > limit else all_messages
            return recent_messages
        except Exception as e:
            print(f"   Erro ao recuperar Thread context: {e}")
            raise

    def save_to_thread(
        self,
        conversation_id: str,
        role: str,
        content: str
    ) -> None:
        """
        Salva mensagem no Thread (persistente).
        """
        try:
            self.repository.add_message(conversation_id, role, content)
        except Exception as e:
            print(f"   Erro ao salvar no Thread: {e}")
            raise
