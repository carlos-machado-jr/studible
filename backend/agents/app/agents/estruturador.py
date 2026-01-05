from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.models.google import Gemini
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

class EstruturadorAgent(Agent):
    """Agente responsável por limpar e estruturar texto de capítulos usando Agno"""
    
    def __init__(self, **kwargs):
        super().__init__(
            name="Estruturador",
            model=Gemini(id="gemini-2.5-flash-lite-preview-09-2025", temperature=0.0),
            debug_mode=True,
            instructions=[
                "Você é um assistente especializado em processar e estruturar textos de livros.",
                "Sua tarefa é limpar e organizar o texto extraído de PDFs, removendo cabeçalhos, rodapés e artefatos.",
                "Corrija quebras de linha no meio de sentenças para garantir fluidez.",
                "Identifique os 5 a 10 conceitos-chave principais para uma discussão de podcast.",
                "Retorne SEMPRE um JSON válido com as chaves 'texto_limpo' e 'conceitos_chave'."
            ],
            markdown=False,
            **kwargs
        )
