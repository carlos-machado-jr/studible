"""
Cliente HTTP para comunicação com Backend Core (webhooks)
"""
import httpx
from typing import Dict, Optional
from uuid import UUID
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)


class CoreClient:
    """Cliente para comunicação com Backend Core via webhooks"""
    
    def __init__(self):
        self.timeout = httpx.Timeout(30.0)
        # Webhook secret (usar WEBHOOK_SECRET do settings)
        self.webhook_secret = settings.WEBHOOK_SECRET
    
    async def call_webhook(
        self,
        callback_url: str,
        data: Dict
    ) -> bool:
        """
        Chamar webhook do Backend Core
        
        Args:
            callback_url: URL do webhook (ex: "http://localhost:8000/api/webhooks/agents/chapter-processed")
            data: Dados para enviar no body
            
        Returns:
            bool: True se sucesso, False caso contrário
        """
        try:
            headers = {
                "Content-Type": "application/json",
                "X-Webhook-Secret": self.webhook_secret
            }
            
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    callback_url,
                    json=data,
                    headers=headers
                )
                response.raise_for_status()
                
                logger.info(f"Webhook called successfully: {callback_url}")
                return True
                
        except httpx.HTTPError as e:
            logger.error(f"Error calling webhook {callback_url}: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error calling webhook: {e}")
            return False
    
    async def update_chapter_status(
        self,
        callback_url: str,
        chapter_id: UUID,
        audio_url: str,
        duration_minutes: Optional[float] = None,
        extracted_text: Optional[str] = None,
        script: Optional[str] = None
    ) -> bool:
        """
        Atualizar status do capítulo via webhook
        
        Args:
            callback_url: URL do webhook
            chapter_id: ID do capítulo
            audio_url: URL do áudio no storage
            duration_minutes: Duração em minutos
            extracted_text: Texto extraído (opcional)
            script: Roteiro gerado (opcional)
            
        Returns:
            bool: True se sucesso
        """
        payload = {
            "chapter_id": str(chapter_id),
            "audio_url": audio_url,
        }
        
        if duration_minutes is not None:
            payload["duration_minutes"] = duration_minutes
        
        if extracted_text:
            payload["extracted_text"] = extracted_text
        
        if script:
            payload["script"] = script
        
        return await self.call_webhook(callback_url, payload)
    
    async def notify_chapter_failed(
        self,
        callback_url: str,
        chapter_id: UUID,
        error_message: str
    ) -> bool:
        """
        Notificar falha no processamento do capítulo
        
        Args:
            callback_url: URL do webhook
            chapter_id: ID do capítulo
            error_message: Mensagem de erro
            
        Returns:
            bool: True se sucesso
        """
        # Por enquanto, apenas logar o erro
        # Em produção, poderia haver um endpoint específico para falhas
        logger.error(f"Chapter {chapter_id} processing failed: {error_message}")
        return True

