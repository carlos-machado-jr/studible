# Arquitetura do Studible

Este documento descreve a arquitetura geral do sistema Studible.

## Visão Geral

O Studible é uma plataforma que transforma livros em podcasts usando inteligência artificial. O sistema processa PDFs de livros, extrai conteúdo por capítulos, gera resumos e narrações usando modelos de IA, e disponibiliza os podcasts para os usuários.

## Arquitetura de Alto Nível

```
┌─────────────┐
│   Frontend  │  React + Vite + TypeScript
│  (Port 3000)│
└──────┬──────┘
       │
       ├─────────────────┬─────────────────┐
       │                 │                 │
┌──────▼──────┐  ┌────────▼────────┐  ┌─────▼──────┐
│ Backend Core│  │ Backend Agents  │  │ PostgreSQL │
│  (Port 8000)│  │  (Port 8001)    │  │  (Port 5432)│
│   FastAPI   │  │  FastAPI + Agno │  │            │
└──────┬──────┘  └────────┬────────┘  └─────────────┘
       │                  │
       │                  │
       └──────────┬───────┘
                  │
           ┌──────▼──────┐
           │    MinIO    │
           │  (Port 9000)│
           │   Storage   │
           └─────────────┘
```

## Componentes Principais

### 1. Frontend (React + Vite + TypeScript)

**Tecnologias:**
- React 18.2+
- Vite 5.0+
- TypeScript 5.3+
- React Router DOM 6.20+
- TanStack Query 5.0+
- Axios 1.6+

**Responsabilidades:**
- Interface do usuário
- Upload de PDFs
- Visualização de livros e capítulos
- Reprodução de podcasts
- Gerenciamento de estado

**Estrutura:**
```
frontend/
├── src/
│   ├── components/    # Componentes reutilizáveis
│   ├── pages/        # Páginas da aplicação
│   ├── hooks/        # Custom hooks
│   ├── services/     # Serviços de API
│   ├── types/        # Definições TypeScript
│   ├── App.tsx       # Componente principal
│   └── main.tsx      # Entry point
```

### 2. Backend Core (FastAPI)

**Tecnologias:**
- FastAPI 0.104+
- SQLAlchemy 2.0+
- Alembic 1.13+
- Pydantic 2.5+
- MinIO 7.2+

**Responsabilidades:**
- Operações CRUD (Create, Read, Update, Delete)
- Gerenciamento de livros e capítulos
- Upload e download de arquivos (MinIO)
- Autenticação e autorização (futuro)
- Gerenciamento de migrations

**Estrutura:**
```
backend/core/
├── app/
│   ├── core/         # Configurações e database
│   ├── models/       # Modelos SQLAlchemy
│   ├── schemas/      # Schemas Pydantic
│   └── main.py       # FastAPI app
├── alembic/          # Migrations
└── pyproject.toml    # Dependências
```

**Modelos de Dados:**

- **Book:**
  - id (UUID)
  - title (String)
  - author (String)
  - cover_path (String)
  - status (Enum: Processing, Completed, Failed)
  - user_id (UUID, nullable)
  - created_at, updated_at

- **Chapter:**
  - id (UUID)
  - book_id (UUID, FK)
  - chapter_number (Integer)
  - title (String)
  - status (Enum: Pending, In Progress, Completed, Failed)
  - extracted_text (Text)
  - audio_url (String)
  - duration_minutes (Decimal)
  - created_at, updated_at

### 3. Backend Agents (FastAPI + Agno)

**Tecnologias:**
- FastAPI 0.104+
- Agno 0.1+
- OpenAI API
- Google Cloud Text-to-Speech
- PyPDF 3.17+
- SQLAlchemy 2.0+ (read-only)

**Responsabilidades:**
- Processamento de PDFs
- Extração de texto por capítulos
- Geração de resumos usando IA (OpenAI)
- Geração de áudio usando TTS (Google Cloud)
- Upload de áudios para MinIO
- Atualização de status no banco de dados

**Estrutura:**
```
backend/agents/
├── app/
│   ├── core/         # Configurações
│   ├── agents/       # Agentes Agno
│   └── main.py       # FastAPI app
└── pyproject.toml    # Dependências
```

