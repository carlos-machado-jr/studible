# 🎧 Studible

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Node.js 18+](https://img.shields.io/badge/node-18+-green.svg)](https://nodejs.org/)
[![Docker](https://img.shields.io/badge/docker-ready-blue.svg)](https://www.docker.com/)

Plataforma de Podcast de Livros com IA - Transforme livros em podcasts usando inteligência artificial.

## 📋 Visão Geral

O **Studible** é uma plataforma inovadora que permite transformar livros em podcasts usando IA. O sistema processa PDFs de livros, extrai o conteúdo por capítulos, gera resumos e narrações usando modelos de IA, e disponibiliza os podcasts para os usuários.

### ✨ Funcionalidades

- 📚 **Upload de PDFs**: Envie livros em formato PDF
- 🤖 **Processamento com IA**: Extração inteligente de capítulos e conteúdo
- 🎙️ **Geração de Podcasts**: Conversão automática de texto para áudio
- 📊 **Gerenciamento**: Interface completa para gerenciar livros e podcasts
- 🔄 **Sistema de Agentes**: Processamento assíncrono e inteligente

## 🏗️ Arquitetura

```
┌─────────────┐      ┌──────────────┐      ┌─────────────┐
│   Frontend  │◄────►│ Backend Core │◄────►│  PostgreSQL │
│  React+Vite │      │   FastAPI    │      │   Database  │
└─────────────┘      └──────────────┘      └─────────────┘
                            │
                            ▼
                     ┌──────────────┐      ┌─────────────┐
                     │Backend Agents│◄────►│    MinIO    │
                     │  FastAPI+AI  │      │   Storage   │
                     └──────────────┘      └─────────────┘
```

### Componentes

- **Backend Core**: API FastAPI para operações CRUD (porta 8000)
- **Backend Agents**: API FastAPI com Agno para processamento de IA (porta 8001)
- **Frontend**: Aplicação React + Vite + TypeScript (porta 3000)
- **Banco de Dados**: PostgreSQL 16
- **Armazenamento**: MinIO (local para POC)

### Tecnologias

- **Backend**: Python 3.11+, FastAPI, SQLAlchemy, Alembic, Agno
- **Frontend**: React 18, TypeScript, Vite, Zustand, TailwindCSS
- **IA**: OpenAI GPT-4, ElevenLabs TTS
- **Infraestrutura**: Docker, PostgreSQL, MinIO

## 📦 Pré-requisitos

- **Python 3.11+**
- **Node.js 18+**
- **Docker e Docker Compose**
- **`uv`** (gerenciador de pacotes Python)
- **Chaves de API**:
  - OpenAI API Key (para processamento de texto)
  - ElevenLabs API Key (para geração de áudio)

### Instalação do uv

```bash
# Linux/Mac
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows (PowerShell)
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"

# Ou via pip
pip install uv
```

## 🚀 Instalação

### 1. Clone o repositório

```bash
git clone https://github.com/seu-usuario/studible.git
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

## 🛠️ Comandos Principais

### Instalação
| Comando | Descrição |
|---------|-----------|
| `make install` | Instalar todas as dependências |
| `make install-core` | Instalar dependências do backend core |
| `make install-agents` | Instalar dependências do backend agents |
| `make install-frontend` | Instalar dependências do frontend |

### Desenvolvimento
| Comando | Descrição |
|---------|-----------|
| `make dev-core` | Iniciar backend core (porta 8000) |
| `make dev-agents` | Iniciar backend agents (porta 8001) |
| `make dev-frontend` | Iniciar frontend (porta 3000) |

### Banco de Dados
| Comando | Descrição |
|---------|-----------|
| `make migrate` | Criar nova migration |
| `make upgrade` | Aplicar migrations |
| `make downgrade` | Reverter última migration |

### Docker
| Comando | Descrição |
|---------|-----------|
| `make docker-up` | Iniciar PostgreSQL e MinIO |
| `make docker-down` | Parar serviços Docker |

### Qualidade de Código
| Comando | Descrição |
|---------|-----------|
| `make test` | Executar testes |
| `make lint` | Verificar código |
| `make format` | Formatar código |
| `make clean` | Limpar cache e arquivos temporários |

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

## 🌐 Acessos Locais

| Serviço | URL | Credenciais |
|---------|-----|-------------|
| **Backend Core API** | http://localhost:8000 | - |
| **Backend Core Docs** | http://localhost:8000/docs | - |
| **Backend Agents API** | http://localhost:8001 | - |
| **Backend Agents Docs** | http://localhost:8001/docs | - |
| **Frontend** | http://localhost:3000 | - |
| **MinIO Console** | http://localhost:9001 | minioadmin / minioadmin123 |
| **MinIO API** | http://localhost:9000 | - |

## Documentação

- [Setup Detalhado](docs/setup.md)
- [Arquitetura](docs/architecture.md)

## Desenvolvimento

### Variáveis de Ambiente

Cada serviço possui seu próprio arquivo `.env.example`. Certifique-se de copiar e configurar os arquivos `.env` antes de iniciar os serviços.

### Migrações

As migrações do banco de dados são gerenciadas pelo Alembic. Use `make migrate` para criar novas migrações e `make upgrade` para aplicá-las.

## ⚠️ Notas Importantes

- ⚠️ **Segurança**: Mantenha todas as credenciais em variáveis de ambiente, nunca commite no Git
- 📝 **Template**: Use `.env.example` como template para outros desenvolvedores
- ☁️ **Produção**: MinIO é usado apenas para POC - planeje migração para cloud storage em produção
- 🌍 **Internacionalização**: Todos os nomes de tabelas, campos e variáveis estão em inglês
- 🔑 **APIs**: Você precisará de chaves de API válidas da OpenAI e ElevenLabs para usar as funcionalidades de IA

## 🤝 Contribuindo

Contribuições são bem-vindas! Por favor:

1. Faça um fork do projeto
2. Crie uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

## 📄 Licença

Este projeto está licenciado sob a Licença MIT - veja o arquivo [LICENSE](LICENSE) para detalhes.

## 📧 Contato

Para dúvidas ou sugestões, abra uma issue no GitHub.

## 🙏 Agradecimentos

- OpenAI pela API GPT
- ElevenLabs pela API de Text-to-Speech
- Comunidade open source

---

**Desenvolvido com ❤️ usando FastAPI, React e IA**

