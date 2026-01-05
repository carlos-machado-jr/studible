# Etapa 1: Setup e Infraestrutura Base

## Objetivo

Configurar o ambiente de desenvolvimento completo, incluindo infraestrutura local (Docker Compose), banco de dados PostgreSQL, serviços de armazenamento MinIO e configuração inicial dos projetos backend e frontend.

## Duração Estimada

3-5 dias

## Dependências

Nenhuma (etapa inicial)

## Tarefas Detalhadas

### 1.1 Configuração do Ambiente de Desenvolvimento

#### 1.1.1 Setup do Repositório
- [ ] Criar estrutura de diretórios do projeto
- [ ] Inicializar repositório Git
- [ ] Criar `.gitignore` apropriado para Python, Node.js e arquivos sensíveis
- [ ] Configurar README.md principal
- [ ] Criar Makefile na raiz com comandos principais

**Estrutura de Diretórios Proposta:**
```
studible/
├── backend/
│   ├── core/              # Backend FastAPI para CRUD
│   └── agents/            # Backend Agno para agentes
├── frontend/              # SPA React + Vite
├── docs/                  # Documentação
├── docker-compose.yml     # PostgreSQL + MinIO
├── Makefile               # Comandos principais
└── README.md
```

#### 1.1.2 Configuração de Ambiente Python
- [ ] Instalar `uv` (gerenciador de pacotes Python)
- [ ] Criar `pyproject.toml` para backend/core
- [ ] Criar `pyproject.toml` para backend/agents
- [ ] Configurar ambiente virtual com `uv`
- [ ] Documentar versão mínima do Python (3.11+)

**Instalação do uv:**
```bash
# Linux/Mac
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows (PowerShell)
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"

# Ou via pip
pip install uv
```

**Dependências Base Backend Core (pyproject.toml):**
```toml
[project]
name = "studible-core"
version = "0.1.0"
description = "Studible Core API - CRUD operations"
requires-python = ">=3.11"
dependencies = [
    "fastapi>=0.104.0",
    "uvicorn[standard]>=0.24.0",
    "sqlalchemy>=2.0.0",
    "psycopg2-binary>=2.9.9",
    "pydantic>=2.5.0",
    "pydantic-settings>=2.1.0",
    "python-multipart>=0.0.6",
    "python-jose[cryptography]>=3.3.0",
    "passlib[bcrypt]>=1.7.4",
    "python-dotenv>=1.0.0",
    "alembic>=1.13.0",
    "minio>=7.2.0",
]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
```

**Dependências Base Backend Agents (pyproject.toml):**
```toml
[project]
name = "studible-agents"
version = "0.1.0"
description = "Studible Agents API - AI processing"
requires-python = ">=3.11"
dependencies = [
    "agno>=0.1.0",
    "openai>=1.0.0",
    "google-cloud-texttospeech>=2.14.0",
    "pypdf>=3.17.0",
    "pillow>=10.1.0",
    "python-dotenv>=1.0.0",
    "fastapi>=0.104.0",
    "uvicorn[standard]>=0.24.0",
    "sqlalchemy>=2.0.0",
    "psycopg2-binary>=2.9.9",
    "pydantic>=2.5.0",
    "pydantic-settings>=2.1.0",
    "minio>=7.2.0",
]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
```

#### 1.1.3 Configuração de Ambiente Node.js
- [ ] Criar projeto React com Vite + TypeScript
- [ ] Configurar `package.json` com dependências base
- [ ] Configurar ESLint e Prettier
- [ ] Documentar versão mínima do Node.js (18+)

**Dependências Base Frontend:**
```json
{
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-router-dom": "^6.20.0",
    "axios": "^1.6.0",
    "@tanstack/react-query": "^5.0.0"
  },
  "devDependencies": {
    "@types/react": "^18.2.0",
    "@types/react-dom": "^18.2.0",
    "typescript": "^5.3.0",
    "vite": "^5.0.0",
    "@vitejs/plugin-react": "^4.2.0"
  }
}
```

### 1.2 Configuração do Banco de Dados PostgreSQL

#### 1.2.1 Setup do Banco de Dados com Docker Compose
- [ ] Criar `docker-compose.yml` na raiz do projeto
- [ ] Configurar serviço PostgreSQL
- [ ] Criar banco de dados `studible`
- [ ] Configurar usuário e senha
- [ ] Documentar string de conexão