### 4. Banco de Dados (PostgreSQL)

**Versão:** PostgreSQL 16

**Configuração:**
- Usuário: `studible_user`
- Senha: `studible_password`
- Database: `studible`
- Porta: 5432

**Migrations:**
- Gerenciadas pelo Alembic
- Localizadas em `backend/core/alembic/versions/`

### 5. Armazenamento (MinIO)

**Versão:** MinIO Latest

**Configuração:**
- Endpoint: `localhost:9000`
- Console: `localhost:9001`
- Root User: `minioadmin`
- Root Password: `minioadmin123`

**Buckets:**
- `books-pdfs`: Armazena PDFs dos livros
- `podcasts-audios`: Armazena áudios dos podcasts

**Nota:** MinIO é usado apenas para POC. Em produção, planeja-se migração para cloud storage (Supabase Storage ou Google Cloud Storage).

## Fluxo de Dados

### 1. Upload de Livro

```
Frontend → Backend Core → MinIO (books-pdfs)
                        ↓
                   PostgreSQL (cria registro Book)
```

### 2. Processamento de Capítulo

```
Backend Agents → Lê PDF do MinIO
              → Extrai texto do capítulo
              → Gera resumo (OpenAI)
              → Gera áudio (Google Cloud TTS)
              → Upload áudio para MinIO (podcasts-audios)
              → Atualiza PostgreSQL (Chapter)
```

### 3. Reprodução de Podcast

```
Frontend → Backend Core → Gera signed URL do MinIO
                        → Retorna URL para Frontend
                        ↓
                   Frontend reproduz áudio
```

## APIs Externas

### OpenAI

- **Modelo:** ChatGPT 5 nano (futuro)
- **Uso:** Geração de resumos de capítulos
- **Configuração:** Via variável `OPENAI_API_KEY`

### Google Cloud Text-to-Speech

- **Serviço:** Text-to-Speech API
- **Uso:** Geração de áudio dos podcasts
- **Configuração:** Via `GOOGLE_APPLICATION_CREDENTIALS`

## Segurança

### Autenticação (Futuro)

- JWT tokens usando `python-jose`
- Hash de senhas usando `passlib[bcrypt]`
- Tokens expiram em 30 minutos (configurável)

### Variáveis de Ambiente

- Todas as credenciais são armazenadas em `.env`
- Arquivos `.env` não são commitados no Git
- Use `.env.example` como template

## Escalabilidade

### Backend

- FastAPI suporta async/await nativamente
- SQLAlchemy com connection pooling
- Possibilidade de adicionar Redis para cache (futuro)

### Frontend

- Code splitting com Vite
- Lazy loading de rotas
- React Query para cache de dados

### Armazenamento

- MinIO suporta distribuição (futuro)
- Migração para cloud storage em produção

## Monitoramento (Futuro)

- Logging estruturado
- Métricas de performance
- Health checks para todos os serviços
- Alertas para erros críticos

## Deploy (Futuro)

### Opções Consideradas

- **Backend:** Railway, Render, ou AWS ECS
- **Frontend:** Vercel, Netlify, ou Cloudflare Pages
- **Banco de Dados:** Supabase, AWS RDS, ou Railway PostgreSQL
- **Armazenamento:** Supabase Storage ou Google Cloud Storage

## Decisões de Arquitetura

1. **Separação Backend Core e Agents:**
   - Permite escalar processamento de IA independentemente
   - Isola recursos intensivos de computação

2. **MinIO para POC:**
   - Facilita desenvolvimento local
   - Migração simples para cloud storage depois

3. **PostgreSQL:**
   - Suporte robusto para relacionamentos
   - UUIDs para IDs distribuídos
   - Enums para status

4. **FastAPI:**
   - Performance alta
   - Documentação automática (Swagger)
   - Validação com Pydantic

5. **React + Vite:**
   - Desenvolvimento rápido
   - Hot Module Replacement
   - Build otimizado

## Próximos Passos

1. Implementar autenticação e autorização
2. Adicionar testes automatizados
3. Configurar CI/CD
4. Implementar monitoramento e logging
5. Planejar migração para produção

