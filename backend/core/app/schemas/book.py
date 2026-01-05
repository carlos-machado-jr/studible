from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from uuid import UUID
from app.models.book import BookStatus


class BookBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    author: str = Field(..., min_length=1, max_length=255)
    cover_path: Optional[str] = None


class BookCreate(BookBase):
    pass


class BookUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    author: Optional[str] = Field(None, min_length=1, max_length=255)
    cover_path: Optional[str] = None
    status: Optional[BookStatus] = None


class ChapterResponseSimple(BaseModel):
    id: UUID
    chapter_number: int
    title: Optional[str]
    status: str
    duration_minutes: Optional[float]
    
    class Config:
        from_attributes = True


class BookResponse(BaseModel):
    id: UUID
    title: str
    author: str
    cover_path: Optional[str]
    pdf_path: Optional[str]
    status: BookStatus
    total_chapters: Optional[int]
    processing_started_at: Optional[datetime]
    processing_completed_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime
    chapters: List[ChapterResponseSimple] = []
    
    class Config:
        from_attributes = True


class BookListResponse(BaseModel):
    id: UUID
    title: str
    author: str
    status: BookStatus
    total_chapters: Optional[int]
    created_at: datetime
    
    class Config:
        from_attributes = True


class BookUploadResponse(BaseModel):
    book_id: UUID
    title: str
    author: str
    status: BookStatus
    message: str


class BookStatusResponse(BaseModel):
    book_id: UUID
    status: BookStatus
    total_chapters: Optional[int]
    completed_chapters: int
    failed_chapters: int
    pending_chapters: int
    in_progress_chapters: int
    processing_started_at: Optional[datetime]
    processing_completed_at: Optional[datetime]
    total_duration_minutes: float

