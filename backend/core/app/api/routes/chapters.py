from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from uuid import UUID
from datetime import datetime, timedelta
from app.api.deps import get_database
from app.services.chapter_service import ChapterService
from app.services.storage_service import StorageService
from app.schemas.chapter import ChapterResponse, ChapterListResponse, ChapterUpdate, ChapterAudioUrlResponse
from app.exceptions import ChapterNotFoundError
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/chapters", tags=["chapters"])


@router.get("/book/{book_id}", response_model=list[ChapterListResponse])
def list_chapters_by_book(
    book_id: UUID,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_database)
):
    """Listar capítulos de um livro"""
    chapter_service = ChapterService(db)
    chapters = chapter_service.list_chapters_by_book(book_id, skip=skip, limit=limit)
    return chapters


@router.get("/{chapter_id}", response_model=ChapterResponse)
def get_chapter(
    chapter_id: UUID,
    include_signed_urls: bool = Query(False, description="Include signed URLs for PDF and audio"),
    db: Session = Depends(get_database)
):
    """Obter detalhes de um capítulo"""
    chapter_service = ChapterService(db)
    storage_service = StorageService()
    
    chapter = chapter_service.get_chapter(chapter_id)
    
    # Converter para response
    response_data = ChapterResponse.model_validate(chapter)
    
    # Adicionar URLs assinadas se solicitado
    if include_signed_urls:
        if chapter.pdf_path:
            response_data.signed_pdf_url = storage_service.generate_signed_url(
                bucket=storage_service.bucket_pdfs,
                object_name=chapter.pdf_path,
                expires_in_seconds=3600
            )
        if chapter.audio_url:
            response_data.signed_audio_url = storage_service.generate_signed_url(
                bucket=storage_service.bucket_audios,
                object_name=chapter.audio_url,
                expires_in_seconds=3600
            )
    
    return response_data


@router.get("/{chapter_id}/audio-url", response_model=ChapterAudioUrlResponse)
def get_chapter_audio_url(
    chapter_id: UUID,
    expires_in_hours: int = Query(1, ge=1, le=24),
    db: Session = Depends(get_database)
):
    """Obter URL assinada do áudio do capítulo"""
    logger.info(f"Requesting audio URL for chapter {chapter_id}, expires_in_hours={expires_in_hours}")
    
    chapter_service = ChapterService(db)
    storage_service = StorageService()
    
    try:
        chapter = chapter_service.get_chapter(chapter_id)
        logger.debug(f"Chapter found: {chapter_id}, status={chapter.status}, audio_url={chapter.audio_url}")
    except Exception as e:
        logger.error(f"Error fetching chapter {chapter_id}: {e}")
        raise
    
    if not chapter.audio_url:
        error_msg = f"Chapter {chapter_id} has no audio_url"
        logger.warning(error_msg)
        raise ChapterNotFoundError(error_msg)
    
    # Validar formato do audio_url antes de usar
    if not storage_service.validate_object_name(chapter.audio_url):
        logger.warning(f"Invalid audio_url format for chapter {chapter_id}: {chapter.audio_url}")
        # Tentar normalizar
        normalized_url = storage_service.normalize_object_name(chapter.audio_url)
        logger.info(f"Normalized audio_url from '{chapter.audio_url}' to '{normalized_url}'")
        if not storage_service.validate_object_name(normalized_url):
            error_msg = f"Invalid audio_url format for chapter {chapter_id}: {chapter.audio_url} (normalized: {normalized_url})"
            logger.error(error_msg)
            raise ChapterNotFoundError(error_msg)
        # Usar versão normalizada
        audio_object_name = normalized_url
    else:
        audio_object_name = chapter.audio_url
    
    logger.info(f"Generating signed URL for chapter {chapter_id}, object_name={audio_object_name}, bucket={storage_service.bucket_audios}")
    
    expires_in_seconds = expires_in_hours * 3600
    
    try:
        signed_url = storage_service.generate_signed_url( 
            bucket=storage_service.bucket_audios,
            object_name=audio_object_name,
            expires_in_seconds=expires_in_seconds
        )
        logger.info(f"Successfully generated signed URL for chapter {chapter_id}")
        logger.debug(f"Signed URL length: {len(signed_url)} characters")
        
        return ChapterAudioUrlResponse(
            chapter_id=chapter.id,
            audio_url=signed_url,
            expires_at=datetime.utcnow() + timedelta(seconds=expires_in_seconds)
        )
    except Exception as e:
        logger.error(f"Error generating signed URL for chapter {chapter_id}: {e}", exc_info=True)
        raise


@router.put("/{chapter_id}/status")
def update_chapter_status(
    chapter_id: UUID,
    status: str,
    db: Session = Depends(get_database)
):
    """Atualizar status do capítulo (usado pelo backend de agentes)"""
    from app.models.chapter import ChapterStatus
    
    chapter_service = ChapterService(db)
    
    try:
        chapter_status = ChapterStatus(status)
    except ValueError:
        return {"error": f"Invalid status: {status}"}
    
    chapter = chapter_service.update_status(chapter_id, chapter_status)
    return {"chapter_id": str(chapter.id), "status": chapter.status.value}

