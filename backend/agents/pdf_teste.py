import fitz
import os
import json
import argparse
import sys
from pydantic import BaseModel, Field
from typing import Optional
from agno.agent import Agent
from agno.models.google import Gemini
from agno.media import File
from pathlib import Path

from dotenv import load_dotenv
load_dotenv()


class Metadata(BaseModel):
    titulo: str = Field(description="O título do livro")
    autor: str = Field(description="O autor do livro")
    editora: str = Field(description="A editora do livro")
    ano: Optional[int] = Field(description="O ano de publicação do livro")
    isbn: Optional[str] = Field(description="O ISBN do livro")
    numero_de_paginas: int = Field(description="O número de páginas do livro")


class Chapter(BaseModel):
    title: str = Field(description="O título do capítulo")
    start_page: int = Field(description="A página inicial do capítulo")
    end_page: int = Field(description="A página final do capítulo")


class Book(BaseModel):
    metadata: Metadata
    chapters: list[Chapter]


def sanitize_filename(filename: str) -> str:
    """
    Sanitiza um nome de arquivo removendo ou substituindo caracteres inválidos.
    
    Remove caracteres inválidos em sistemas de arquivos: /, \\, :, *, ?, ", <, >, |
    Substitui por underscore (_) e substitui espaços por underscores.
    Preserva acentos e caracteres Unicode válidos.
    """
    import re
    # Caracteres inválidos em nomes de arquivos/diretórios
    invalid_chars = r'[<>:"/\\|?*]'
    # Substitui caracteres inválidos por underscore
    sanitized = re.sub(invalid_chars, '_', filename)
    # Substitui espaços por underscores
    sanitized = sanitized.replace(' ', '_')
    # Remove underscores múltiplos
    sanitized = re.sub(r'_+', '_', sanitized)
    # Remove underscores no início e fim
    sanitized = sanitized.strip('_')
    # Remove pontos no início e fim (podem causar problemas em alguns sistemas)
    sanitized = sanitized.strip('.')
    # Se ficar vazio após sanitização, retorna um nome padrão
    if not sanitized:
        sanitized = "arquivo_sem_nome"
    return sanitized


def get_chapters_from_toc(toc, total_pages) -> list[Chapter]:
    chapters = []
    for i, (level, title, page) in enumerate(toc):
        if i < len(toc) - 1:
            # A página final é a página inicial do próximo capítulo - 1
            end_page = toc[i + 1][2] - 1
        else:
            # Para o último capítulo, a página final é a última página do documento
            end_page = total_pages
        
        chapters.append(
            Chapter(
                title=title,
                start_page=page,
                end_page=end_page
            )
        )
    return chapters



