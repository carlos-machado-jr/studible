from sqlalchemy import Column, String, DateTime, Enum as SQLEnum, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid
from app.core.database import Base
import enum

class BookStatus(str, enum.Enum):
    PROCESSING = "Processing"
    COMPLETED = "Completed"
    FAILED = "Failed"

class Book(Base):
    __tablename__ = "books"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(255), nullable=False)
    author = Column(String(255), nullable=False)
    cover_path = Column(String(500), nullable=True)
    pdf_path = Column(String(500), nullable=True)  # Caminho do PDF completo no storage
    status = Column(SQLEnum(BookStatus), default=BookStatus.PROCESSING)
    total_chapters = Column(Integer, nullable=True)  # Total de capítulos identificados
    processing_started_at = Column(DateTime(timezone=True), nullable=True)
    processing_completed_at = Column(DateTime(timezone=True), nullable=True)
    user_id = Column(UUID(as_uuid=True), nullable=True)  # For future multi-tenancy
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationship
    chapters = relationship("Chapter", back_populates="book", cascade="all, delete-orphan")
    
    def is_complete(self) -> bool:
        """Verifica se todos os capítulos foram processados"""
        if not self.chapters:
            return False
        return all(chapter.status.value == "Completed" for chapter in self.chapters)
    
    def get_total_duration(self) -> float:
        """Retorna a duração total em minutos de todos os capítulos"""
        total = 0.0
        for chapter in self.chapters:
            if chapter.duration_minutes:
                total += float(chapter.duration_minutes)
        return total

