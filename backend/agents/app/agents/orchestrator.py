from uuid import UUID
import logging
import asyncio
from app.agents.team_leader import PodcastTeam
from app.agents.sintetizador import SintetizadorAgent
from app.processors.pdf_processor import PDFProcessor
from app.services.storage_service import StorageService
from app.services.core_client import CoreClient
from app.services.audio_converter import AudioConverter

logger = logging.getLogger(__name__)

class ChapterOrchestrator:
    """Orquestrador de serviço (não-agente) para gerenciar I/O e o time Agno"""
    
    def __init__(self):
        self.team = PodcastTeam()
        self.sintetizador = SintetizadorAgent()
        self.pdf_processor = PDFProcessor()
        self.storage_service = StorageService()
        self.core_client = CoreClient()
        self.audio_converter = AudioConverter()

    async def process_chapter_async(
        self,
        chapter_id: UUID,
        book_id: UUID,
        pdf_url: str,
        callback_url: str
    ) -> None:
        """Processa um capítulo usando o time de agentes Agno e sintetiza áudio separadamente"""
        try:
            logger.info(f"Iniciando orquestração para o capítulo {chapter_id}")
            
            # 1. Extração de Texto
            pdf_bytes = await self.pdf_processor.download_pdf_from_url(pdf_url)
            if not self.pdf_processor.validate_pdf(pdf_bytes):
                raise ValueError("PDF inválido")
            
            texto_bruto = self.pdf_processor.extract_text(pdf_bytes)
            if not texto_bruto.strip():
                raise ValueError("Texto extraído vazio")

            # 2. Geração do Roteiro (Agno Team)
            run_output = await self.team.arun(
                f"Processe este texto de capítulo de livro para gerar um roteiro de podcast: {texto_bruto}"
            )
            script = run_output.content
            if not script:
                raise ValueError("Roteiro não gerado pelo time de agentes")

            # 3. Síntese de Áudio (Chamada dedicada ao Sintetizador)
            logger.info(f"Iniciando síntese de áudio para o capítulo {chapter_id}")
            synth_output = await self.sintetizador.arun(script)
            
            audio_obj = synth_output.response_audio
            if not audio_obj or not audio_obj.content:
                logger.error(f"O Sintetizador não gerou áudio para o capítulo {chapter_id}")
                raise ValueError("Falha na geração de áudio pelo agente sintetizador")

            # O áudio vem como PCM raw (sem header WAV)
            pcm_audio_bytes = audio_obj.content
            logger.info(f"Áudio PCM recebido: {len(pcm_audio_bytes)} bytes")

            # 4. Converter PCM → MP3 e calcular duração real
            logger.info(f"Convertendo PCM para MP3 para o capítulo {chapter_id}")
            mp3_audio_bytes, duration_minutes = self.audio_converter.pcm_to_mp3(pcm_audio_bytes)
            logger.info(f"Conversão concluída: {len(mp3_audio_bytes)} bytes MP3, duração: {duration_minutes:.2f} minutos")

            # 5. Upload para MinIO como MP3
            audio_path = f"books/{book_id}/{chapter_id}.mp3"
            await self.storage_service.upload_audio_async(mp3_audio_bytes, audio_path)
            logger.info(f"Áudio MP3 salvo no MinIO: {audio_path}") 
            
            await self.core_client.update_chapter_status(
                callback_url=callback_url,
                chapter_id=chapter_id,
                audio_url=audio_path,
                duration_minutes=duration_minutes,
                extracted_text=texto_bruto,
                script=script
            )
            
            logger.info(f"Capítulo {chapter_id} finalizado com sucesso via Agno Team")

        except Exception as e:
            logger.error(f"Erro no ChapterOrchestrator para {chapter_id}: {e}", exc_info=True)
            try:
                await self.core_client.notify_chapter_failed(
                    callback_url=callback_url,
                    chapter_id=chapter_id,
                    error_message=str(e)
                )
            except Exception as notify_error:
                logger.error(f"Erro ao notificar falha: {notify_error}")
            raise

