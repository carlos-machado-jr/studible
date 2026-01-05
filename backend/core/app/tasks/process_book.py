import asyncio
from uuid import UUID
from app.core.database import SessionLocal
from app.services.book_processing_service import BookProcessingService
import logging

logger = logging.getLogger(__name__)


async def process_book_async_task(book_id: UUID, pdf_path: str):
    """
    Task assíncrona para processar livro completo
    Esta função é chamada como background task do FastAPI
    Cria sua própria sessão do banco de dados
    """
    db = SessionLocal()
    try:
        processing_service = BookProcessingService(db)
        await processing_service.process_uploaded_book_async(book_id, pdf_path)
    except Exception as e:
        logger.error(f"Error in async task for book {book_id}: {e}", exc_info=True)
        # Marcar livro como FAILED
        try:
            from app.services.book_service import BookService
            from app.models.book import BookStatus
            book_service = BookService(db)
            book_service.update_status(book_id, BookStatus.FAILED)
        except Exception:
            pass
    finally:
        db.close()

