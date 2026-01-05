# Etapa 2: Backend CRUD - API e Lógica de Negócio

## Objetivo

Desenvolver a API REST principal usando FastAPI, focada em operações CRUD e gerenciamento de livros e capítulos. Este backend será responsável por toda a lógica de negócio relacionada a dados, incluindo upload de PDFs, chunking por capítulos e orquestração do processamento assíncrono.

## Duração Estimada

7-10 dias

## Dependências

- Etapa 1 concluída (Setup e Infraestrutura Base)

## Visão Geral do Fluxo

O processo completo envolve:
1. Upload do PDF completo do livro
2. Extração de metadados (título, autor)
3. Chunking assíncrono: identificação e separação por capítulos
4. Criação de registros no banco (Book + Chapters)
5. Envio automático dos capítulos para processamento pelos agentes
6. Recebimento de atualizações via webhook quando processamento concluir

## Tarefas Detalhadas

### 2.1 Estrutura do Projeto Backend CRUD

#### 2.1.1 Criação da Estrutura Base
- [ ] Criar estrutura de diretórios:
```
backend/core/
├── app/
│   ├── __init__.py
│   ├── main.py              # Entry point FastAPI
│   ├── exceptions.py        # Exceptions customizadas
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py        # Configurações
│   │   └── database.py      # Conexão com PostgreSQL
│   ├── models/              # SQLAlchemy models
│   │   ├── __init__.py
│   │   ├── book.py
│   │   └── chapter.py
│   ├── schemas/             # Pydantic schemas
│   │   ├── __init__.py
│   │   ├── book.py
│   │   └── chapter.py
│   ├── api/                 # Rotas da API
│   │   ├── __init__.py
│   │   ├── deps.py          # Dependências (db)
│   │   └── routes/
│   │       ├── __init__.py
│   │       ├── books.py
│   │       ├── chapters.py
│   │       └── webhooks.py
│   ├── services/            # Lógica de negócio
│   │   ├── __init__.py
│   │   ├── book_service.py
│   │   ├── chapter_service.py
│   │   ├── storage_service.py
│   │   ├── pdf_service.py   # Processamento de PDF
│   │   └── book_processing_service.py  # Orquestração de processamento
│   ├── utils/               # Utilitários
│   │   ├── __init__.py
│   │   └── storage.py       # Helpers MinIO
│   └── tasks/               # Tarefas assíncronas (background)
│       ├── __init__.py
│       └── process_book.py  # Processamento assíncrono de livro
├── alembic/                 # Migrações
├── tests/                   # Testes
├── pyproject.toml
└── .env.example
```

#### 2.1.2 Configuração do FastAPI
- [ ] Criar `app/main.py` com aplicação FastAPI básica
- [ ] Configurar CORS
- [ ] Configurar middleware de logging
- [ ] Configurar exception handlers
- [ ] Configurar documentação Swagger/OpenAPI

### 2.2 Modelos de Dados (SQLAlchemy)

#### 2.2.1 Modelo Book
- [ ] Criar `app/models/book.py` com:
  - `id`: UUID (Primary Key)
  - `title`: String (obrigatório)
  - `author`: String (obrigatório)
  - `cover_path`: String (URL ou caminho, opcional)
  - `pdf_path`: String (caminho do PDF completo no storage)
  - `status`: Enum ('Processing', 'Completed', 'Failed')
  - `total_chapters`: Integer (total de capítulos identificados)
  - `processing_started_at`: DateTime (quando iniciou processamento)
  - `processing_completed_at`: DateTime (quando concluiu)
  - `created_at`: DateTime
  - `updated_at`: DateTime
  - Relacionamento com `Chapter` (one-to-many)
  - Métodos helper (ex: `is_complete()`, `get_total_duration()`)

#### 2.2.2 Modelo Chapter
- [ ] Criar `app/models/chapter.py` com:
  - `id`: UUID (Primary Key)
  - `book_id`: Foreign Key para Book
  - `chapter_number`: Integer
  - `title`: String (título do capítulo, opcional)
  - `status`: Enum ('Pending', 'In Progress', 'Completed', 'Failed')
  - `pdf_path`: String (caminho do PDF do capítulo no storage)
  - `extracted_text`: Text (texto completo extraído)
  - `script`: Text (roteiro gerado, opcional para debug)
  - `audio_url`: String (URL do áudio no storage)
  - `duration_minutes`: Decimal
  - `page_start`: Integer (página inicial do capítulo no PDF original)
  - `page_end`: Integer (página final do capítulo no PDF original)
  - `created_at`: DateTime
  - `updated_at`: DateTime
  - Relacionamento com `Book` (many-to-one)
  - Métodos helper (ex: `is_ready()`, `get_signed_pdf_url()`)

