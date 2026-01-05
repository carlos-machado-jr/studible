# Plano Geral - Plataforma de Podcast de Livros com IA

**Autor**: Manus AI  
**Data**: 16 de dezembro de 2025  
**Versão**: 2.1 (MVP Detalhado - Arquitetura Atualizada)

## Visão Geral

Este documento organiza o desenvolvimento da plataforma em 6 etapas principais, cada uma com seu próprio plano detalhado. A plataforma transforma livros em formato PDF em podcasts de áudio gerados por Inteligência Artificial.

## Estrutura do Projeto

O projeto será desenvolvido em 6 etapas sequenciais:

1. **Etapa 1: Setup e Infraestrutura Base**
   - Configuração inicial do ambiente de desenvolvimento
   - Infraestrutura cloud, banco de dados e serviços base

2. **Etapa 2: Backend CRUD - API e Lógica de Negócio**
   - Desenvolvimento da API principal com FastAPI
   - Focada em CRUD, autenticação, gerenciamento de livros e capítulos

3. **Etapa 3: Backend de Agentes - Processamento com Agno**
   - Desenvolvimento do backend especializado em agentes
   - Uso de Agno para processamento de PDFs e geração de conteúdo

4. **Etapa 4: Sistema de Agentes de IA e Geração de Podcast**
   - Implementação da cadeia de agentes de IA usando Agno
   - Estruturador e Roteirista com ChatGPT 5 nano
   - Geração de áudio com Gemini 2.5 Pro Preview TTS

5. **Etapa 5: Frontend - Interface de Usuário**
   - Desenvolvimento da SPA React com biblioteca
   - Player de áudio e telas de detalhes

6. **Etapa 6: Integração, Testes e Deploy**
   - Integração completa entre todos os componentes
   - Testes end-to-end, otimizações e deploy em produção

## Arquitetura Geral

### Componentes Principais

- **Frontend**: React + TypeScript + Vite
- **Backend CRUD**: Python + FastAPI (focado em operações de banco de dados e API REST)
- **Backend de Agentes**: Python + Agno (focado em processamento de IA e orquestração de agentes)
- **Banco de Dados**: PostgreSQL
- **Armazenamento**: [A definir - Supabase Storage ou Google Cloud Storage]
- **Fila de Tarefas**: Agno nativo (gerenciamento de tarefas assíncronas)

### Stack de IA

- **Modelo de Texto**: ChatGPT 5 nano (para Estruturador e Roteirista)
- **Síntese de Voz**: Google Gemini 2.5 Pro Preview TTS (para geração de áudio)
- **Framework de Agentes**: Agno (orquestração e gerenciamento de agentes)

## Decisões de Arquitetura

### Sobre Armazenamento

**Opções disponíveis:**
1. **Google Cloud Storage**: Integração nativa com Gemini TTS, escalável, seguro
2. **AWS S3**: Alternativa robusta, amplamente usado, boa integração
3. **Supabase Storage**: Gratuito até certo limite, fácil integração com PostgreSQL, bom para MVP
4. **Azure Blob Storage**: Boa opção se já usar ecossistema Microsoft
5. **Armazenamento local/self-hosted**: MinIO ou similar - mais controle, mas requer manutenção

**Recomendação para MVP**: Supabase Storage (se já usar PostgreSQL) ou Google Cloud Storage (para integração nativa com Gemini TTS).

### Sobre Fila de Tarefas

**Por que usar fila de tarefas?**
- Processamento assíncrono de PDFs (pode levar minutos)
- Geração de áudio em lotes (5 capítulos por vez)
- Gerenciamento de custos (agrupar requisições TTS)
- Escalabilidade (múltiplos workers processando em paralelo)
- Resiliência (retry automático em caso de falha)

**Alternativas:**
1. **Celery + Redis/RabbitMQ**: Robusto, mas adiciona complexidade
2. **Agno nativo**: Agno pode gerenciar tarefas assíncronas internamente ✅ **RECOMENDADO PARA MVP**
3. **FastAPI BackgroundTasks**: Simples, mas limitado para tarefas longas
4. **Supabase Edge Functions**: Se usar Supabase, pode processar via webhooks
5. **Sem fila (síncrono)**: Mais simples, mas UX ruim (usuário espera muito tempo)

**Decisão**: Usar **Agno nativo** para gerenciar tarefas assíncronas, simplificando a arquitetura. Se precisar de mais controle depois, migrar para Celery.

## Regras de Negócio Principais

1. **Upload e Processamento**: Usuário faz upload de PDF → sistema valida, extrai capa/título/autor, divide em capítulos
2. **Geração em Lotes**: Processamento de 5 capítulos por vez para melhorar UX
3. **Duração Dinâmica**: Calculada usando fórmula baseada em palavras e conceitos-chave
4. **Personalização Padrão**: MVP sem customização - personas fixas ("Host Curioso" e "Host Explicativo")
5. **Estrutura de Dados**: Livro → Capítulos → Podcasts (um arquivo de áudio por capítulo)
6. **Acesso Progressivo**: Capítulos podem ser reproduzidos assim que concluídos individualmente

## Próximos Passos

Cada etapa terá seu próprio arquivo markdown detalhado (`02_Etapa_1_Setup.md`, `03_Etapa_2_Backend_CRUD.md`, etc.) com:
- Objetivos específicos
- Tarefas técnicas detalhadas
- Dependências entre componentes
- Critérios de conclusão
- Arquivos e estruturas a serem criados
- Comandos e configurações necessárias

## Referências

- Documento original: `Plano_de_Desenvolvimento_Detalhado_v2_Plataforma_de_Podcast_de_Livros_com_IA.pdf`
- Agno: Framework de agentes de IA
- Google Gemini 2.5 Pro Preview TTS: Documentação de preços e API
- ChatGPT 5 nano: Modelo de texto para processamento

