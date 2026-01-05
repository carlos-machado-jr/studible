# Exemplos de Uso do podcast.py

## Uso Básico

```bash
python podcast.py \
  --book-dir "Agentic Design Patterns" \
  --chapter-path "Agentic Design Patterns/20. Chapter 10_ Model Context Protocol (MCP) (code).pdf" \
  --mode blocks
```

## Modo Completo (Roteiro Inteiro)

```bash
python podcast.py \
  --book-dir "Agentic Design Patterns" \
  --chapter-path "Agentic Design Patterns/20. Chapter 10_ Model Context Protocol (MCP) (code).pdf" \
  --mode full
```

## Estrutura de Saída Gerada

Após a execução, os arquivos serão salvos em:

```
Agentic Design Patterns/
├── [PDFs dos capítulos...]
├── output/
│   ├── audio/
│   │   └── Chapter_10_Model_Context_Protocol_MCP_code.mp3
│   └── scripts/
│       └── Chapter_10_Model_Context_Protocol_MCP_code.txt
```

## Processando Múltiplos Capítulos

Para processar vários capítulos, você pode criar um script bash:

```bash
#!/bin/bash

BOOK_DIR="Agentic Design Patterns"

# Lista de capítulos
CHAPTERS=(
  "8. Chapter 1_ Prompt Chaining (code).pdf"
  "10. Chapter 2_ Routing (code).pdf"
  "14. Chapter 4_ Reflection (code).pdf"
)

for chapter in "${CHAPTERS[@]}"; do
  echo "Processando: $chapter"
  python podcast.py \
    --book-dir "$BOOK_DIR" \
    --chapter-path "$BOOK_DIR/$chapter" \
    --mode blocks
done
```

## Argumentos Disponíveis

- `--book-dir` (obrigatório): Caminho da pasta raiz do livro
- `--chapter-path` (obrigatório): Caminho completo do arquivo PDF do capítulo
- `--mode` (opcional): `blocks` (padrão) ou `full`
  - `blocks`: Divide o roteiro em blocos de 4 falas para processamento paralelo
  - `full`: Processa o roteiro completo de uma vez

## Validações Automáticas

O script valida automaticamente:
- ✅ Se a pasta do livro existe
- ✅ Se o arquivo do capítulo existe
- ✅ Se o arquivo é um PDF válido
- ✅ Cria automaticamente a estrutura de diretórios de saída

