"""
Endpoints de processamento de capítulos
"""
from fastapi import APIRouter, HTTPException, BackgroundTasks, status
from pydantic import BaseModel
from uuid import UUID
from app.agents.orchestrator import ChapterOrchestrator
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/process", tags=["process"])


class ChapterProcessRequest(BaseModel):
    """Request para processamento de capítulo"""
    chapter_id: UUID
    book_id: UUID
    chapter_number: int
    pdf_url: str  # Signed URL do PDF
    callback_url: str  # URL do webhook para notificar conclusão


class ChapterProcessResponse(BaseModel):
    """Response do processamento"""
    status: str
    chapter_id: UUID
    message: str


# Instância do orquestrador (singleton)
orchestrator = ChapterOrchestrator()


async def process_chapter_background(
    chapter_id: UUID,
    book_id: UUID,
    pdf_url: str,
    callback_url: str
):
    """
    Corrotina de processamento em background
    """
    try:
        await orchestrator.process_chapter_async(
            chapter_id=chapter_id,
            book_id=book_id,
            pdf_url=pdf_url,
            callback_url=callback_url
        )
    except Exception as e:
        logger.error(f"Background processing failed for chapter {chapter_id}: {e}", exc_info=True)


@router.post("/chapter", status_code=202, response_model=ChapterProcessResponse)
async def process_chapter(
    request: ChapterProcessRequest,
    background_tasks: BackgroundTasks
):
    """
    Endpoint para processar capítulo
    
    Recebe requisição e dispara processamento assíncrono em background.
    Retorna imediatamente com status "accepted".
    """
    try:
        # Validar entrada
        if not request.pdf_url:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="pdf_url is required"
            )
        
        if not request.callback_url:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="callback_url is required"
            )
        
        # Adicionar tarefa em background
        background_tasks.add_task(
            process_chapter_background,
            chapter_id=request.chapter_id,
            book_id=request.book_id,
            pdf_url=request.pdf_url,
            callback_url=request.callback_url
        )
        
        logger.info(f"Chapter {request.chapter_id} queued for processing")
        
        return ChapterProcessResponse(
            status="accepted",
            chapter_id=request.chapter_id,
            message="Chapter processing started"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error queuing chapter for processing: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error queuing chapter: {str(e)}"
        )


@router.get("/status/{chapter_id}")
async def get_processing_status(chapter_id: UUID):
    """
    Endpoint para verificar status de processamento (opcional)
    
    Por enquanto, retorna apenas uma mensagem indicando que o processamento
    está em andamento. Em produção, poderia consultar um banco de dados
    ou sistema de filas para obter status real.
    """
    return {
        "chapter_id": str(chapter_id),
        "status": "processing",
        "message": "Check chapter status in Backend Core API"
    }