**docker-compose.yml:**
```yaml
version: '3.8'

services:
  postgres:
    image: postgres:16-alpine
    container_name: studible-postgres
    environment:
      POSTGRES_USER: studible_user
      POSTGRES_PASSWORD: studible_password
      POSTGRES_DB: studible
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U studible_user"]
      interval: 10s
      timeout: 5s
      retries: 5
    networks:
      - studible-network

volumes:
  postgres_data:

networks:
  studible-network:
    driver: bridge
```

**Comandos:**
```bash
# Iniciar PostgreSQL
make docker-up
# ou
docker-compose up -d

# Verificar logs
docker-compose logs postgres
```

#### 1.2.2 Criação do Schema Inicial
- [ ] Configurar Alembic no backend/core
- [ ] Criar arquivo de migração inicial
- [ ] Definir tabela `books`:
  - `id` (UUID PRIMARY KEY)
  - `title` (VARCHAR)
  - `author` (VARCHAR)
  - `cover_path` (VARCHAR/TEXT)
  - `status` (ENUM: 'Processing', 'Completed', 'Failed')
  - `user_id` (UUID) - para multi-tenancy futuro
  - `created_at` (TIMESTAMP)
  - `updated_at` (TIMESTAMP)

- [ ] Definir tabela `chapters`:
  - `id` (UUID PRIMARY KEY)
  - `book_id` (UUID FOREIGN KEY -> books.id)
  - `chapter_number` (INTEGER)
  - `title` (VARCHAR)
  - `status` (ENUM: 'Pending', 'In Progress', 'Completed', 'Failed')
  - `extracted_text` (TEXT)
  - `audio_url` (VARCHAR/TEXT)
  - `duration_minutes` (DECIMAL)
  - `created_at` (TIMESTAMP)
  - `updated_at` (TIMESTAMP)

- [ ] Criar índices apropriados
- [ ] Definir constraints e foreign keys
- [ ] Configurar relacionamentos (Book -> Chapters)

#### 1.2.3 Configuração de Migrações com Alembic
- [ ] Configurar Alembic no backend/core
- [ ] Criar `alembic.ini` e `alembic/env.py`
- [ ] Criar primeira migração com schema inicial
- [ ] Aplicar migrations
- [ ] Documentar processo de migração

**Comandos Alembic:**
```bash
# Criar nova migration
make migrate
# ou
cd backend/core && uv run alembic revision --autogenerate -m "message"

# Aplicar migrations
make upgrade
# ou
cd backend/core && uv run alembic upgrade head

# Reverter migration
make downgrade
# ou
cd backend/core && uv run alembic downgrade -1
```

### 1.3 Configuração de Armazenamento de Arquivos (MinIO Local)

#### 1.3.1 Setup do MinIO com Docker Compose
- [ ] Adicionar serviço MinIO ao `docker-compose.yml`
- [ ] Configurar serviço de inicialização para criar buckets automaticamente
- [ ] Criar buckets: `books-pdfs` e `podcasts-audios`
- [ ] Configurar políticas de acesso (download público)
- [ ] Configurar CORS para permitir uploads do frontend

**docker-compose.yml (com MinIO):**
```yaml
version: '3.8'

services:
  postgres:
    image: postgres:16-alpine
    container_name: studible-postgres
    environment:
      POSTGRES_USER: studible_user
      POSTGRES_PASSWORD: studible_password
      POSTGRES_DB: studible
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U studible_user"]
      interval: 10s
      timeout: 5s
      retries: 5
    networks:
      - studible-network

  minio:
    image: minio/minio:latest
    container_name: studible-minio
    command: server /data --console-address ":9001"
    environment:
      MINIO_ROOT_USER: minioadmin
      MINIO_ROOT_PASSWORD: minioadmin123
    ports:
      - "9000:9000"  # API
      - "9001:9001"  # Console
    volumes:
      - minio_data:/data
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:9000/minio/health/live"]
      interval: 30s
      timeout: 20s
      retries: 3
    networks:
      - studible-network

  minio-init:
    image: minio/mc:latest
    container_name: studible-minio-init
    depends_on:
      minio:
        condition: service_healthy
    entrypoint: /bin/sh
    command: -c "
      sleep 5 &&
      mc alias set myminio http://minio:9000 minioadmin minioadmin123 &&
      mc mb myminio/books-pdfs --ignore-existing &&
      mc mb myminio/podcasts-audios --ignore-existing &&
      mc anonymous set download myminio/books-pdfs &&
      mc anonymous set download myminio/podcasts-audios &&
      echo 'Buckets created successfully'
    "
    networks:
      - studible-network

volumes:
  postgres_data:
  minio_data:

networks:
  studible-network:
    driver: bridge
```