#### 2.2.3 Configuração do Banco de Dados
- [ ] Criar `app/database.py` com:
  - SessionLocal
  - Base (declarative_base)
  - Função `get_db()` para dependency injection
  - Configuração de engine SQLAlchemy

### 2.3 Schemas Pydantic

#### 2.3.1 Schemas de Livro
- [ ] Criar `app/schemas/livro.py` com:
  - `LivroBase`: Campos base comuns
  - `LivroCreate`: Para criação (sem id, sem timestamps)
  - `LivroUpdate`: Para atualização (todos campos opcionais)
  - `LivroResponse`: Para resposta (com id, timestamps, relacionamentos)
  - `LivroListResponse`: Versão simplificada para listagem

#### 2.3.2 Schemas de Capitulo
- [ ] Criar `app/schemas/capitulo.py` com:
  - `CapituloBase`: Campos base comuns
  - `CapituloCreate`: Para criação
  - `CapituloUpdate`: Para atualização
  - `CapituloResponse`: Para resposta (com URL assinada quando necessário)
  - `CapituloListResponse`: Versão simplificada

### 2.4 Serviços de Negócio

#### 2.4.1 Serviço de Livro
- [ ] Criar `app/services/livro_service.py` com métodos:
  - `create_livro()`: Criar novo livro
  - `get_livro()`: Buscar livro por ID
  - `list_livros()`: Listar todos os livros (com paginação)
  - `update_livro()`: Atualizar livro
  - `delete_livro()`: Deletar livro (soft delete ou hard delete)
  - `update_status()`: Atualizar status do livro
  - `get_livro_com_capitulos()`: Buscar livro com todos os capítulos

#### 2.4.2 Serviço de Capítulo
- [ ] Criar `app/services/capitulo_service.py` com métodos:
  - `create_capitulo()`: Criar novo capítulo
  - `get_capitulo()`: Buscar capítulo por ID
  - `list_capitulos_by_livro()`: Listar capítulos de um livro
  - `update_capitulo()`: Atualizar capítulo
  - `update_status()`: Atualizar status de processamento
  - `update_audio_url()`: Atualizar URL do áudio
  - `get_signed_url()`: Gerar URL assinada para áudio

#### 2.4.3 Serviço de Armazenamento
- [ ] Criar `app/services/storage_service.py` com métodos:
  - `upload_pdf()`: Upload de PDF para MinIO
  - `upload_audio()`: Upload de áudio para MinIO
  - `delete_file()`: Deletar arquivo do storage
  - `generate_signed_url()`: Gerar URL assinada (expira em 1 hora)
  - `get_file_url()`: Obter URL pública ou assinada
  - Validação de tipo e tamanho de arquivo

#### 2.4.4 Serviço de PDF
- [ ] Criar `app/services/pdf_service.py` com métodos:
  - `extract_metadata(pdf_file) -> dict`: Extrair título, autor, número de páginas
  - `identify_chapters(pdf_file) -> list[dict]`: Identificar capítulos no PDF
    - Retorna: `[{"number": 1, "title": "...", "page_start": 1, "page_end": 20}, ...]`
  - `extract_chapter_pages(pdf_file, page_start, page_end) -> bytes`: Extrair páginas e gerar novo PDF
  - Usar biblioteca `pypdf` ou `PyPDF2` para manipulação

#### 2.4.5 Serviço de Processamento de Livro (Assíncrono)
- [ ] Criar `app/services/book_processing_service.py` com métodos:
  - `process_uploaded_book_async(book_id, pdf_path) -> None`: Corrotina assíncrona que:
    1. Faz download do PDF do storage
    2. Identifica capítulos usando PDFService
    3. Gera PDFs individuais por capítulo
    4. Faz upload dos PDFs de capítulos para storage
    5. Cria registros Chapter no banco
    6. Envia capítulos para processamento pelos agentes (em lotes de 5)
  - `send_chapters_to_agents(book_id) -> None`: Enviar capítulos PENDING para backend de agentes
  - Usar `asyncio` e `BackgroundTasks` do FastAPI para processamento assíncrono

