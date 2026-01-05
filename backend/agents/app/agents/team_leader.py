from agno.team import Team
from app.agents.estruturador import EstruturadorAgent
from app.agents.roteirista import RoteiristaAgent

import logging
from agno.models.google import Gemini
from dotenv import load_dotenv
load_dotenv()
from app.core.config import settings
logger = logging.getLogger(__name__)

class PodcastTeam(Team):
    """Time de agentes Agno para processamento de capítulos de podcast"""
    
    def __init__(self, **kwargs):
        super().__init__(
            name="PodcastTeam",
            model=Gemini(),
            debug_mode=True,
            members=[
                EstruturadorAgent(), 
                RoteiristaAgent()
            ],
            instructions=[
                "Coordene os membros para transformar o texto bruto de um capítulo em um roteiro de podcast completo.",
                "O fluxo deve ser: Estruturar Texto -> Gerar Roteiro.",
                "O Estruturador limpa o texto e extrai conceitos.",
                "O Roteirista gera o roteiro formatado em markdown seguindo o layout: [instrucoes], [dialogo] e [fim dialogo].",
                "O resultado final deve conter o roteiro final gerado pelo Roteirista."
            ],
            **kwargs
        )

