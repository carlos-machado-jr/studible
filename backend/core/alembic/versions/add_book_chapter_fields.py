"""add_book_chapter_fields

Revision ID: add_book_chapter_fields
Revises: f3c95f38b36c
Create Date: 2025-01-20 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'add_book_chapter_fields'
down_revision = 'f3c95f38b36c'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Adicionar campos em Book
    op.add_column('books', sa.Column('pdf_path', sa.String(length=500), nullable=True))
    op.add_column('books', sa.Column('total_chapters', sa.Integer(), nullable=True))
    op.add_column('books', sa.Column('processing_started_at', sa.DateTime(timezone=True), nullable=True))
    op.add_column('books', sa.Column('processing_completed_at', sa.DateTime(timezone=True), nullable=True))
    
    # Adicionar campos em Chapter
    op.add_column('chapters', sa.Column('pdf_path', sa.String(length=500), nullable=True))
    op.add_column('chapters', sa.Column('script', sa.Text(), nullable=True))
    op.add_column('chapters', sa.Column('page_start', sa.Integer(), nullable=True))
    op.add_column('chapters', sa.Column('page_end', sa.Integer(), nullable=True))


def downgrade() -> None:
    # Remover campos de Chapter
    op.drop_column('chapters', 'page_end')
    op.drop_column('chapters', 'page_start')
    op.drop_column('chapters', 'script')
    op.drop_column('chapters', 'pdf_path')
    
    # Remover campos de Book
    op.drop_column('books', 'processing_completed_at')
    op.drop_column('books', 'processing_started_at')
    op.drop_column('books', 'total_chapters')
    op.drop_column('books', 'pdf_path')