def get_chapters_from_ai(filename: str) -> Book:
    agent = Agent(
        model=Gemini(id="gemini-2.5-flash-lite-preview-09-2025", temperature=0.0),  # Alternativa: usar Gemini se OpenAI continuar com problemas
        debug_mode=True,
        output_schema=Book,
        # reasoning=True,
        reasoning_model=Gemini(id="gemini-2.5-flash-lite-preview-09-2025", temperature=0.0),
        system_message="""
[SYSTEM — OUTPUT MUST MATCH SCHEMA]
Return ONLY one valid JSON object that conforms EXACTLY to the `Book` schema provided by the system.
No other output is allowed (no headings, no markdown, no debug, no explanations, no extra keys).

[LANGUAGE]
- Output field names must be exactly as in the `Book` schema (e.g., "metadata", "chapters", and the metadata keys in Portuguese).
- Output values must be in Portuguese (Brazil) when applicable.
- Do NOT translate chapter titles; keep titles exactly as written by the author.

[HARD CONSTRAINTS]
- You MUST NOT output any keys not present in the `Book` schema.
  Examples of forbidden keys: "prefacio", "sumario", "indice", "debug", "notes", "analysis".
- If the schema does not contain a field, you cannot output it.
- If any value is unknown, set it to null in the appropriate existing field.

[GOAL]
Populate `Book` with:
1) `metadata` extracted from the book.
2) `chapters`: the ordered list of valid chapters/sections (including "Introdução" if present)
   with correct `start_page` and `end_page`.

[WHAT COUNTS AS A CHAPTER FOR `chapters`]
Include ONLY main reading sections, in the author’s order:
- "Introdução" (if present as a real section/header/TOC entry)
- All main chapters/sections, even if the book does not use the word "Capítulo"

Exclude (never include in `chapters`):
- Prefácio
- Índice / Sumário
- Part dividers like “PARTE I”, “PARTE II” (do not output them as chapters)
- End matter (e.g., O autor, Agradecimentos, Referências bibliográficas)

[IMPORTANT: TABLES / FORMS / BLANK PAGES]
Pages containing tables/forms/exercises and blank pages MUST be included inside the surrounding chapter’s page range.
They do NOT create new chapters and they MUST NOT be skipped.

[INTERNAL PROCEDURE — DO NOT OUTPUT THESE STEPS]
You MUST do the following internally, but your final output must be ONLY the `Book` JSON:

Step 1 — Draft chapter starts:
- Identify an initial list of chapter entries with (title, start_page).
- Use TOC and visible headers to identify starts.

Step 2 — Normalize pagination by correction (NOT by guessing):
Given the ordered list of chapters by start_page:
For each pair of consecutive chapters i and i+1:
- If chapters[i].end_page is missing OR creates a gap OR creates an overlap,
  then set:
  chapters[i].end_page = chapters[i+1].start_page - 1

This single rule MUST fix:
- gaps (missing pages between chapters)
- overlaps (a chapter ending after the next starts)
- pages that look empty but contain tables/forms (they must be absorbed, not skipped)

Step 3 — Validity checks (must pass):
- Chapters must be sorted by start_page ascending.
- For every chapter: start_page <= end_page.
- No overlaps and no gaps between consecutive chapters:
  chapters[i].end_page + 1 == chapters[i+1].start_page
- "Introdução" must not overlap with the next chapter.
- Ensure excluded sections (Prefácio, PART dividers, end matter) are NOT present in `chapters`.

[FEW-SHOT EXAMPLE 1 — GAP FIX]
Draft (internal):
- Introdução start=11 end=15
- Capítulo 1 start=18 end=26
Normalization required:
- Introdução end must become 17 (absorbs pages 16-17: blank/part/table/etc.)
Final (output chapters):
- Introdução 11–17
- Capítulo 1 18–26

[FEW-SHOT EXAMPLE 2 — OVERLAP FIX]
Draft (internal):
- Introdução start=11 end=26
- Capítulo 1 start=18 end=26
Normalization required:
- Introdução end must become 17 (next.start - 1)
Final:
- Introdução 11–17
- Capítulo 1 18–26

[FINAL OUTPUT]
Return ONLY the `Book` JSON object.

        """
    )
    run_output = agent.run(
        input=f"""
        Analise o livro e extraia os metadados e a lista de capítulos:
        {filename}

        Lembre-se:
        1. Identifique o título, autor, editora e outras informações para 'metadata'.
        2. Liste todos os capítulos com seus títulos originais e intervalos de páginas corretos.
        3. Siga rigorosamente as instruções do sistema sobre o que incluir/excluir.
        """,
        files=[File(filename=filename, filepath=Path(filename), mime_type="application/pdf")]
    )

    return run_output.content


