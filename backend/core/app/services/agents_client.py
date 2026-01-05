import httpx
import asyncio
from typing import List, Optional
from uuid import UUID
from datetime import datetime, timedelta
from app.core.config import settings
from app.models.chapter import Chapter
import logging

logger = logging.getLogger(__name__)


class AgentsClient:
    def __init__(self):
        self.base_url = settings.AGENTS_API_URL
        self.timeout = httpx.Timeout(300.0)  # 5 minutos para processamento
    
    async def send_chapter_for_processing(
        self,
        chapter_id: UUID,
        book_id: UUID,
        chapter_number: int,
        pdf_url: str,
        callback_url: str
    ) -> bool:
        """
        Envia capítulo para processamento pelo backend de agentes
        Retorna True se sucesso, False caso contrário
        """
        url = f"{self.base_url}/api/process/chapter"
        
        payload = {
            "chapter_id": str(chapter_id),
            "book_id": str(book_id),
            "chapter_number": chapter_number,
            "pdf_url": pdf_url,
            "callback_url": callback_url
        }
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(url, json=payload)
                response.raise_for_status()
                logger.info(f"Chapter {chapter_id} sent for processing")
                return True
        except httpx.HTTPError as e:
            logger.error(f"Error sending chapter {chapter_id} for processing: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error sending chapter {chapter_id}: {e}")
            return False
    
    async def send_chapters_batch(
        self,
        chapters_with_urls: List[tuple],
        callback_url: str,
        batch_size: int = 5
    ) -> None:
        """
        Envia múltiplos capítulos em lotes
        Processa em lotes de 5 por vez, aguardando conclusão antes do próximo lote
        chapters_with_urls: Lista de tuplas (chapter, pdf_url)
        """
        total_chapters = len(chapters_with_urls)
        logger.info(f"Sending {total_chapters} chapters in batches of {batch_size}")
        
        for i in range(0, total_chapters, batch_size):
            batch = chapters_with_urls[i:i + batch_size]
            batch_tasks = []
            
            for chapter, pdf_url in batch:
                task = self.send_chapter_for_processing(
                    chapter_id=chapter.id,
                    book_id=chapter.book_id,
                    chapter_number=chapter.chapter_number,
                    pdf_url=pdf_url,
                    callback_url=callback_url
                )
                batch_tasks.append(task)
            
            # Aguardar conclusão do lote atual
            results = await asyncio.gather(*batch_tasks, return_exceptions=True)
            
            # Log de resultados
            successful = sum(1 for r in results if r is True)
            failed = len(results) - successful
            
            logger.info(
                f"Batch {i // batch_size + 1}: {successful} successful, {failed} failed"
            )
            
            # Pequeno delay entre lotes para não sobrecarregar
            if i + batch_size < total_chapters:
                await asyncio.sleep(2)