### 2.5 Rotas da API

**Nota**: Para MVP, não haverá autenticação. Todas as rotas serão públicas.

#### 2.5.1 Rotas de Books
- [ ] Criar `app/api/routes/books.py` com:
  - `POST /api/books/upload`: Upload de PDF completo do livro
    - Recebe: `file` (PDF), `title` (opcional), `author` (opcional)
    - Processo síncrono: Upload PDF → Extrair metadados → Criar Book → Response imediato
    - Processo assíncrono: Dispara background task para chunking e processamento
    - Retorna: Book ID e status
  - `GET /api/books`: Listar todos os livros (com paginação)
  - `GET /api/books/{book_id}`: Obter detalhes de um livro (com capítulos)
  - `PUT /api/books/{book_id}`: Atualizar livro
  - `DELETE /api/books/{book_id}`: Deletar livro
  - `GET /api/books/{book_id}/status`: Obter status detalhado de processamento
  - `POST /api/books/{book_id}/process-chapters`: Enviar capítulos para processamento (opcional, se não automático)

#### 2.5.2 Rotas de Chapters
- [ ] Criar `app/api/routes/chapters.py` com:
  - `POST /api/chapters`: Criar novo capítulo (usado internamente)
  - `GET /api/chapters/book/{book_id}`: Listar capítulos de um livro
  - `GET /api/chapters/{chapter_id}`: Obter detalhes de um capítulo
  - `GET /api/chapters/{chapter_id}/audio-url`: Obter URL assinada do áudio
  - `PUT /api/chapters/{chapter_id}/status`: Atualizar status (usado pelo backend de agentes)

#### 2.5.3 Rotas de Webhooks
- [ ] Criar `app/api/routes/webhooks.py` com:
  - `POST /api/webhooks/agents/chapter-processed`: Receber atualizações dos agentes
    - Valida header `X-Webhook-Secret`
    - Atualiza Chapter com audio_url e duration_minutes
    - Atualiza status do Chapter para COMPLETED
    - Verifica se todos capítulos completos e atualiza Book.status

### 2.6 Dependências e Middleware

#### 2.6.1 Dependências
- [ ] Criar `app/api/deps.py` com:
  - `get_db()`: Dependency para sessão do banco (reutilizar de database.py)
  - **Nota**: Sem autenticação no MVP, então não há `get_current_user()` ou `verify_token()`

#### 2.6.2 Middleware
- [ ] Configurar middleware de logging de requisições
- [ ] Configurar middleware de tratamento de erros
- [ ] Configurar middleware de CORS

### 2.7 Integração com Backend de Agentes

#### 2.7.1 Webhook/Endpoint para Atualizações
- [ ] Criar endpoint `POST /webhooks/agentes/capitulo-processado`:
  - Receber atualizações do backend de agentes
  - Atualizar status do capítulo
  - Atualizar URL do áudio
  - Atualizar status do livro (se todos capítulos concluídos)
  - Validar autenticação do webhook (token secreto)

#### 2.7.2 Cliente HTTP para Backend de Agentes
- [ ] Criar `app/services/agents_client.py` com:
  - `send_chapter_for_processing(chapter_id, pdf_url) -> None`: Enviar capítulo para processamento
    - POST para `{AGENTS_API_URL}/api/process/chapter`
    - Body: `{"chapter_id": "...", "book_id": "...", "chapter_number": 1, "pdf_url": "...", "callback_url": "..."}`
  - `send_chapters_batch(chapters: list) -> None`: Enviar múltiplos capítulos (em lotes de 5)
  - Tratamento de erros e retry com exponential backoff
  - Usar `httpx` ou `aiohttp` para requisições assíncronas

### 2.8 Validações e Tratamento de Erros

#### 2.8.1 Validações
- [ ] Validar formato de PDF no upload
- [ ] Validar tamanho máximo de arquivo
- [ ] Validar campos obrigatórios
- [ ] Validar status transitions

#### 2.8.2 Tratamento de Erros
- [ ] Criar exceptions customizadas
- [ ] Configurar handlers de exceção global
- [ ] Retornar mensagens de erro apropriadas
- [ ] Logging de erros

### 2.9 Processamento Assíncrono

