# Guia de Setup - Studible

Este documento fornece instruções detalhadas para configurar o ambiente de desenvolvimento do Studible.

## Pré-requisitos

### Software Necessário

1. **Python 3.11+**
   ```bash
   python --version  # Deve ser 3.11 ou superior
   ```

2. **Node.js 18+**
   ```bash
   node --version  # Deve ser 18 ou superior
   ```

3. **Docker e Docker Compose**
   ```bash
   docker --version
   docker-compose --version
   ```

4. **uv** (gerenciador de pacotes Python)
   ```bash
   # Linux/Mac
   curl -LsSf https://astral.sh/uv/install.sh | sh
   
   # Windows (PowerShell)
   powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
   
   # Ou via pip
   pip install uv
   ```

## Instalação Passo a Passo

### 1. Clone o Repositório

```bash
git clone <repository-url>
cd studible
```

### 2. Inicie os Serviços Docker

O projeto usa Docker Compose para gerenciar PostgreSQL e MinIO:

```bash
make docker-up
```

Ou manualmente:

```bash
docker-compose up -d
```

Isso iniciará:
- **PostgreSQL** na porta 5432
- **MinIO** na porta 9000 (API) e 9001 (Console)

Os buckets do MinIO (`books-pdfs` e `podcasts-audios`) serão criados automaticamente pelo serviço `minio-init`.

**Verificar serviços:**
```bash
docker-compose ps
```

**Acessar MinIO Console:**
- URL: http://localhost:9001
- Usuário: `minioadmin`
- Senha: `minioadmin123`

### 3. Instale as Dependências

#### Backend Core

```bash
cd backend/core
make install
```

Ou manualmente:

```bash
cd backend/core
uv venv
uv sync
```

#### Backend Agents

```bash
cd backend/agents
make install
```

Ou manualmente:

```bash
cd backend/agents
uv venv
uv sync
```

#### Frontend

```bash
cd frontend
npm install
```

**Ou instalar tudo de uma vez (da raiz):**

```bash
make install
```

### 4. Configure as Variáveis de Ambiente

Copie os arquivos `.env.example` para `.env` em cada diretório:

```bash
# Backend Core
cp backend/core/.env.example backend/core/.env

# Backend Agents
cp backend/agents/.env.example backend/agents/.env

# Frontend
cp frontend/.env.example frontend/.env
```

**Importante:** Edite os arquivos `.env` e configure:
- Chaves de API (OpenAI, Google Cloud)
- Credenciais de banco de dados (se diferentes do padrão)
- URLs de APIs (se necessário)

### 5. Configure o Banco de Dados

#### Criar a Primeira Migration

```bash
cd backend/core
make migrate
```

Quando solicitado, digite a mensagem:
```
Initial schema: books and chapters
```

#### Aplicar Migrations

```bash
make upgrade
```

Isso criará as tabelas `books` e `chapters` no banco de dados.

**Verificar tabelas criadas:**

```bash
docker exec -it studible-postgres psql -U studible_user -d studible -c "\dt"
```

### 6. Inicie os Serviços de Desenvolvimento

Abra **3 terminais separados**:

#### Terminal 1 - Backend Core

```bash
make dev-core
```

Ou:

```bash
cd backend/core
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Servidor estará disponível em: http://localhost:8000

#### Terminal 2 - Backend Agents

```bash
make dev-agents
```

Ou:

```bash
cd backend/agents
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
```

Servidor estará disponível em: http://localhost:8001

#### Terminal 3 - Frontend

```bash
make dev-frontend
```

Ou:

```bash
cd frontend
npm run dev
```

Aplicação estará disponível em: http://localhost:3000

## Verificação

### Verificar Backend Core

```bash
curl http://localhost:8000/health
# Deve retornar: {"status":"healthy"}
```

### Verificar Backend Agents

```bash
curl http://localhost:8001/health
# Deve retornar: {"status":"healthy"}
```

### Verificar Frontend

Acesse http://localhost:3000 no navegador. Você deve ver a página inicial do Studible.

### Verificar Banco de Dados

```bash
docker exec -it studible-postgres psql -U studible_user -d studible -c "SELECT COUNT(*) FROM books;"
```

### Verificar MinIO

Acesse http://localhost:9001 e faça login. Você deve ver os buckets `books-pdfs` e `podcasts-audios`.

## Comandos Úteis

### Migrations

```bash
# Criar nova migration
cd backend/core
make migrate

# Aplicar migrations
make upgrade

# Reverter última migration
make downgrade
```

### Docker

```bash
# Iniciar serviços
make docker-up

# Parar serviços
make docker-down

# Ver logs
docker-compose logs -f postgres
docker-compose logs -f minio
```

### Limpeza

```bash
# Limpar cache e arquivos temporários
make clean

# Parar todos os serviços
make docker-down
```

## Troubleshooting

### Erro: Porta já em uso

Se as portas 5432, 8000, 8001 ou 3000 estiverem em uso:

1. **PostgreSQL (5432):** Pare outros serviços PostgreSQL ou altere a porta no `docker-compose.yml`
2. **Backend Core (8000):** Altere a porta no comando `make dev-core` ou no `Makefile`
3. **Backend Agents (8001):** Altere a porta no comando `make dev-agents` ou no `Makefile`
4. **Frontend (3000):** Altere a porta no `vite.config.ts`

### Erro: Banco de dados não conecta

1. Verifique se o PostgreSQL está rodando:
   ```bash
   docker-compose ps
   ```

2. Verifique as credenciais no arquivo `.env`:
   ```bash
   cat backend/core/.env | grep DATABASE_URL
   ```

3. Teste a conexão manualmente:
   ```bash
   docker exec -it studible-postgres psql -U studible_user -d studible
   ```

### Erro: MinIO buckets não criados

1. Verifique os logs do serviço `minio-init`:
   ```bash
   docker-compose logs minio-init
   ```

2. Crie os buckets manualmente:
   ```bash
   docker exec -it studible-minio-init mc mb myminio/books-pdfs
   docker exec -it studible-minio-init mc mb myminio/podcasts-audios
   ```

### Erro: Dependências não instalam

1. **Python (uv):** Certifique-se de ter Python 3.11+ instalado
2. **Node.js:** Certifique-se de ter Node.js 18+ instalado
3. Limpe cache e reinstale:
   ```bash
   make clean
   make install
   ```

## Próximos Passos

Após concluir o setup:

1. Verifique se todos os serviços estão rodando corretamente
2. Teste as APIs usando curl ou Postman
3. Siga para a **Etapa 2**: Desenvolvimento do Backend CRUD

## Recursos Adicionais

- [Documentação da Arquitetura](architecture.md)
- [README Principal](../README.md)

