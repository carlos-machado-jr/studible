from sqlalchemy.orm import Session
from sqlalchemy import asc
from typing import List, Optional
from uuid import UUID
from datetime import datetime
from app.models.chapter import Chapter, ChapterStatus
from app.schemas.chapter import ChapterCreate, ChapterUpdate
from app.exceptions import ChapterNotFoundError
import logging

logger = logging.getLogger(__name__)


class ChapterService:
    def __init__(self, db: Session):
        self.db = db
    
    def create_chapter(self, chapter_data: ChapterCreate, pdf_path: Optional[str] = None) -> Chapter:
        """Criar novo capítulo"""
        chapter = Chapter(
            book_id=chapter_data.book_id,
            chapter_number=chapter_data.chapter_number,
            title=chapter_data.title,
            pdf_path=pdf_path,
            page_start=chapter_data.page_start,
            page_end=chapter_data.page_end,
            status=ChapterStatus.PENDING
        )
        self.db.add(chapter)
        self.db.commit()
        self.db.refresh(chapter)
        logger.info(f"Created chapter: {chapter.id} for book {chapter_data.book_id}")
        return chapter
    
    def get_chapter(self, chapter_id: UUID) -> Chapter:
        """Buscar capítulo por ID"""
        chapter = self.db.query(Chapter).filter(Chapter.id == chapter_id).first()
        if not chapter:
            raise ChapterNotFoundError(str(chapter_id))
        return chapter
    
    def list_chapters_by_book(
        self,
        book_id: UUID,
        skip: int = 0,
        limit: int = 100
    ) -> List[Chapter]:
        """Listar capítulos de um livro"""
        return (
            self.db.query(Chapter)
            .filter(Chapter.book_id == book_id)
            .order_by(asc(Chapter.chapter_number))
            .offset(skip)
            .limit(limit)
            .all()
        )
    
    def list_pending_chapters(self, book_id: UUID) -> List[Chapter]:
        """Listar capítulos pendentes de um livro"""
        return (
            self.db.query(Chapter)
            .filter(
                Chapter.book_id == book_id,
                Chapter.status == ChapterStatus.PENDING
            )
            .order_by(asc(Chapter.chapter_number))
            .all()
        )
    
    def update_chapter(self, chapter_id: UUID, chapter_data: ChapterUpdate) -> Chapter:
        """Atualizar capítulo"""
        chapter = self.get_chapter(chapter_id)
        
        update_data = chapter_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(chapter, field, value)
        
        chapter.updated_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(chapter)
        logger.info(f"Updated chapter: {chapter_id}")
        return chapter
    
    def update_status(self, chapter_id: UUID, status: ChapterStatus) -> Chapter:
        """Atualizar status do capítulo"""
        chapter = self.get_chapter(chapter_id)
        chapter.status = status
        chapter.updated_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(chapter)
        logger.info(f"Updated chapter {chapter_id} status to {status}")
        return chapter
    
    def update_audio_url(
        self,
        chapter_id: UUID,
        audio_url: str,
        duration_minutes: Optional[float] = None
    ) -> Chapter:
        """Atualizar URL do áudio e duração"""
        chapter = self.get_chapter(chapter_id)
        chapter.audio_url = audio_url
        if duration_minutes is not None:
            chapter.duration_minutes = duration_minutes
        chapter.status = ChapterStatus.COMPLETED
        chapter.updated_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(chapter)
        logger.info(f"Updated chapter {chapter_id} audio URL")
        return chapter
    
    def update_extracted_text(
        self,
        chapter_id: UUID,
        extracted_text: str,
        script: Optional[str] = None
    ) -> Chapter:
        """Atualizar texto extraído e roteiro"""
        chapter = self.get_chapter(chapter_id)
        chapter.extracted_text = extracted_text
        if script:
            chapter.script = script
        # NÃO sobrescrever se já está COMPLETED
        if chapter.status != ChapterStatus.COMPLETED:
            chapter.status = ChapterStatus.IN_PROGRESS
        chapter.updated_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(chapter)
        logger.info(f"Updated chapter {chapter_id} extracted text")
        return chapter

