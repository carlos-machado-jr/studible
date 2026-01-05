# Etapa 3: Backend de Agentes - Processamento com Agno

## Objetivo

Desenvolver o backend especializado em processamento de IA usando Agno. Este backend recebe requisições do Backend Core para processar capítulos individuais: extrair texto do PDF, estruturar conteúdo, gerar roteiro de podcast e converter em áudio usando TTS. O processamento é totalmente assíncrono usando corrotinas.

## Duração Estimada

7-10 dias

## Dependências

- Etapa 1 concluída (Setup e Infraestrutura Base)
- Etapa 2 concluída (Backend CRUD)

## Visão Geral do Fluxo

O Backend de Agentes recebe requisições do Backend Core para processar capítulos:
1. Recebe requisição com `chapter_id` e `pdf_url` (signed URL)
2. Download do PDF do capítulo
3. Extração de texto do PDF
4. Agente Estruturador: limpa e estrutura o texto
5. Agente Roteirista: gera roteiro de podcast
6. Gemini TTS: converte roteiro em áudio
7. Upload do áudio para MinIO
8. Webhook para Backend Core: notifica conclusão com `audio_url` e `duration_minutes`

## Tarefas Detalhadas

### 3.1 Estrutura do Projeto Backend de Agentes

#### 3.1.1 Criação da Estrutura Base
- [ ] Criar estrutura de diretórios:
```
backend/agents/
├── app/
│   ├── __init__.py
│   ├── main.py              # Entry point FastAPI
│   ├── core/
│   │   ├── __init__.py
│   │   └── config.py       # Configurações
│   ├── agents/              # Definição dos agentes Agno
│   │   ├── __init__.py
│   │   ├── estruturador.py  # Agente 1: Estruturador de Conteúdo
│   │   ├── roteirista.py    # Agente 2: Roteirista de Podcast
│   │   └── orquestrador.py  # Orquestra a cadeia de agentes
│   ├── processors/          # Processadores de arquivos
│   │   ├── __init__.py
│   │   └── pdf_processor.py  # Extração de texto de PDF
│   ├── services/            # Serviços de negócio
│   │   ├── __init__.py
│   │   ├── storage_service.py  # Upload/download MinIO
│   │   ├── tts_service.py      # Integração com Gemini TTS
│   │   └── core_client.py      # Cliente HTTP para Backend Core
│   ├── api/                 # Endpoints HTTP
│   │   ├── __init__.py
│   │   └── routes/
│   │       ├── __init__.py
│   │       ├── process.py   # POST /api/process/chapter
│   │       └── health.py    # Health checks
│   └── utils/              # Utilitários
│       ├── __init__.py
│       ├── openai_client.py
│       └── gemini_client.py
├── agno_config.yaml         # Configuração do Agno
├── pyproject.toml
└── .env.example
```

#### 3.1.2 Configuração do Agno
- [ ] Criar `agno_config.yaml` com:
  - Configuração de agentes
  - Configuração de tarefas assíncronas
  - Configuração de retry e error handling
  - Configuração de rate limiting

### 3.2 Processamento de PDF

#### 3.2.1 Processador de PDF
- [ ] Criar `app/processors/pdf_processor.py` com métodos:
  - `download_pdf_from_url(pdf_url: str) -> bytes`: Download assíncrono do PDF usando signed URL
  - `extract_text(pdf_bytes: bytes) -> str`: Extrair texto bruto do PDF usando PyPDF
  - `validate_pdf(pdf_bytes: bytes) -> bool`: Validar formato e estrutura do PDF
  - Usar `aiohttp` ou `httpx` para download assíncrono
  - Usar `pypdf` ou `PyPDF2` para extração de texto

### 3.3 Agente 1: Estruturador de Conteúdo

