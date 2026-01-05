"""
Processador de PDF para extração de texto e validação
"""
import io
import httpx
from typing import Optional
from pypdf import PdfReader
from pypdf.errors import PdfReadError
import logging

logger = logging.getLogger(__name__)


class PDFProcessor:
    """Processador de PDF com suporte a download assíncrono e extração de texto"""
    
    async def download_pdf_from_url(self, pdf_url: str) -> bytes:
        """
        Download assíncrono do PDF usando signed URL
        
        Args:
            pdf_url: URL assinada do PDF
            
        Returns:
            bytes: Conteúdo do PDF em bytes
            
        Raises:
            ValueError: Se o download falhar
        """
        try:
            async with httpx.AsyncClient(timeout=httpx.Timeout(300.0)) as client:
                response = await client.get(pdf_url)
                response.raise_for_status()
                
                pdf_bytes = response.content
                logger.info(f"Downloaded PDF: {len(pdf_bytes)} bytes")
                return pdf_bytes
                
        except httpx.HTTPError as e:
            logger.error(f"Error downloading PDF from URL: {e}")
            raise ValueError(f"Failed to download PDF: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error downloading PDF: {e}")
            raise ValueError(f"Unexpected error downloading PDF: {str(e)}")
    
    def extract_text(self, pdf_bytes: bytes) -> str:
        """
        Extrair texto bruto do PDF usando PyPDF
        
        Args:
            pdf_bytes: Conteúdo do PDF em bytes
            
        Returns:
            str: Texto extraído do PDF
            
        Raises:
            ValueError: Se a extração falhar
        """
        try:
            pdf_file = io.BytesIO(pdf_bytes)
            reader = PdfReader(pdf_file)
            
            text_parts = []
            for page_num, page in enumerate(reader.pages, start=1):
                try:
                    page_text = page.extract_text()
                    if page_text.strip():
                        text_parts.append(page_text)
                except Exception as e:
                    logger.warning(f"Error extracting text from page {page_num}: {e}")
                    continue
            
            full_text = "\n\n".join(text_parts)
            logger.info(f"Extracted {len(full_text)} characters from PDF ({len(reader.pages)} pages)")
            
            if not full_text.strip():
                raise ValueError("No text could be extracted from PDF")
            
            return full_text
            
        except PdfReadError as e:
            logger.error(f"Error reading PDF: {e}")
            raise ValueError(f"Invalid PDF format: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error extracting text: {e}")
            raise ValueError(f"Failed to extract text: {str(e)}")
    
    def validate_pdf(self, pdf_bytes: bytes) -> bool:
        """
        Validar formato e estrutura do PDF
        
        Args:
            pdf_bytes: Conteúdo do PDF em bytes
            
        Returns:
            bool: True se válido, False caso contrário
        """
        try:
            pdf_file = io.BytesIO(pdf_bytes)
            reader = PdfReader(pdf_file)
            
            # Verificar se tem páginas
            if len(reader.pages) == 0:
                logger.warning("PDF has no pages")
                return False
            
            # Tentar ler primeira página
            first_page = reader.pages[0]
            _ = first_page.extract_text()
            
            logger.info(f"PDF validated: {len(reader.pages)} pages")
            return True
            
        except Exception as e:
            logger.error(f"PDF validation failed: {e}")
            return False
    
    def get_page_count(self, pdf_bytes: bytes) -> int:
        """
        Obter número de páginas do PDF
        
        Args:
            pdf_bytes: Conteúdo do PDF em bytes
            
        Returns:
            int: Número de páginas
        """
        try:
            pdf_file = io.BytesIO(pdf_bytes)
            reader = PdfReader(pdf_file)
            return len(reader.pages)
        except Exception as e:
            logger.error(f"Error getting page count: {e}")
            return 0

