from sqlalchemy import Column, String, Integer, Text, Numeric, ForeignKey, DateTime, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid
import enum
from app.core.database import Base

class ChapterStatus(str, enum.Enum):
    PENDING = "Pending"
    IN_PROGRESS = "In Progress"
    COMPLETED = "Completed"
    FAILED = "Failed"

class Chapter(Base):
    __tablename__ = "chapters"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    book_id = Column(UUID(as_uuid=True), ForeignKey("books.id"), nullable=False)
    chapter_number = Column(Integer, nullable=False)
    title = Column(String(255), nullable=True)
    status = Column(SQLEnum(ChapterStatus), default=ChapterStatus.PENDING)
    pdf_path = Column(String(500), nullable=True)  # Caminho do PDF do capítulo no storage
    extracted_text = Column(Text, nullable=True)
    script = Column(Text, nullable=True)  # Roteiro gerado (opcional, para debug)
    audio_url = Column(String(500), nullable=True)
    duration_minutes = Column(Numeric(10, 2), nullable=True)
    page_start = Column(Integer, nullable=True)  # Página inicial do capítulo
    page_end = Column(Integer, nullable=True)  # Página final do capítulo
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationship
    book = relationship("Book", back_populates="chapters")
    
    def is_ready(self) -> bool:
        """Verifica se o capítulo está pronto (tem áudio)"""
        return self.status.value == "Completed" and self.audio_url is not None