**Acesso ao MinIO:**
- Console: http://localhost:9001
- Credenciais: `minioadmin` / `minioadmin123`
- API: http://localhost:9000

#### 1.3.2 Configuração de URLs Assinadas
- [ ] Implementar função para gerar signed URLs (1 hora de expiração)
- [ ] Testar geração e acesso de URLs assinadas
- [ ] Documentar processo

### 1.4 Configuração de Variáveis de Ambiente

#### 1.4.1 Arquivos .env
- [ ] Criar `.env.example` para backend/core
- [ ] Criar `.env.example` para backend/agents
- [ ] Criar `.env.example` para frontend
- [ ] Documentar todas as variáveis necessárias

**Variáveis Backend Core (.env.example):**
```env
# Database
DATABASE_URL=postgresql://studible_user:studible_password@localhost:5432/studible

# Security
SECRET_KEY=your-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Storage (MinIO for POC)
STORAGE_TYPE=minio
MINIO_ENDPOINT=localhost:9000
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin123
MINIO_USE_SSL=false
MINIO_BUCKET_PDFS=books-pdfs
MINIO_BUCKET_AUDIOS=podcasts-audios

# API URLs
AGENTS_API_URL=http://localhost:8001
```

**Variáveis Backend Agents (.env.example):**
```env
# OpenAI (ChatGPT 5 nano)
OPENAI_API_KEY=your-openai-api-key
OPENAI_MODEL=gpt-5-nano

# Google Cloud (Gemini TTS)
GOOGLE_APPLICATION_CREDENTIALS=path-to-service-account.json
GCS_BUCKET_NAME=your-bucket-name

# Database (read-only for queries)
DATABASE_URL=postgresql://studible_user:studible_password@localhost:5432/studible

# Storage (MinIO for POC)
MINIO_ENDPOINT=localhost:9000
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin123
MINIO_USE_SSL=false
MINIO_BUCKET_PDFS=books-pdfs
MINIO_BUCKET_AUDIOS=podcasts-audios

# Agno Configuration
AGNO_CONFIG_PATH=./agno_config.yaml
```

**Variáveis Frontend (.env.example):**
```env
VITE_API_CRUD_URL=http://localhost:8000
VITE_API_AGENTS_URL=http://localhost:8001
```

### 1.5 Configuração de Makefile

#### 1.5.1 Criar Makefile na Raiz
- [ ] Criar Makefile com comandos principais
- [ ] Comandos para instalação (install, install-core, install-agents, install-frontend)
- [ ] Comandos para desenvolvimento (dev, dev-core, dev-agents, dev-frontend)
- [ ] Comandos para migrations (migrate, upgrade, downgrade)
- [ ] Comandos para Docker (docker-up, docker-down)
- [ ] Comandos para qualidade de código (test, lint, format, clean)

**Makefile (exemplo):**
```makefile
.PHONY: help install install-core install-agents install-frontend dev dev-core dev-agents dev-frontend migrate upgrade downgrade test lint format clean docker-up docker-down

help:
	@echo "Studible - Available commands:"
	@echo ""
	@echo "Installation:"
	@echo "  make install           - Install all dependencies"
	@echo "  make install-core      - Install backend core dependencies"
	@echo "  make install-agents    - Install backend agents dependencies"
	@echo "  make install-frontend  - Install frontend dependencies"
	@echo ""
	@echo "Development:"
	@echo "  make dev               - Start all services"
	@echo "  make dev-core          - Start backend core (port 8000)"
	@echo "  make dev-agents        - Start backend agents (port 8001)"
	@echo "  make dev-frontend      - Start frontend (port 3000)"
	@echo ""
	@echo "Database:"
	@echo "  make migrate           - Create new migration"
	@echo "  make upgrade           - Apply all migrations"
	@echo "  make downgrade         - Rollback last migration"
	@echo ""
	@echo "Docker:"
	@echo "  make docker-up         - Start PostgreSQL and MinIO"
	@echo "  make docker-down       - Stop PostgreSQL and MinIO"

install: install-core install-agents install-frontend

install-core:
	cd backend/core && uv venv && uv sync

install-agents:
	cd backend/agents && uv venv && uv sync

install-frontend:
	cd frontend && npm install

dev-core:
	cd backend/core && uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

dev-agents:
	cd backend/agents && uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8001

dev-frontend:
	cd frontend && npm run dev

migrate:
	@read -p "Migration message: " msg; \
	cd backend/core && uv run alembic revision --autogenerate -m "$$msg"

upgrade:
	cd backend/core && uv run alembic upgrade head

downgrade:
	cd backend/core && uv run alembic downgrade -1

docker-up:
	docker-compose up -d

docker-down:
	docker-compose down

test:
	cd backend/core && uv run pytest || true
	cd backend/agents && uv run pytest || true

lint:
	cd backend/core && uv run ruff check . || true
	cd backend/agents && uv run ruff check . || true

format:
	cd backend/core && uv run ruff format . || true
	cd backend/agents && uv run ruff format . || true

clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -type d -name ".venv" -prune -o -type d -name "node_modules" -prune -o -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
```

