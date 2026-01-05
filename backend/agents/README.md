# Backend de Agentes - Studible

Backend especializado em processamento de IA para transformar capítulos de livros em podcasts.

## Funcionalidades

- Download assíncrono de PDFs usando signed URLs
- Extração de texto de PDFs
- Agente Estruturador: limpa e estrutura texto usando ChatGPT
- Agente Roteirista: gera roteiros de podcast usando ChatGPT
- Síntese de voz usando Google Cloud Text-to-Speech (Gemini)
- Upload assíncrono de áudios para MinIO
- Webhooks para notificar Backend Core sobre conclusão

## Estrutura

```
app/
├── agents/              # Agentes de IA
│   ├── estruturador.py  # Agente que estrutura conteúdo
│   ├── roteirista.py    # Agente que gera roteiros
│   └── orquestrador.py  # Orquestra o fluxo completo
├── processors/          # Processadores de arquivos
│   └── pdf_processor.py # Extração de texto de PDFs
├── services/            # Serviços de negócio
│   ├── storage_service.py  # Upload/download MinIO
│   ├── tts_service.py      # Síntese de voz
│   └── core_client.py      # Cliente HTTP para Backend Core
├── api/                 # Endpoints HTTP
│   └── routes/
│       ├── process.py   # POST /api/process/chapter
│       └── health.py    # Health checks
└── utils/              # Utilitários
    ├── openai_client.py
    └── gemini_client.py
```

## Endpoints

### POST /api/process/chapter

Processa um capítulo completo.

**Request:**
```json
{
  "chapter_id": "uuid",
  "book_id": "uuid",
  "chapter_number": 1,
  "pdf_url": "signed-url-do-pdf",
  "callback_url": "http://localhost:8000/api/webhooks/agents/chapter-processed"
}
```

**Response:**
```json
{
  "status": "accepted",
  "chapter_id": "uuid",
  "message": "Chapter processing started"
}
```

### GET /health

Health check básico.

### GET /health/detailed

Health check detalhado verificando conectividade com:
- OpenAI API
- Google Cloud TTS
- MinIO

## Configuração

Copie `.env.example` para `.env` e configure:

- `OPENAI_API_KEY`: Chave da API OpenAI
- `OPENAI_MODEL`: Modelo a usar (ex: "gpt-4o-mini")
- `GOOGLE_APPLICATION_CREDENTIALS`: Caminho para credenciais do Google Cloud
- `MINIO_ENDPOINT`, `MINIO_ACCESS_KEY`, `MINIO_SECRET_KEY`: Configurações do MinIO
- `WEBHOOK_SECRET`: Secret para autenticar webhooks com Backend Core

## Fluxo de Processamento

1. **Download do PDF**: Baixa PDF usando signed URL
2. **Extração de Texto**: Extrai texto bruto do PDF
3. **Estruturador**: Limpa texto e identifica conceitos-chave
4. **Roteirista**: Gera roteiro de podcast em formato diálogo
5. **TTS**: Sintetiza áudio usando vozes distintas para Alex e Bia
6. **Upload**: Faz upload do áudio para MinIO
7. **Webhook**: Notifica Backend Core sobre conclusão

## Notas de Implementação

### Combinação de Áudios

A combinação de áudios MP3 atualmente usa concatenação simples de bytes, que não é ideal. Para produção, recomenda-se usar `pydub`:

```python
from pydub import AudioSegment

# Combinar áudios corretamente
combined = AudioSegment.empty()
for audio_bytes in audio_parts:
    audio = AudioSegment.from_mp3(io.BytesIO(audio_bytes))
    combined += audio
```

### Modelo OpenAI

O código está configurado para usar `gpt-4o-mini` como padrão (mais econômico). Para usar modelos mais avançados, ajuste `OPENAI_MODEL` no `.env`.

### Vozes TTS

As vozes estão configuradas para português brasileiro:
- Alex: `pt-BR-Neural2-C` (masculina)
- Bia: `pt-BR-Neural2-A` (feminina)

Para outras línguas, ajuste em `tts_service.py`.

## Desenvolvimento

```bash
# Instalar dependências
make install

# Rodar servidor de desenvolvimento
make dev

# Servidor roda em http://localhost:8001
```

## Testes

```bash
# Testar health check
curl http://localhost:8001/health

# Testar processamento (exemplo)
curl -X POST http://localhost:8001/api/process/chapter \
  -H "Content-Type: application/json" \
  -d '{
    "chapter_id": "uuid",
    "book_id": "uuid",
    "chapter_number": 1,
    "pdf_url": "signed-url",
    "callback_url": "http://localhost:8000/api/webhooks/agents/chapter-processed"
  }'
```

