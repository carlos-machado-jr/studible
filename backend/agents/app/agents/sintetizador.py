from agno.agent import Agent
from agno.models.google import Gemini
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

class SintetizadorAgent(Agent):
    """Agente responsável por sintetizar áudio multi-speaker usando Gemini"""
    
    def __init__(self, **kwargs):
        super().__init__(
            name="Sintetizador",
            model=Gemini(
                id="gemini-2.5-flash-preview-tts", # Usando a versão mais atual disponível para áudio
                response_modalities=["AUDIO"],
                speech_config={
                    "multi_speaker_voice_config": {
                        "speaker_voice_configs": [
                            {
                                "speaker": "Jorge", 
                                "voice_config": {"prebuilt_voice_config": {"voice_name": "Achird"}}
                            },
                            {
                                "speaker": "Liah", 
                                "voice_config": {"prebuilt_voice_config": {"voice_name": "Aoede"}}
                            }
                        ]
                    }
                }
            ),
            **kwargs
        )

    async def arun(self, script):
        override_script = f"""
        Você está gerando o roteiro de um podcast com dois hosts, em formato de conversa didática e natural.

        Um dos hosts é o especialista no livro e conduz os conceitos.
        O outro host é curioso, representa o ouvinte, reage, questiona e pede exemplos.

        O diálogo deve soar humano e falado, com pequenas interrupções naturais, frases incompletas e ritmo de conversa real.
        Evite linguagem acadêmica ou texto com cara de leitura.

        Escreva todo o roteiro como diálogo, otimizado para áudio:
        {script}
        """
        return await super().arun(override_script)