### 1.6 Configuração de APIs Externas

#### 1.6.1 Google Cloud Platform
- [ ] Criar projeto no GCP (se necessário)
- [ ] Habilitar API Text-to-Speech
- [ ] Criar service account
- [ ] Baixar credenciais JSON
- [ ] Configurar billing e limites

#### 1.6.2 OpenAI
- [ ] Criar conta OpenAI (se necessário)
- [ ] Obter API key
- [ ] Verificar acesso ao modelo ChatGPT 5 nano
- [ ] Configurar limites de rate e billing

#### 1.6.3 Agno
- [ ] Instalar Agno via uv (incluído no pyproject.toml)
- [ ] Configurar arquivo de configuração inicial
- [ ] Testar conexão e funcionamento básico
- [ ] Documentar uso

### 1.7 Documentação Inicial

#### 1.7.1 Documentação Técnica
- [ ] Criar `docs/architecture.md` com diagrama de arquitetura
- [ ] Criar `docs/setup.md` com instruções de setup detalhadas
- [ ] Criar `docs/api.md` (estrutura inicial)
- [ ] Documentar decisões de arquitetura

#### 1.7.2 README Principal
- [ ] Atualizar README.md com:
  - Visão geral do projeto
  - Pré-requisitos (uv, Node.js, Docker)
  - Instruções de instalação usando Makefile
  - Estrutura do projeto
  - Links para documentação
  - Comandos principais

## Comandos Rápidos de Setup

```bash
# 1. Instalar uv (se não tiver)
curl -LsSf https://astral.sh/uv/install.sh | sh

# 2. Iniciar serviços Docker (PostgreSQL + MinIO)
make docker-up

# 3. Instalar todas as dependências
make install

# 4. Configurar banco de dados (primeira vez)
cd backend/core
make migrate  # Digite: "Initial schema: books and chapters"
make upgrade

# 5. Iniciar serviços de desenvolvimento
# Terminal 1:
make dev-core

# Terminal 2:
make dev-agents

# Terminal 3:
make dev-frontend
```

## Critérios de Conclusão

- [ ] Ambiente de desenvolvimento configurado e funcionando
- [ ] `uv` instalado e funcionando
- [ ] Docker Compose configurado com PostgreSQL e MinIO
- [ ] Banco de dados PostgreSQL criado com schema inicial (tabelas `books` e `chapters`)
- [ ] MinIO configurado com buckets criados automaticamente
- [ ] Variáveis de ambiente documentadas e configuradas
- [ ] Makefile criado com comandos principais
- [ ] Backend Core inicia sem erros (porta 8000)
- [ ] Backend Agents inicia sem erros (porta 8001)
- [ ] Frontend inicia e conecta ao backend
- [ ] APIs externas (OpenAI, Google Cloud) configuradas (credenciais)
- [ ] Agno instalado e configurado
- [ ] Documentação inicial criada
- [ ] Todos os serviços podem ser iniciados localmente

## Próximos Passos

Após concluir esta etapa, seguir para:
- **Etapa 2**: Desenvolvimento do Backend CRUD com FastAPI

## Notas Importantes

- Manter todas as credenciais em variáveis de ambiente, nunca commitar no Git
- Usar `.env.example` como template para outros desenvolvedores
- Documentar todas as decisões de arquitetura
- Testar cada serviço isoladamente antes de integrar
- Usar `uv` para gerenciamento de dependências Python (mais rápido que pip)
- MinIO é usado apenas para POC - planejar migração para cloud storage em produção
- Todos os nomes de tabelas, campos e variáveis estão em inglês
