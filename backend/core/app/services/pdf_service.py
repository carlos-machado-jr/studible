from pypdf import PdfReader, PdfWriter
from typing import Dict, List, Optional
import io
import logging
from app.exceptions import ProcessingError

logger = logging.getLogger(__name__)


class PDFService:
    def extract_metadata(self, pdf_file: bytes) -> Dict[str, any]:
        """
        Extrai metadados do PDF: título, autor, número de páginas
        """
        try:
            pdf_stream = io.BytesIO(pdf_file)
            reader = PdfReader(pdf_stream)
            
            metadata = reader.metadata or {}
            
            title = (
                metadata.get('/Title', '') or
                metadata.get('Title', '') or
                'Untitled Book'
            )
            
            author = (
                metadata.get('/Author', '') or
                metadata.get('Author', '') or
                'Unknown Author'
            )
            
            num_pages = len(reader.pages)
            
            logger.info(f"Extracted metadata: title={title}, author={author}, pages={num_pages}")
            
            return {
                "title": title.strip(),
                "author": author.strip(),
                "num_pages": num_pages
            }
        except Exception as e:
            logger.error(f"Error extracting PDF metadata: {e}")
            raise ProcessingError(f"Failed to extract PDF metadata: {str(e)}")
    
    def identify_chapters(self, pdf_file: bytes) -> List[Dict[str, any]]:
        """
        Identifica capítulos no PDF usando heurísticas simples
        Retorna: [{"number": 1, "title": "...", "page_start": 1, "page_end": 20}, ...]
        
        Estratégia:
        1. Buscar índice (TOC) se existir
        2. Buscar padrões de títulos de capítulos (números, palavras-chave)
        3. Se não encontrar, dividir por número fixo de páginas (20 páginas por capítulo)
        """
        try:
            pdf_stream = io.BytesIO(pdf_file)
            reader = PdfReader(pdf_stream)
            num_pages = len(reader.pages)
            
            chapters = []
            
            # Tentar identificar capítulos por padrões de texto
            chapter_patterns = [
                "capítulo", "chapter", "capitulo",
                "parte", "part", "seção", "section"
            ]
            
            # Buscar nas primeiras páginas por índice
            toc_found = False
            toc_pages = min(10, num_pages)
            
            for page_num in range(toc_pages):
                try:
                    page = reader.pages[page_num]
                    text = page.extract_text().lower()
                    
                    # Verificar se é uma página de índice
                    if any(pattern in text for pattern in chapter_patterns):
                        toc_found = True
                        # Tentar extrair números de capítulos
                        # Implementação simplificada: buscar números seguidos de texto
                        lines = text.split('\n')
                        chapter_numbers = []
                        
                        for line in lines:
                            line = line.strip()
                            # Buscar padrão: número seguido de texto (ex: "1. Título" ou "Capítulo 1")
                            if any(char.isdigit() for char in line[:10]):
                                # Tentar extrair número
                                words = line.split()
                                for i, word in enumerate(words):
                                    if word.isdigit() and int(word) > 0:
                                        chapter_numbers.append({
                                            "number": int(word),
                                            "page": page_num + 1,
                                            "title": " ".join(words[i+1:i+5])[:100] if i+1 < len(words) else f"Chapter {word}"
                                        })
                                        break
                        
                        if chapter_numbers:
                            # Criar capítulos baseados no índice encontrado
                            for i, ch_info in enumerate(chapter_numbers):
                                page_start = ch_info["page"]
                                page_end = (
                                    chapter_numbers[i+1]["page"] - 1
                                    if i+1 < len(chapter_numbers)
                                    else num_pages
                                )
                                
                                chapters.append({
                                    "number": ch_info["number"],
                                    "title": ch_info["title"],
                                    "page_start": page_start,
                                    "page_end": page_end
                                })
                            
                            logger.info(f"Found {len(chapters)} chapters from TOC")
                            break
                except Exception as e:
                    logger.warning(f"Error processing page {page_num} for TOC: {e}")
                    continue
            
            # Se não encontrou capítulos pelo índice, dividir por páginas fixas
            if not chapters:
                pages_per_chapter = 20
                num_chapters = (num_pages + pages_per_chapter - 1) // pages_per_chapter
                
                for i in range(num_chapters):
                    page_start = i * pages_per_chapter + 1
                    page_end = min((i + 1) * pages_per_chapter, num_pages)
                    
                    chapters.append({
                        "number": i + 1,
                        "title": f"Chapter {i + 1}",
                        "page_start": page_start,
                        "page_end": page_end
                    })
                
                logger.info(f"Divided PDF into {len(chapters)} chapters by fixed pages")
            
            return chapters
        except Exception as e:
            logger.error(f"Error identifying chapters: {e}")
            raise ProcessingError(f"Failed to identify chapters: {str(e)}")
    
    def extract_chapter_pages(
        self,
        pdf_file: bytes,
        page_start: int,
        page_end: int
    ) -> bytes:
        """
        Extrai páginas específicas do PDF e gera novo PDF
        page_start e page_end são 1-indexed (primeira página = 1)
        """
        try:
            pdf_stream = io.BytesIO(pdf_file)
            reader = PdfReader(pdf_stream)
            
            writer = PdfWriter()
            
            # Converter para 0-indexed
            start_idx = max(0, page_start - 1)
            end_idx = min(len(reader.pages), page_end)
            
            for page_num in range(start_idx, end_idx):
                writer.add_page(reader.pages[page_num])
            
            # Gerar PDF em bytes
            output_stream = io.BytesIO()
            writer.write(output_stream)
            output_bytes = output_stream.getvalue()
            output_stream.close()
            
            logger.info(f"Extracted pages {page_start}-{page_end} into new PDF ({len(output_bytes)} bytes)")
            
            return output_bytes
        except Exception as e:
            logger.error(f"Error extracting chapter pages: {e}")
            raise ProcessingError(f"Failed to extract chapter pages: {str(e)}")

