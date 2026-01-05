from app.models.book import Book
from app.models.chapter import Chapter
from app.core.database import Base

# Import all models so Alembic can find them
__all__ = ["Book", "Chapter", "Base"]