#### 3.3.1 Definição do Agente
- [ ] Criar `app/agents/estruturador.py` usando Agno
- [ ] Configurar modelo: ChatGPT 5 nano
- [ ] Definir prompt base:
  ```
  "Analise o texto a seguir. Remova cabeçalhos, rodapés, números de página 
  e artefatos de formatação. Corrija quebras de linha no meio de sentenças. 
  Retorne um objeto JSON com duas chaves: 'texto_limpo' contendo o conteúdo 
  puro do capítulo, e 'conceitos_chave' contendo uma lista das ideias mais 
  importantes abordadas (5 a 10 conceitos)."
  ```

#### 3.3.2 Implementação
- [ ] Implementar método `processar_capitulo()`:
  - Receber texto bruto do capítulo
  - Enviar para ChatGPT 5 nano via Agno
  - Processar resposta JSON
  - Validar estrutura da resposta
  - Retornar texto limpo e conceitos-chave

#### 3.3.3 Tratamento de Erros
- [ ] Implementar retry em caso de falha
- [ ] Implementar fallback para texto não estruturado
- [ ] Logging de erros e respostas

### 3.4 Agente 2: Roteirista de Podcast

#### 3.4.1 Definição do Agente
- [ ] Criar `app/agents/roteirista.py` usando Agno
- [ ] Configurar modelo: ChatGPT 5 nano
- [ ] Definir prompt base dinâmico:
  ```
  "Você é um roteirista de podcast. Crie um roteiro de diálogo de 
  aproximadamente [Duração Alvo] minutos entre dois hosts, 'Alex' (curioso 
  e questionador) e 'Bia' (especialista e didática). A discussão deve 
  cobrir os seguintes conceitos-chave: [Lista de Conceitos-Chave], 
  baseando-se no texto a seguir: '[Texto Limpo]'. O tom deve ser casual, 
  mas informativo. Estruture a saída com 'Alex:' e 'Bia:' para cada fala."
  ```

#### 3.4.2 Cálculo de Duração
- [ ] Implementar função `calcular_duracao_alvo()`:
  - Fórmula: `Duração = (palavras / 500) * 2 + (conceitos_chave * 0.5)`
  - Aplicar teto máximo (ex: 40 minutos)
  - Retornar duração em minutos

#### 3.4.3 Implementação
- [ ] Implementar método `gerar_roteiro()`:
  - Receber texto limpo e conceitos-chave
  - Calcular duração alvo
  - Construir prompt dinâmico
  - Enviar para ChatGPT 5 nano via Agno
  - Validar formato do roteiro
  - Retornar roteiro estruturado

### 3.5 Integração com Gemini TTS

#### 3.5.1 Serviço de TTS
- [ ] Criar `app/services/tts_service.py` com métodos:
  - `synthesize_dialogue_async(script: str) -> bytes`: Sintetizar diálogo completo de forma assíncrona
  - `configure_voices()`: Configurar vozes distintas para Alex e Bia
  - `parse_script(script: str) -> list[dict]`: Parser de roteiro (identificar falas de Alex e Bia)
  - `upload_audio_async(audio_bytes: bytes, filename: str) -> str`: Upload assíncrono do áudio para MinIO
  - `calculate_duration(audio_bytes: bytes) -> float`: Calcular duração do áudio em minutos

#### 3.5.2 Configuração de Vozes
- [ ] Selecionar vozes distintas do Gemini TTS:
  - Voz para "Alex" (masculina, curiosa)
  - Voz para "Bia" (feminina, didática)
- [ ] Configurar parâmetros de síntese (velocidade, pitch, etc.)

#### 3.5.3 Processamento de Roteiro
- [ ] Implementar parser de roteiro:
  - Identificar falas de Alex e Bia
  - Alternar entre vozes conforme personagem
  - Gerar áudio contínuo

#### 3.5.4 Otimização de Custos
- [ ] Agrupar requisições em lotes
- [ ] Usar batch processing do Gemini TTS
- [ ] Implementar cache quando possível
- [ ] Monitorar custos por capítulo

### 3.6 Orquestrador de Agentes

#### 3.6.1 Orquestrador Principal
- [ ] Criar `app/agents/orquestrador.py` que:
  - Coordena a execução sequencial dos agentes
  - Gerencia o fluxo: PDF → Estruturador → Roteirista → TTS
  - Trata erros e retries
  - Atualiza status no backend CRUD

