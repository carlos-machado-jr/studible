import asyncio
from uuid import UUID
from typing import List
from sqlalchemy.orm import Session
from app.services.pdf_service import PDFService
from app.services.storage_service import StorageService
from app.services.book_service import BookService
from app.services.chapter_service import ChapterService
from app.services.agents_client import AgentsClient
from app.schemas.chapter import ChapterCreate
from app.models.book import BookStatus
from app.models.chapter import ChapterStatus, Chapter
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)


class BookProcessingService:
    def __init__(self, db: Session):
        self.db = db
        self.pdf_service = PDFService()
        self.storage_service = StorageService()
        self.book_service = BookService(db)
        self.chapter_service = ChapterService(db)
        self.agents_client = AgentsClient()
    
    async def process_uploaded_book_async(
        self,
        book_id: UUID,
        pdf_path: str
    ) -> None:
        """
        Processa livro completo de forma assíncrona:
        1. Download do PDF do storage
        2. Identificação de capítulos
        3. Geração de PDFs individuais por capítulo
        4. Upload dos PDFs de capítulos
        5. Criação de registros Chapter
        6. Envio para agentes (em lotes de 5)
        """
        try:
            logger.info(f"Starting async processing for book {book_id}")
            
            # 1. Download PDF do storage
            pdf_data = self.storage_service.download_file(
                bucket=self.storage_service.bucket_pdfs,
                object_name=pdf_path
            )
            logger.info(f"Downloaded PDF for book {book_id}")
            
            # 2. Identificar capítulos
            chapters_info = self.pdf_service.identify_chapters(pdf_data)
            logger.info(f"Identified {len(chapters_info)} chapters for book {book_id}")
            
            # 3. Gerar PDFs individuais e criar registros
            book = self.book_service.get_book(book_id)
            created_chapters = []
            
            for ch_info in chapters_info:
                # Extrair páginas do capítulo
                chapter_pdf = self.pdf_service.extract_chapter_pages(
                    pdf_data,
                    ch_info["page_start"],
                    ch_info["page_end"]
                )
                
                # Upload PDF do capítulo
                chapter_pdf_path = f"chapters/{book_id}/{ch_info['number']}.pdf"
                self.storage_service.upload_pdf(chapter_pdf, chapter_pdf_path)
                
                # Criar registro Chapter
                chapter_create = ChapterCreate(
                    book_id=book_id,
                    chapter_number=ch_info["number"],
                    title=ch_info.get("title"),
                    page_start=ch_info["page_start"],
                    page_end=ch_info["page_end"]
                )
                
                chapter = self.chapter_service.create_chapter(
                    chapter_create,
                    pdf_path=chapter_pdf_path
                )
                created_chapters.append(chapter)
                
                logger.info(
                    f"Created chapter {ch_info['number']} for book {book_id}"
                )
            
            # Atualizar total de capítulos no livro
            self.book_service.update_total_chapters(book_id, len(created_chapters))
            
            # 4. Enviar capítulos para processamento pelos agentes
            callback_url = f"{settings.CORE_API_URL}/api/webhooks/agents/chapter-processed"
            await self.send_chapters_to_agents(book_id, callback_url)
            
            logger.info(f"Completed async processing for book {book_id}")
            
        except Exception as e:
            logger.error(f"Error processing book {book_id}: {e}", exc_info=True)
            # Marcar livro como FAILED
            try:
                self.book_service.update_status(book_id, BookStatus.FAILED)
            except Exception:
                pass
            raise
    
    async def send_chapters_to_agents(
        self,
        book_id: UUID,
        callback_url: str
    ) -> None:
        """
        Envia capítulos para processamento pelos agentes.
        O processamento é assíncrono e o status será atualizado via webhook.
        Não faz polling - confia no webhook para atualizar os status.
        """
        all_chapters = self.chapter_service.list_chapters_by_book(book_id)
        pending_chapters = [c for c in all_chapters if c.status == ChapterStatus.PENDING]
        
        if not pending_chapters:
            logger.info(f"Nenhum capítulo pendente para o livro {book_id}")
            return
            
        total_chapters = len(all_chapters)
        batch_size = 5
        
        logger.info(f"Enviando {len(pending_chapters)} capítulos para processamento em lotes de {batch_size}")
        logger.info(f"O status será atualizado automaticamente via webhook quando cada capítulo for processado")
        
        # Processar em lotes para não sobrecarregar os agentes
        for i in range(0, len(pending_chapters), batch_size):
            batch = pending_chapters[i:i + batch_size]
            batch_number = i // batch_size + 1
            total_batches = (len(pending_chapters) + batch_size - 1) // batch_size
            
            logger.info(f"Enviando lote {batch_number}/{total_batches} ({len(batch)} capítulos)")
            
            # Enviar lote para os agentes
            for chapter in batch:
                if chapter.pdf_path:
                    try:
                        pdf_url = self.storage_service.generate_signed_url(
                            bucket=self.storage_service.bucket_pdfs,
                            object_name=chapter.pdf_path,
                            expires_in_seconds=3600
                        )
                        
                        # Marcar como IN_PROGRESS antes de enviar
                        self.chapter_service.update_status(chapter.id, ChapterStatus.IN_PROGRESS)
                        logger.debug(f"Chapter {chapter.id} marcado como IN_PROGRESS")
                        
                        await self.agents_client.send_chapter_for_processing(
                            chapter_id=chapter.id,
                            book_id=chapter.book_id,
                            chapter_number=chapter.chapter_number,
                            pdf_url=pdf_url,
                            callback_url=callback_url
                        )
                        
                        logger.info(f"Chapter {chapter.id} enviado para processamento")
                        
                    except Exception as e:
                        logger.error(f"Erro ao enviar chapter {chapter.id} para processamento: {e}", exc_info=True)
                        # Marcar como FAILED se não conseguir enviar
                        try:
                            self.chapter_service.update_status(chapter.id, ChapterStatus.FAILED)
                        except Exception:
                            pass
                else:
                    logger.warning(f"Chapter {chapter.id} não tem pdf_path, pulando")
            
            # Pequeno delay entre lotes para não sobrecarregar
            if i + batch_size < len(pending_chapters):
                await asyncio.sleep(1)
                
        logger.info(f"Todos os {len(pending_chapters)} capítulos foram enviados para processamento")
        logger.info(f"O status do livro será atualizado automaticamente via webhook quando todos os capítulos forem concluídos")

