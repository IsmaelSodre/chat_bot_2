"""
Chat Agent - Integração com Gemini AI
Parte do Microsoft Agent Framework
"""
import os
from google import genai
from google.genai import types
from dotenv import load_dotenv

# Carrega variáveis do .env
load_dotenv()

class ChatAgent:
    """
    ChatAgent principal — responsável por interagir com o modelo Gemini.
    Pode ser chamado diretamente ou via um orquestrador.
    """

    def __init__(self):
        # Inicializa cliente Gemini
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("❌ Variável de ambiente GEMINI_API_KEY não definida")

        self.client = genai.Client(api_key=api_key)
        self.model = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
        print(f"   ✅ ChatAgent inicializado com modelo: {self.model}")

    def run(self, message: str, thread_history=None) -> str:
        """
        Envia mensagem ao modelo Gemini e retorna a resposta.
        Pode incluir contexto de conversas anteriores (thread_history).
        """
        context_text = ""
        if thread_history:
            context_text = "\n".join(
                [f"{m['role']}: {m['content']}" for m in thread_history]
            )

        prompt = f"""
Você é um assistente conversacional integrado ao Microsoft Agent Framework.
Responda de forma clara e útil. Use o contexto da conversa se disponível.

Histórico:
{context_text}

Usuário: {message}
""".strip()

        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=float(os.getenv("MODEL_TEMPERATURE", "0.7")),
                    max_output_tokens=int(os.getenv("MAX_OUTPUT_TOKENS", "2048")),
                    top_p=0.95,
                    top_k=40
                )
            )
            return (response.text or "").strip()

        except Exception as e:
            print(f"   ❌ Erro ao chamar Gemini API: {e}")
            return "Ocorreu um erro ao processar sua mensagem com o modelo Gemini."

    async def run_stream(self, message: str):
        """
        Executa a geração de texto em modo streaming (para SSE).
        """
        try:
            stream = self.client.models.generate_content_stream(
                model=self.model,
                contents=message,
                config=types.GenerateContentConfig(
                    temperature=float(os.getenv("MODEL_TEMPERATURE", "0.7")),
                    max_output_tokens=int(os.getenv("MAX_OUTPUT_TOKENS", "2048")),
                    top_p=0.95,
                    top_k=40
                )
            )
            async for chunk in stream:
                if getattr(chunk, "text", None):
                    yield {"type": "text", "content": chunk.text}

        except Exception as e:
            yield {"type": "error", "error": str(e)}