#### 3.6.2 Fluxo de Processamento Assíncrono
- [ ] Implementar método `process_chapter_async(chapter_id: UUID, pdf_url: str) -> None`:
  1. Download assíncrono do PDF usando signed URL
  2. Extração de texto do PDF
  3. Executar Agente 1 (Estruturador) - texto limpo e conceitos-chave
  4. Executar Agente 2 (Roteirista) - gerar roteiro de podcast
  5. Executar síntese de áudio (Gemini TTS) - converter roteiro em áudio
  6. Upload assíncrono do áudio para MinIO
  7. Calcular duração do áudio
  8. Chamar webhook do Backend Core para atualizar status
- [ ] Usar `asyncio` e corrotinas para todas as operações I/O
- [ ] Tratamento de erros em cada etapa com logging detalhado

### 3.7 Processamento Assíncrono com Corrotinas

#### 3.7.1 Endpoint de Processamento
- [ ] Criar endpoint `POST /api/process/chapter` em `app/api/routes/process.py`:
  - Recebe: `{"chapter_id": "...", "book_id": "...", "chapter_number": 1, "pdf_url": "...", "callback_url": "..."}`
  - Validação de entrada com Pydantic
  - Dispara processamento assíncrono usando `BackgroundTasks` do FastAPI
  - Retorna imediatamente: `{"status": "accepted", "chapter_id": "..."}`
  - Processamento acontece em background

#### 3.7.2 Corrotina de Processamento
- [ ] Implementar corrotina assíncrona `process_chapter_background()`:
  - Usar `asyncio` para operações assíncronas
  - Download do PDF (assíncrono)
  - Extração de texto
  - Chamadas aos agentes (assíncronas via Agno)
  - Síntese de áudio (assíncrona)
  - Upload do áudio (assíncrono)
  - Webhook para Backend Core (assíncrono)

#### 3.7.3 Tratamento de Erros Assíncrono
- [ ] Implementar tratamento de erros robusto:
  - Se qualquer etapa falhar, marcar Chapter como FAILED no Backend Core
  - Logging detalhado de erros
  - Retry automático para falhas temporárias (timeouts, rate limits)

### 3.8 API de Processamento e Health

#### 3.8.1 Endpoints HTTP
- [ ] Criar `app/api/routes/process.py`:
  - `POST /api/process/chapter`: Receber requisição de processamento de capítulo
    - Body: `ChapterProcessRequest` (chapter_id, book_id, chapter_number, pdf_url, callback_url)
    - Valida entrada
    - Dispara processamento assíncrono
    - Retorna resposta imediata
  - `GET /api/process/status/{chapter_id}`: Verificar status de processamento (opcional)

#### 3.8.2 Health Check
- [ ] Criar `app/api/routes/health.py`:
  - `GET /health`: Health check básico
  - `GET /health/detailed`: Health check detalhado (MinIO, OpenAI, Gemini TTS)

### 3.9 Integração com Backend Core

#### 3.9.1 Cliente HTTP para Backend Core
- [ ] Criar `app/services/core_client.py` com:
  - `call_webhook(callback_url: str, data: dict) -> None`: Chamar webhook do Backend Core
    - POST para `callback_url` (fornecido na requisição)
    - Body: `{"chapter_id": "...", "audio_url": "...", "duration_minutes": 15.5}`
    - Header: `X-Webhook-Secret` com token de autenticação
  - `update_chapter_status(chapter_id: UUID, status: str, error: str = None) -> None`: Atualizar status via webhook
  - Usar `httpx` ou `aiohttp` para requisições assíncronas
  - Tratamento de erros e retry com exponential backoff

#### 3.9.2 Webhook de Atualização
- [ ] Implementar chamada ao webhook do Backend Core após processamento:
  - URL: `callback_url` fornecido na requisição (geralmente `http://localhost:8000/api/webhooks/agents/chapter-processed`)
  - Método: POST
  - Headers: `X-Webhook-Secret: {WEBHOOK_SECRET}`
  - Body: `{"chapter_id": "...", "audio_url": "...", "duration_minutes": 15.5}`
  - Chamar de forma assíncrona após upload do áudio

