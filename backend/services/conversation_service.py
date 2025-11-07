from __future__ import annotations
import os
from typing import AsyncGenerator

from database.repository import ConversationRepository
from agents.vendas_agent import VendasAgent
from agents.chat_agent import ChatAgent
from agents.memory_agent import MemoryAgent

DEFAULT_USER_ID = "default_user"

class ConversationService:
    """
    Orquestra o fluxo estrito: se for VENDAS → responder apenas com CSV; senão → Gemini com Thread.
    """

    def __init__(self):
        self.repo = ConversationRepository()
        csv_path = os.path.join(os.getcwd(), "data", "vendas.csv")
        self.vendas_agent = VendasAgent(csv_path=csv_path)
        self.chat_agent = ChatAgent()
        self.memory = MemoryAgent()
        print("   ✅ ConversationService inicializado")

    def _gen_title(self, user_message: str) -> str:
        t = user_message.strip().replace("\n", " ")
        return t[:60] + ("..." if len(t) > 60 else "")

    def get_user_conversations(self):
        return self.repo.get_user_conversations(DEFAULT_USER_ID)

    def get_conversation_history(self, conversation_id: str):
        return self.repo.get_conversation_messages(conversation_id)

    def delete_conversation(self, conversation_id: str):
        return self.repo.delete_conversation(conversation_id)

    async def _answer_hybrid(self, conversation_id: str, user_message: str) -> str:
        # 1) Se for de vendas → responder exclusivamente com CSV
        if self.vendas_agent.is_sales_query(user_message):
            csv_answer = await self.vendas_agent.process(user_message)
            if csv_answer:
                return csv_answer
            return "Sua pergunta é sobre vendas, mas não consegui responder com base no CSV disponível."

        # 2) Se NÃO for de vendas → usar Gemini com Thread
        thread_history = self.memory.get_thread_context(conversation_id)
        return self.chat_agent.run(user_message, thread_history=thread_history)

    async def start_new_conversation(self, user_message: str) -> dict:
        title = self._gen_title(user_message)
        conversation_id = self.repo.create_conversation(user_id=DEFAULT_USER_ID, title=title)

        # salvar user → thread
        self.memory.save_to_thread(conversation_id, "user", user_message)

        # gerar resposta
        answer = await self._answer_hybrid(conversation_id, user_message)

        # salvar assistant → thread
        self.memory.save_to_thread(conversation_id, "assistant", answer)

        return {
            "conversation_id": conversation_id,
            "response": answer,
            "title": title,
        }

    async def continue_conversation(self, conversation_id: str, user_message: str) -> dict:
        # salvar user
        self.memory.save_to_thread(conversation_id, "user", user_message)

        # gerar resposta
        answer = await self._answer_hybrid(conversation_id, user_message)

        # salvar assistant
        self.memory.save_to_thread(conversation_id, "assistant", answer)

        return {
            "conversation_id": conversation_id,
            "response": answer,
            "title": None,
        }