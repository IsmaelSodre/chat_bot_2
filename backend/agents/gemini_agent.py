from agent_framework.azure import AzureOpenAIResponsesClient
from autogen import Agent
from google import genai
from agent_framework.core import Agent

class GeminiAgent(Agent):
    """
    Agente conectado ao modelo Gemini LLM.
    Utilizado para responder perguntas genéricas.
    """

    def __init__(self, api_key: str):
        super().__init__("GeminiAgent")
        self.client = genai.Client(api_key=api_key)
        self.model = "gemini-2.0-flash"

    async def process(self, user_input: str) -> str:
        """
        Envia a mensagem para o modelo Gemini e retorna a resposta.
        """
        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=user_input
            )
            return response.text
        except Exception as e:
            return f"Ocorreu um erro ao consultar o Gemini: {e}"