#### 2.9.1 Background Tasks
- [ ] Configurar `BackgroundTasks` no FastAPI para processamento assíncrono
- [ ] Criar `app/tasks/process_book.py` com corrotina assíncrona:
  ```python
  async def process_book_async(book_id: UUID, pdf_path: str):
      # 1. Download PDF do storage
      # 2. Identificar capítulos
      # 3. Gerar PDFs por capítulo
      # 4. Upload PDFs de capítulos
      # 5. Criar registros Chapter
      # 6. Enviar para agentes (em lotes de 5)
  ```
- [ ] Usar `asyncio` para operações I/O assíncronas
- [ ] Tratamento de erros com logging detalhado

#### 2.9.2 Gerenciamento de Lotes
- [ ] Processar capítulos em lotes de 5 por vez
- [ ] Aguardar conclusão antes de processar próximo lote
- [ ] Atualizar status do Book conforme progresso

### 2.10 Testes

#### 2.10.1 Testes Unitários
- [ ] Testes para serviços de livro
- [ ] Testes para serviços de capítulo
- [ ] Testes para serviços de armazenamento
- [ ] Testes para PDFService (extração de metadados e chunking)
- [ ] Testes para BookProcessingService

#### 2.10.2 Testes de Integração
- [ ] Testes para rotas de livros (incluindo upload)
- [ ] Testes para rotas de capítulos
- [ ] Testes para webhooks
- [ ] Testes de integração com banco de dados
- [ ] Testes end-to-end do fluxo completo de upload e processamento

### 2.11 Documentação da API

#### 2.11.1 Swagger/OpenAPI
- [ ] Configurar documentação automática do FastAPI
- [ ] Adicionar descrições e exemplos nas rotas
- [ ] Documentar schemas de request/response
- [ ] Documentar fluxo de upload e processamento

#### 2.11.2 Documentação Manual
- [ ] Criar `docs/api-crud.md` com:
  - Lista de endpoints
  - Exemplos de requisições/respostas
  - Códigos de erro
  - Fluxo completo de upload e processamento
  - Diagrama de sequência do processo assíncrono

## Critérios de Conclusão

- [ ] API REST completa com todas as rotas CRUD funcionando
- [ ] Integração com PostgreSQL funcionando
- [ ] Upload de PDF completo funcionando
- [ ] Extração de metadados do PDF funcionando
- [ ] Chunking assíncrono de PDFs por capítulo funcionando
- [ ] Geração de PDFs individuais por capítulo funcionando
- [ ] Upload e armazenamento de arquivos no MinIO funcionando
- [ ] Geração de URLs assinadas funcionando
- [ ] Processamento assíncrono com BackgroundTasks funcionando
- [ ] Envio automático de capítulos para backend de agentes funcionando
- [ ] Webhook para receber atualizações do backend de agentes funcionando
- [ ] Atualização automática de status do Book quando todos capítulos completos
- [ ] Testes básicos passando
- [ ] Documentação da API completa
- [ ] API pode ser testada via Swagger UI

## Próximos Passos

Após concluir esta etapa, seguir para:
- **Etapa 3**: Desenvolvimento do Backend de Agentes com Agno

## Notas Importantes

- **Processamento Assíncrono**: Usar `BackgroundTasks` do FastAPI e `asyncio` para operações I/O
- **Chunking de PDFs**: Implementar algoritmo robusto de identificação de capítulos (buscar índice, padrões de formatação, heurísticas)
- **Armazenamento**: 
  - PDF original: `books-pdfs/original/{book_id}.pdf`
  - PDFs de capítulos: `books-pdfs/chapters/{book_id}/{chapter_number}.pdf`
  - Áudios: `podcasts-audios/{book_id}/{chapter_id}.mp3`
- **Comunicação com Agents**: Usar signed URLs para acesso aos PDFs, enviar em lotes de 5 capítulos
- **Webhook Security**: Validar header `X-Webhook-Secret` em todas as requisições de webhook
- Manter separação clara entre lógica de negócio (services) e rotas (routes)
- Usar dependency injection do FastAPI para facilitar testes
- Implementar logging adequado para debug (incluir progresso do processamento assíncrono)
- Considerar paginação em listagens grandes
- URLs assinadas devem expirar em 1 hora
- Tratamento de erros robusto: se chunking falhar, marcar Book como FAILED