def parse_arguments():
    """
    Configura e processa os argumentos de linha de comando.
    """
    parser = argparse.ArgumentParser(
        description='Processa um arquivo PDF de livro, extraindo metadados e dividindo em capítulos.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos de uso:
  %(prog)s --pdf "livro.pdf"
  %(prog)s -p "livro.pdf" --output ./saida
  %(prog)s --pdf "Agentic_Design_Patterns.pdf" -o ./capitulos
        """
    )
    
    parser.add_argument(
        '--pdf', '-p',
        type=str,
        required=True,
        help='Caminho do arquivo PDF do livro a ser processado'
    )
    
    parser.add_argument(
        '--output', '-o',
        type=str,
        default='.',
        help='Diretório de saída para os capítulos (padrão: diretório atual)'
    )
    
    return parser.parse_args()


def validate_pdf_file(filename: str) -> None:
    """
    Valida se o arquivo PDF existe e é válido.
    
    Args:
        filename: Caminho do arquivo PDF
        
    Raises:
        FileNotFoundError: Se o arquivo não existe
        ValueError: Se o arquivo não é um PDF válido
    """
    # Verifica se o arquivo existe
    if not os.path.exists(filename):
        raise FileNotFoundError(f"Erro: O arquivo '{filename}' não foi encontrado.")
    
    # Verifica se é um arquivo (não diretório)
    if not os.path.isfile(filename):
        raise ValueError(f"Erro: '{filename}' não é um arquivo válido.")
    
    # Verifica extensão .pdf
    if not filename.lower().endswith('.pdf'):
        raise ValueError(f"Erro: O arquivo '{filename}' não possui extensão .pdf")
    
    # Tenta abrir o PDF para validar
    try:
        test_doc = fitz.open(filename)
        test_doc.close()
    except Exception as e:
        raise ValueError(f"Erro: Não foi possível abrir o arquivo PDF '{filename}'. Detalhes: {e}")


def main():
    """
    Função principal que processa o PDF e gera os capítulos.
    """
    # Parse dos argumentos
    args = parse_arguments()
    filename = args.pdf
    output_dir = args.output
    
    try:
        # Validação do arquivo PDF
        print(f"Validando arquivo: {filename}")
        validate_pdf_file(filename)
        
        # Abre o documento PDF
        print(f"Abrindo documento PDF...")
        doc = fitz.open(filename)
        
        # # Tenta reparar o PDF se estiver corrompido (comum em arquivos que dão 'object out of range')
        # try:
        #     print("Reconstruindo PDF...")
        #     repair_buffer = doc.tobytes(clean=True, garbage=4, deflate=True)
        #     doc.close()
        #     doc = fitz.open("pdf", repair_buffer)
        #     print("PDF reconstruído com sucesso para evitar erros de objetos corrompidos.")
        # except Exception as e:
        #     print(f"Aviso: Não foi possível reconstruir o PDF: {e}. Prosseguindo com o original.")
        #     # Se falhou a reconstrução, reabre o original
        #     if doc.is_closed:
        #         doc = fitz.open(filename)
        
        total_pages = doc.page_count
        print(f"Documento possui {total_pages} páginas")
        
        # Extrai informações do livro usando IA
        print("Extraindo metadados e capítulos usando IA...")
        book = get_chapters_from_ai(filename)
        
        if not book:
            raise ValueError("Não foi possível obter os capítulos do livro")
        
        # Ajuste de páginas para evitar gaps e garantir cobertura total do livro
        if book.chapters:
            # Garante que os capítulos estejam em ordem de página
            book.chapters.sort(key=lambda x: x.start_page)
            
            # Remove capítulos que tenham a mesma página inicial (prováveis duplicatas ou subseções)
            unique_chapters = []
            seen_pages = set()
            for ch in book.chapters:
                if ch.start_page not in seen_pages:
                    unique_chapters.append(ch)
                    seen_pages.add(ch.start_page)
            book.chapters = unique_chapters

            # O primeiro capítulo sempre começa na página 1
            book.chapters[0].start_page = 1

            # Garante que o primeiro capítulo tenha "Introdução" no título
            if "introdução" not in book.chapters[0].title.lower():
                book.chapters[0].title = f"Introdução - {book.chapters[0].title}"
                
            # Normaliza os intervalos de páginas entre os capítulos
            for i in range(len(book.chapters)):
                if i < len(book.chapters) - 1:
                    # O fim do capítulo atual é o anterior ao início do próximo
                    book.chapters[i].end_page = max(book.chapters[i].start_page, book.chapters[i + 1].start_page - 1)
                else:
                    # O último capítulo sempre vai até o final do livro
                    book.chapters[i].end_page = total_pages
                    # Nomeia o último capítulo como "Capítulo Final - [nome_real]"
                    if not book.chapters[i].title.lower().startswith("capítulo final"):
                        book.chapters[i].title = f"Capítulo Final - {book.chapters[i].title}"
        
        print(f"Livro: {book.metadata.titulo}")
        print(f"Autor: {book.metadata.autor}")
        print(f"Capítulos encontrados: {len(book.chapters)}")
        
        # Criar diretório de saída
        sanitized_title = sanitize_filename(book.metadata.titulo)
        output_path = os.path.join(output_dir, sanitized_title)
        os.makedirs(output_path, exist_ok=True)
        print(f"\nSalvando capítulos em: {output_path}")
        
        # Criar e salvar capítulos
        for i, chapter in enumerate(book.chapters):
            sanitized_chapter_title = sanitize_filename(chapter.title)
            chapter_filename = f"{i+1}._{sanitized_chapter_title}.pdf"
            chapter_path = os.path.join(output_path, chapter_filename)
            
            print(f"  [{i+1}/{len(book.chapters)}] {chapter.title} (páginas {chapter.start_page}-{chapter.end_page})")
            
            new_doc = fitz.open()  # Cria documento vazio
            try:
                # Tenta inserir o intervalo completo primeiro (mais eficiente)
                new_doc.insert_pdf(doc, from_page=chapter.start_page - 1, to_page=chapter.end_page - 1)
            except Exception as e:
                print(f"    Aviso: Erro ao inserir intervalo {chapter.start_page}-{chapter.end_page}. Tentando página por página...")
                # Fallback: insere página por página para isolar o erro
                for p in range(chapter.start_page - 1, chapter.end_page):
                    try:
                        new_doc.insert_pdf(doc, from_page=p, to_page=p)
                    except Exception as pe:
                        print(f"    Erro na página {p+1}: {pe}. Tentando sem anotações/links...")
                        try:
                            # Tenta sem anotações e links, que costumam causar erros de 'object out of range'
                            new_doc.insert_pdf(doc, from_page=p, to_page=p, annots=False, links=False)
                        except Exception as pe2:
                            print(f"    Erro persistente na página {p+1}. Tentando cópia profunda...")
                            try:
                                # Tenta fullcopy_page (assinatura: pno, src=None)
                                new_doc.fullcopy_page(p, src=doc)
                            except Exception as fe:
                                print(f"    Não foi possível recuperar a página {p+1}: {fe}")
            
            new_doc.save(chapter_path)
            new_doc.close()
        
        doc.close()
        print(f"\n✓ Processamento concluído com sucesso!")
        print(f"✓ {len(book.chapters)} capítulos salvos em: {output_path}")
        
    except FileNotFoundError as e:
        print(f"\n{e}", file=sys.stderr)
        sys.exit(1)
    except ValueError as e:
        print(f"\n{e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"\nErro inesperado: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()