### 3.10 Tratamento de Erros e Retry

#### 3.10.1 Estratégias de Retry
- [ ] Configurar retry no Agno para:
  - Falhas de API (OpenAI, Gemini)
  - Timeouts
  - Erros temporários

#### 3.10.2 Fallbacks
- [ ] Implementar fallbacks:
  - Se Estruturador falhar: usar texto bruto limpo
  - Se Roteirista falhar: tentar com prompt simplificado
  - Se TTS falhar: retry com delay exponencial

### 3.11 Logging e Monitoramento

#### 3.11.1 Logging
- [ ] Configurar logging estruturado
- [ ] Log de cada etapa do processamento
- [ ] Log de custos (tokens usados, tempo de TTS)
- [ ] Log de erros com contexto

#### 3.11.2 Métricas
- [ ] Implementar métricas básicas:
  - Tempo de processamento por capítulo
  - Taxa de sucesso/falha
  - Custos por livro/capítulo

### 3.12 Testes

#### 3.12.1 Testes Unitários
- [ ] Testes para processador de PDF
- [ ] Testes para extrator de capítulos
- [ ] Testes para agentes (mocks)
- [ ] Testes para serviço de TTS (mocks)

#### 3.12.2 Testes de Integração
- [ ] Teste completo de processamento de capítulo
- [ ] Teste de integração com backend CRUD
- [ ] Teste de processamento em lote

## Critérios de Conclusão

- [ ] Endpoint `POST /api/process/chapter` funcionando e recebendo requisições do Backend Core
- [ ] Download assíncrono de PDFs usando signed URLs funcionando
- [ ] Extração de texto de PDF funcionando
- [ ] Agente Estruturador funcionando com ChatGPT 5 nano (via Agno)
- [ ] Agente Roteirista funcionando com ChatGPT 5 nano (via Agno)
- [ ] Integração com Gemini TTS funcionando de forma assíncrona
- [ ] Geração de áudio em formato MP3 funcionando
- [ ] Upload assíncrono de áudio para MinIO funcionando
- [ ] Cálculo de duração do áudio funcionando
- [ ] Webhook para Backend Core funcionando (notificação de conclusão)
- [ ] Processamento totalmente assíncrono usando corrotinas
- [ ] Tratamento de erros robusto com logging detalhado
- [ ] Retry automático para falhas temporárias implementado
- [ ] Testes básicos passando

## Próximos Passos

Após concluir esta etapa, seguir para:
- **Etapa 4**: Refinamento do Sistema de Agentes de IA e Geração de Podcast

## Notas Importantes

- **Processamento Assíncrono**: Todas as operações I/O devem ser assíncronas usando `asyncio` e corrotinas
- **Comunicação com Backend Core**: 
  - Recebe requisições via `POST /api/process/chapter`
  - Envia atualizações via webhook para `callback_url` fornecido
  - Usa signed URLs para acesso aos PDFs
- **Armazenamento**: Upload de áudios para MinIO em `podcasts-audios/{book_id}/{chapter_id}.mp3`
- **Orquestração**: Usar Agno para gerenciar a cadeia de agentes (Estruturador → Roteirista)
- **Tratamento de Erros**: 
  - Se qualquer etapa falhar, notificar Backend Core via webhook com status FAILED
  - Implementar retry com exponential backoff para falhas temporárias
  - Logging detalhado de cada etapa para debug
- **Monitoramento**: 
  - Monitorar custos de API (OpenAI e Gemini TTS)
  - Implementar rate limiting para evitar custos excessivos
  - Métricas de tempo de processamento por capítulo
- **Performance**: 
  - Processar múltiplos capítulos em paralelo (limitado por rate limits das APIs)
  - Usar batch processing quando possível (Gemini TTS)
  - Considerar cache de respostas quando apropriado

