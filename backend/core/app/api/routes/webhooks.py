from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy.orm import Session
from uuid import UUID
from pydantic import BaseModel
from typing import Optional
from app.api.deps import get_database
from app.services.chapter_service import ChapterService
from app.services.book_service import BookService
from app.services.storage_service import StorageService
from app.core.config import settings
from app.exceptions import WebhookValidationError, ChapterNotFoundError
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/webhooks", tags=["webhooks"])


class ChapterProcessedPayload(BaseModel):
    chapter_id: UUID
    audio_url: str
    duration_minutes: Optional[float] = None
    extracted_text: Optional[str] = None
    script: Optional[str] = None


@router.post("/agents/chapter-processed", status_code=200)
def chapter_processed_webhook(
    payload: ChapterProcessedPayload,
    x_webhook_secret: Optional[str] = Header(None, alias="X-Webhook-Secret"),
    db: Session = Depends(get_database)
):
    """
    Webhook para receber atualizações dos agentes quando um capítulo é processado
    Valida header X-Webhook-Secret
    """
    # Validar webhook secret (simplificado para MVP)
    # Em produção, usar um secret compartilhado mais seguro
    expected_secret = getattr(settings, "WEBHOOK_SECRET", settings.SECRET_KEY)
    if x_webhook_secret != expected_secret:
        logger.warning(f"Invalid webhook secret from {x_webhook_secret}")
        raise WebhookValidationError("Invalid webhook secret")
    
    try:
        chapter_service = ChapterService(db)
        book_service = BookService(db)
        storage_service = StorageService()
        
        # Verificar se capítulo existe
        chapter = chapter_service.get_chapter(payload.chapter_id)
        logger.info(f"Processing webhook for chapter {payload.chapter_id}, received audio_url: {payload.audio_url}")
        
        # Normalizar o audio_url do payload para garantir formato correto
        # O audio_url pode vir como path relativo ou URL completa
        audio_object_name = storage_service.normalize_object_name(payload.audio_url)
        
        logger.debug(f"Normalized audio_url from '{payload.audio_url}' to '{audio_object_name}'")
        
        # Validar formato antes de salvar
        if not storage_service.validate_object_name(audio_object_name):
            error_msg = f"Invalid audio_url format after normalization: {payload.audio_url} -> {audio_object_name}"
            logger.error(error_msg)
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=error_msg
            )
        
        # Verificar se arquivo existe no bucket antes de salvar
        if not storage_service.file_exists(storage_service.bucket_audios, audio_object_name):
            error_msg = f"Audio file does not exist in bucket: {storage_service.bucket_audios}/{audio_object_name}"
            logger.error(error_msg)
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=error_msg
            )
        
        logger.info(f"Audio file validated, saving audio_url '{audio_object_name}' for chapter {payload.chapter_id}")
        
        # Atualizar capítulo
        chapter_service.update_audio_url(
            chapter_id=payload.chapter_id,
            audio_url=audio_object_name,
            duration_minutes=payload.duration_minutes
        )
        
        logger.info(f"Chapter {payload.chapter_id} audio_url updated successfully")
        
        # Se houver extracted_text ou script, atualizar também
        if payload.extracted_text:
            chapter_service.update_extracted_text(
                chapter_id=payload.chapter_id,
                extracted_text=payload.extracted_text,
                script=payload.script
            )
        
        # Verificar se todos os capítulos estão completos e atualizar Book
        logger.info(f"Verificando se livro {chapter.book_id} está completo após processamento do capítulo {payload.chapter_id}")
        updated_book = book_service.check_and_update_completion(chapter.book_id)
        
        if updated_book.status.value == "Completed":
            logger.info(f"Livro {chapter.book_id} marcado como COMPLETED - todos os capítulos foram processados")
        else:
            # Contar capítulos completos para log
            completed_count = sum(1 for ch in updated_book.chapters if ch.status.value == "Completed")
            total_count = len(updated_book.chapters)
            logger.info(f"Livro {chapter.book_id} ainda em processamento: {completed_count}/{total_count} capítulos completos")
        
        logger.info(f"Chapter {payload.chapter_id} processed successfully")
        
        return {
            "status": "success",
            "chapter_id": str(payload.chapter_id),
            "message": "Chapter processed and book status updated"
        }
        
    except ChapterNotFoundError:
        logger.error(f"Chapter {payload.chapter_id} not found")
        raise
    except Exception as e:
        logger.error(f"Error processing webhook: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing webhook: {str(e)}"
        )

