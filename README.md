# Studible

Plataforma de Podcast de Livros com IA - Transforme livros em podcasts usando inteligência artificial.

## Visão Geral

O Studible é uma plataforma que permite transformar livros em podcasts usando IA. O sistema processa PDFs de livros, extrai o conteúdo por capítulos, gera resumos e narrações usando modelos de IA, e disponibiliza os podcasts para os usuários.

## Arquitetura

- **Backend Core**: API FastAPI para operações CRUD (porta 8000)
- **Backend Agents**: API FastAPI com Agno para processamento de IA (porta 8001)
- **Frontend**: Aplicação React + Vite + TypeScript (porta 3000)
- **Banco de Dados**: PostgreSQL 16
- **Armazenamento**: MinIO (local para POC)

## Pré-requisitos

- Python 3.11+
- Node.js 18+
- Docker e Docker Compose
- `uv` (gerenciador de pacotes Python)

### Instalação do uv

```bash
# Linux/Mac
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows (PowerShell)
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"

# Ou via pip
pip install uv
```

## Instalação

### 1. Clone o repositório

```bash
git clone <repository-url>
cd studible
```

### 2. Inicie os serviços Docker

```bash
make docker-up
```

Isso iniciará PostgreSQL e MinIO. Os buckets do MinIO serão criados automaticamente.

### 3. Instale as dependências

```bash
make install
```

Isso instalará dependências para:
- Backend Core
- Backend Agents
- Frontend

### 4. Configure as variáveis de ambiente

Copie os arquivos `.env.example` para `.env` em cada diretório:

```bash
cp backend/core/.env.example backend/core/.env
cp backend/agents/.env.example backend/agents/.env
cp frontend/.env.example frontend/.env
```

Edite os arquivos `.env` conforme necessário.

### 5. Configure o banco de dados

```bash
cd backend/core
make migrate  # Quando solicitado, digite: "Initial schema: books and chapters"
make upgrade
```

### 6. Inicie os serviços de desenvolvimento

Em terminais separados:

```bash
# Terminal 1 - Backend Core
make dev-core

# Terminal 2 - Backend Agents
make dev-agents

# Terminal 3 - Frontend
make dev-frontend
```

## Comandos Principais

### Instalação
- `make install` - Instalar todas as dependências
- `make install-core` - Instalar dependências do backend core
- `make install-agents` - Instalar dependências do backend agents
- `make install-frontend` - Instalar dependências do frontend

### Desenvolvimento
- `make dev-core` - Iniciar backend core (porta 8000)
- `make dev-agents` - Iniciar backend agents (porta 8001)
- `make dev-frontend` - Iniciar frontend (porta 3000)

### Banco de Dados
- `make migrate` - Criar nova migration
- `make upgrade` - Aplicar migrations
- `make downgrade` - Reverter última migration

### Docker
- `make docker-up` - Iniciar PostgreSQL e MinIO
- `make docker-down` - Parar serviços Docker

### Qualidade de Código
- `make test` - Executar testes
- `make lint` - Verificar código
- `make format` - Formatar código
- `make clean` - Limpar cache e arquivos temporários

## Estrutura do Projeto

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

## Acessos Locais

- **Backend Core API**: http://localhost:8000
- **Backend Agents API**: http://localhost:8001
- **Frontend**: http://localhost:3000
- **MinIO Console**: http://localhost:9001 (minioadmin / minioadmin123)
- **MinIO API**: http://localhost:9000

## Documentação

- [Setup Detalhado](docs/setup.md)
- [Arquitetura](docs/architecture.md)

## Desenvolvimento

### Variáveis de Ambiente

Cada serviço possui seu próprio arquivo `.env.example`. Certifique-se de copiar e configurar os arquivos `.env` antes de iniciar os serviços.

### Migrações

As migrações do banco de dados são gerenciadas pelo Alembic. Use `make migrate` para criar novas migrações e `make upgrade` para aplicá-las.

## Notas Importantes

- Mantenha todas as credenciais em variáveis de ambiente, nunca commite no Git
- Use `.env.example` como template para outros desenvolvedores
- MinIO é usado apenas para POC - planeje migração para cloud storage em produção
- Todos os nomes de tabelas, campos e variáveis estão em inglês

## Próximos Passos

Após concluir o setup, siga para:
- **Etapa 2**: Desenvolvimento do Backend CRUD com FastAPI

