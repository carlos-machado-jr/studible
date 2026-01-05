from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from uuid import UUID
from app.models.chapter import ChapterStatus


class ChapterBase(BaseModel):
    chapter_number: int = Field(..., gt=0)
    title: Optional[str] = Field(None, max_length=255)
    page_start: Optional[int] = Field(None, ge=1)
    page_end: Optional[int] = Field(None, ge=1)


class ChapterCreate(ChapterBase):
    book_id: UUID


class ChapterUpdate(BaseModel):
    title: Optional[str] = Field(None, max_length=255)
    status: Optional[ChapterStatus] = None
    extracted_text: Optional[str] = None
    script: Optional[str] = None
    audio_url: Optional[str] = None
    duration_minutes: Optional[float] = Field(None, ge=0)


class ChapterResponse(BaseModel):
    id: UUID
    book_id: UUID
    chapter_number: int
    title: Optional[str]
    status: ChapterStatus
    pdf_path: Optional[str]
    extracted_text: Optional[str]
    script: Optional[str]
    audio_url: Optional[str]
    duration_minutes: Optional[float]
    page_start: Optional[int]
    page_end: Optional[int]
    created_at: datetime
    updated_at: datetime
    signed_pdf_url: Optional[str] = None  # URL assinada quando necessário
    signed_audio_url: Optional[str] = None  # URL assinada quando necessário
    
    class Config:
        from_attributes = True


class ChapterListResponse(BaseModel):
    id: UUID
    chapter_number: int
    title: Optional[str]
    status: ChapterStatus
    duration_minutes: Optional[float]
    created_at: datetime
    
    class Config:
        from_attributes = True


class ChapterAudioUrlResponse(BaseModel):
    chapter_id: UUID
    audio_url: str
    expires_at: datetime

