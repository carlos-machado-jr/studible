from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import List, Optional
from uuid import UUID
from datetime import datetime
from app.models.book import Book, BookStatus
from app.schemas.book import BookCreate, BookUpdate
from app.exceptions import BookNotFoundError
import logging

logger = logging.getLogger(__name__)


class BookService:
    def __init__(self, db: Session):
        self.db = db
    
    def create_book(self, book_data: BookCreate, pdf_path: Optional[str] = None) -> Book:
        """Criar novo livro"""
        book = Book(
            title=book_data.title,
            author=book_data.author,
            cover_path=book_data.cover_path,
            pdf_path=pdf_path,
            status=BookStatus.PROCESSING,
            processing_started_at=datetime.utcnow()
        )
        self.db.add(book)
        self.db.commit()
        self.db.refresh(book)
        logger.info(f"Created book: {book.id}")
        return book
    
    def get_book(self, book_id: UUID) -> Book:
        """Buscar livro por ID"""
        book = self.db.query(Book).filter(Book.id == book_id).first()
        if not book:
            raise BookNotFoundError(str(book_id))
        return book
    
    def get_book_with_chapters(self, book_id: UUID) -> Book:
        """Buscar livro com todos os capítulos"""
        book = self.get_book(book_id)
        # Carregar capítulos (lazy loading)
        _ = book.chapters
        return book
    
    def list_books(
        self,
        skip: int = 0,
        limit: int = 100,
        status: Optional[BookStatus] = None
    ) -> List[Book]:
        """Listar livros com paginação"""
        query = self.db.query(Book)
        
        if status:
            query = query.filter(Book.status == status)
        
        return query.order_by(desc(Book.created_at)).offset(skip).limit(limit).all()
    
    def update_book(self, book_id: UUID, book_data: BookUpdate) -> Book:
        """Atualizar livro"""
        book = self.get_book(book_id)
        
        update_data = book_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(book, field, value)
        
        book.updated_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(book)
        logger.info(f"Updated book: {book.id}")
        return book
    
    def delete_book(self, book_id: UUID) -> None:
        """Deletar livro (hard delete)"""
        book = self.get_book(book_id)
        self.db.delete(book)
        self.db.commit()
        logger.info(f"Deleted book: {book_id}")
    
    def update_status(
        self,
        book_id: UUID,
        status: BookStatus,
        completed_at: bool = False
    ) -> Book:
        """Atualizar status do livro"""
        book = self.get_book(book_id)
        book.status = status
        
        if completed_at and status == BookStatus.COMPLETED:
            book.processing_completed_at = datetime.utcnow()
        
        book.updated_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(book)
        logger.info(f"Updated book {book_id} status to {status}")
        return book
    
    def update_total_chapters(self, book_id: UUID, total: int) -> Book:
        """Atualizar total de capítulos"""
        book = self.get_book(book_id)
        book.total_chapters = total
        self.db.commit()
        self.db.refresh(book)
        return book
    
    def check_and_update_completion(self, book_id: UUID) -> Book:
        """
        Verifica se todos os capítulos estão completos e atualiza status do livro
        
        Returns:
            Book: O livro atualizado
        """
        # Recarregar o livro com capítulos para garantir dados frescos
        self.db.expire_all()
        book = self.get_book_with_chapters(book_id)
        
        if not book:
            logger.error(f"Book {book_id} not found")
            raise ValueError(f"Book {book_id} not found")
        
        total_chapters = len(book.chapters) if book.chapters else 0
        completed_chapters = sum(1 for ch in book.chapters if ch.status.value == "Completed") if book.chapters else 0
        
        logger.debug(f"Checking completion for book {book_id}: {completed_chapters}/{total_chapters} chapters completed")
        
        if book.is_complete():
            if book.status != BookStatus.COMPLETED:
                logger.info(f"Book {book_id} is now complete ({completed_chapters}/{total_chapters} chapters), updating status to COMPLETED")
                book.status = BookStatus.COMPLETED
                book.processing_completed_at = datetime.utcnow()
                self.db.commit()
                self.db.refresh(book)
                logger.info(f"Book {book_id} successfully marked as COMPLETED")
            else:
                logger.debug(f"Book {book_id} already marked as COMPLETED")
        else:
            logger.debug(f"Book {book_id} not yet complete: {completed_chapters}/{total_chapters} chapters completed")
        
        return book

