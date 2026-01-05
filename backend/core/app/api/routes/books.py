from fastapi import APIRouter, Depends, UploadFile, File, Form, BackgroundTasks, Query
from sqlalchemy.orm import Session
from typing import Optional
from uuid import UUID
from app.api.deps import get_database
from app.services.book_service import BookService
from app.services.storage_service import StorageService
from app.services.pdf_service import PDFService
from app.services.book_processing_service import BookProcessingService
from app.schemas.book import (
    BookCreate,
    BookUpdate,
    BookResponse,
    BookListResponse,
    BookUploadResponse,
    BookStatusResponse
)
from app.models.book import BookStatus
from app.exceptions import InvalidFileError, BookNotFoundError
from app.tasks.process_book import process_book_async_task
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/books", tags=["books"])


@router.post("/upload", response_model=BookUploadResponse, status_code=201)
async def upload_book(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    title: Optional[str] = Form(None),
    author: Optional[str] = Form(None),
    db: Session = Depends(get_database)
):
    """
    Upload de PDF completo do livro
    - Valida arquivo PDF
    - Extrai metadados
    - Faz upload para storage
    - Cria registro Book
    - Dispara processamento assíncrono (chunking e criação de capítulos)
    """
    # Validar tipo de arquivo
    storage_service = StorageService()
    if not storage_service.validate_file_type(file.filename or "", ["pdf"]):
        raise InvalidFileError("File must be a PDF")
    
    # Validar tamanho (max 100MB)
    file_content = await file.read()
    if not storage_service.validate_file_size(len(file_content), max_size_mb=100):
        raise InvalidFileError("File size exceeds 100MB limit")
    
    # Extrair metadados do PDF
    pdf_service = PDFService()
    metadata = pdf_service.extract_metadata(file_content)

    if title:
        metadata["title"] = title
    
    if author:
        metadata["author"] = author

    # Usar metadados extraídos ou valores fornecidos
    final_title = metadata["title"]
    final_author = metadata["author"]
    
    # Upload PDF completo para storage
    book_id = UUID(int=0)  # Será substituído após criar o livro
    pdf_path = f"original/{book_id}.pdf"
    
    # Criar livro primeiro para obter o ID
    book_service = BookService(db)
    book_create = BookCreate(
        title=final_title,
        author=final_author
    )
    book = book_service.create_book(book_create)
    
    # Upload com ID real
    pdf_path = f"original/{book.id}.pdf"
    storage_service.upload_pdf(file_content, pdf_path)
    
    # Atualizar pdf_path no livro
    book.pdf_path = pdf_path
    db.commit()
    
    # Disparar processamento assíncrono
    background_tasks.add_task(
        process_book_async_task,
        book_id=book.id,
        pdf_path=pdf_path
    )
    
    return BookUploadResponse(
        book_id=book.id,
        title=book.title,
        author=book.author,
        status=book.status,
        message="Book uploaded. Processing chapters..."
    )


@router.get("", response_model=list[BookListResponse])
def list_books(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    status: Optional[BookStatus] = None,
    db: Session = Depends(get_database)
):
    """Listar todos os livros com paginação"""
    book_service = BookService(db)
    books = book_service.list_books(skip=skip, limit=limit, status=status)
    return books


@router.get("/{book_id}", response_model=BookResponse)
def get_book(
    book_id: UUID,
    db: Session = Depends(get_database)
):
    """Obter detalhes de um livro (com capítulos)"""
    book_service = BookService(db)
    book = book_service.get_book_with_chapters(book_id)
    return book


@router.put("/{book_id}", response_model=BookResponse)
def update_book(
    book_id: UUID,
    book_data: BookUpdate,
    db: Session = Depends(get_database)
):
    """Atualizar livro"""
    book_service = BookService(db)
    book = book_service.update_book(book_id, book_data)
    return book


@router.delete("/{book_id}", status_code=204)
def delete_book(
    book_id: UUID,
    db: Session = Depends(get_database)
):
    """Deletar livro"""
    book_service = BookService(db)
    book_service.delete_book(book_id)
    return None


@router.get("/{book_id}/status", response_model=BookStatusResponse)
def get_book_status(
    book_id: UUID,
    db: Session = Depends(get_database)
):
    """Obter status detalhado de processamento do livro"""
    book_service = BookService(db)
    book = book_service.get_book_with_chapters(book_id)
    
    # Contar capítulos por status
    completed = sum(1 for ch in book.chapters if ch.status.value == "Completed")
    failed = sum(1 for ch in book.chapters if ch.status.value == "Failed")
    pending = sum(1 for ch in book.chapters if ch.status.value == "Pending")
    in_progress = sum(1 for ch in book.chapters if ch.status.value == "In Progress")
    
    return BookStatusResponse(
        book_id=book.id,
        status=book.status,
        total_chapters=book.total_chapters,
        completed_chapters=completed,
        failed_chapters=failed,
        pending_chapters=pending,
        in_progress_chapters=in_progress,
        processing_started_at=book.processing_started_at,
        processing_completed_at=book.processing_completed_at,
        total_duration_minutes=book.get_total_duration()
    )


@router.post("/{book_id}/process-chapters", status_code=202)
async def process_chapters(
    book_id: UUID,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_database)
):
    """
    Enviar capítulos para processamento (opcional, se não automático)
    """
    book_service = BookService(db)
    book = book_service.get_book(book_id)
    
    if not book.pdf_path:
        raise BookNotFoundError(f"Book {book_id} has no PDF")
    
    # Disparar processamento assíncrono
    background_tasks.add_task(
        process_book_async_task,
        book_id=book.id,
        pdf_path=book.pdf_path
    )
    
    return {"message": "Processing started"}

