# Etapa 4: Sistema de Agentes de IA e Geração de Podcast

## Objetivo

Refinar e otimizar o sistema de agentes de IA, melhorar a qualidade dos roteiros gerados, otimizar o processo de síntese de áudio e garantir que o fluxo completo de geração de podcast funcione de forma eficiente e confiável.

## Duração Estimada

5-7 dias

## Dependências

- Etapa 2 concluída (Backend CRUD)
- Etapa 3 concluída (Backend de Agentes)

## Tarefas Detalhadas

### 4.1 Refinamento do Agente Estruturador

#### 4.1.1 Melhorias no Prompt
- [ ] Refinar prompt para melhor extração de conceitos-chave:
  - Instruir para identificar temas principais
  - Priorizar conceitos que geram discussão interessante
  - Limitar a 5-10 conceitos mais relevantes
  - Garantir diversidade de conceitos

#### 4.1.2 Validação de Saída
- [ ] Implementar validação robusta:
  - Verificar formato JSON válido
  - Validar presença de `texto_limpo` e `conceitos_chave`
  - Validar que conceitos-chave é uma lista
  - Validar que texto limpo não está vazio
  - Validar tamanho mínimo/máximo de conceitos

#### 4.1.3 Pós-processamento
- [ ] Implementar limpeza adicional:
  - Remover conceitos duplicados
  - Normalizar formatação do texto
  - Corrigir encoding issues
  - Remover caracteres especiais problemáticos

### 4.2 Refinamento do Agente Roteirista

#### 4.2.1 Melhorias no Prompt
- [ ] Refinar prompt para melhor qualidade de diálogo:
  - Instruir para criar conversa natural e fluida
  - Garantir alternância adequada entre Alex e Bia
  - Instruir para cobrir todos os conceitos-chave
  - Manter tom casual mas informativo
  - Evitar repetições excessivas

#### 4.2.2 Estrutura do Roteiro
- [ ] Definir formato padrão:
  - Introdução breve (30-60 segundos)
  - Desenvolvimento dos conceitos (maior parte)
  - Conclusão/resumo (30-60 segundos)
  - Transições suaves entre tópicos

#### 4.2.3 Validação de Duração
- [ ] Implementar validação:
  - Estimar duração do roteiro gerado
  - Comparar com duração alvo
  - Ajustar se necessário (pedir mais conteúdo ou reduzir)
  - Garantir que está dentro do limite máximo

#### 4.2.4 Qualidade do Conteúdo
- [ ] Implementar verificações:
  - Garantir que todos os conceitos-chave foram abordados
  - Verificar que não há informações contraditórias
  - Validar que o conteúdo está relacionado ao texto original
  - Verificar coerência do diálogo

### 4.3 Otimização da Síntese de Áudio

#### 4.3.1 Processamento de Roteiro para TTS
- [ ] Implementar parser inteligente:
  - Identificar falas de Alex e Bia com precisão
  - Tratar casos especiais (interrupções, ênfases)
  - Adicionar pausas naturais entre falas
  - Marcar mudanças de voz

#### 4.3.2 Configuração de Vozes
- [ ] Otimizar configurações:
  - Testar diferentes vozes disponíveis no Gemini TTS
  - Selecionar vozes que soam distintas mas complementares
  - Ajustar velocidade de fala (se necessário)
  - Configurar pausas entre falas

#### 4.3.3 Processamento em Lote
- [ ] Otimizar batch processing:
  - Agrupar requisições eficientemente
  - Minimizar número de chamadas à API
  - Gerenciar limites de rate
  - Monitorar custos por batch

#### 4.3.4 Qualidade do Áudio
- [ ] Implementar verificações:
  - Validar que o arquivo de áudio foi gerado
  - Verificar duração do áudio gerado
  - Validar qualidade mínima (não corrompido)
  - Testar reprodução do áudio

### 4.4 Cálculo de Duração Dinâmica

#### 4.4.1 Implementação da Fórmula
- [ ] Implementar cálculo preciso:
  ```python
  duracao = (palavras / 500) * 2 + (conceitos_chave * 0.5)
  ```
- [ ] Aplicar teto máximo (40 minutos)
- [ ] Aplicar piso mínimo (5 minutos)
- [ ] Validar resultados

#### 4.4.2 Ajustes Baseados em Conteúdo
- [ ] Considerar fatores adicionais:
  - Densidade de informação
  - Complexidade do texto
  - Número de exemplos/casos
  - Ajustar fórmula se necessário

### 4.5 Gerenciamento de Lotes

#### 4.5.1 Lógica de Processamento em Lotes
- [ ] Implementar processamento de 5 capítulos por vez:
  - Identificar próximos 5 capítulos pendentes
  - Processar em paralelo (quando possível)
  - Aguardar conclusão antes de próximo lote
  - Atualizar status progressivamente

#### 4.5.2 Priorização
- [ ] Implementar lógica de prioridade:
  - Processar capítulos em ordem numérica
  - Permitir que usuário ouça primeiros capítulos enquanto outros processam
  - Gerenciar fila de processamento

#### 4.5.3 Monitoramento de Progresso
- [ ] Implementar tracking:
  - Percentual de conclusão do livro
  - Tempo estimado restante
  - Status de cada capítulo
  - Notificações de progresso (opcional)

### 4.6 Tratamento de Erros Avançado

#### 4.6.1 Estratégias de Retry
- [ ] Implementar retry inteligente:
  - Retry com backoff exponencial
  - Diferentes estratégias por tipo de erro
  - Limite máximo de tentativas
  - Logging detalhado de tentativas

#### 4.6.2 Fallbacks
- [ ] Implementar fallbacks robustos:
  - Se Estruturador falhar: usar texto bruto com limpeza básica
  - Se Roteirista falhar: tentar com prompt simplificado
  - Se TTS falhar: retry com delay maior
  - Se tudo falhar: marcar como falha e notificar

#### 4.6.3 Recuperação de Estado
- [ ] Implementar recuperação:
  - Salvar progresso intermediário
  - Permitir retomar processamento
  - Evitar reprocessar etapas concluídas
  - Limpar recursos em caso de falha

### 4.7 Otimização de Custos

#### 4.7.1 Monitoramento de Custos
- [ ] Implementar tracking:
  - Tokens usados por agente
  - Custo de TTS por capítulo
  - Custo total por livro
  - Alertas de custo excessivo

#### 4.7.2 Otimizações
- [ ] Implementar otimizações:
  - Cache de respostas quando apropriado
  - Reduzir tamanho de prompts quando possível
  - Usar batch processing eficientemente
  - Limitar duração máxima de podcasts

#### 4.7.3 Relatórios
- [ ] Criar relatórios de custo:
  - Dashboard de custos (opcional)
  - Relatório por livro
  - Tendências de custo
  - Alertas automáticos

### 4.8 Qualidade e Validação

#### 4.8.1 Validação de Qualidade
- [ ] Implementar checks de qualidade:
  - Roteiro não está vazio
  - Roteiro tem estrutura adequada
  - Áudio foi gerado corretamente
  - Duração está dentro do esperado

#### 4.8.2 Testes de Qualidade
- [ ] Criar testes de qualidade:
  - Testar com diferentes tipos de conteúdo
  - Validar que conceitos-chave são abordados
  - Verificar naturalidade do diálogo
  - Testar qualidade do áudio gerado

### 4.9 Performance e Escalabilidade

#### 4.9.1 Otimização de Performance
- [ ] Identificar gargalos:
  - Tempo de processamento por etapa
  - Tempo total de processamento
  - Uso de recursos (CPU, memória)

#### 4.9.2 Melhorias
- [ ] Implementar melhorias:
  - Processamento paralelo quando possível
  - Otimização de chamadas de API
  - Cache de resultados intermediários
  - Otimização de upload/download

### 4.10 Documentação e Logging

#### 4.10.1 Documentação
- [ ] Documentar:
  - Fluxo completo de processamento
  - Configurações de agentes
  - Parâmetros de TTS
  - Estratégias de retry e fallback

#### 4.10.2 Logging
- [ ] Melhorar logging:
  - Log estruturado de cada etapa
  - Log de decisões dos agentes
  - Log de custos e métricas
  - Log de erros com contexto completo

## Critérios de Conclusão

- [ ] Qualidade dos roteiros gerados é consistente e adequada
- [ ] Áudio gerado tem qualidade aceitável
- [ ] Processamento em lotes funciona corretamente
- [ ] Tratamento de erros é robusto
- [ ] Custos estão dentro do esperado
- [ ] Performance é adequada (tempo de processamento razoável)
- [ ] Sistema é confiável (taxa de sucesso alta)
- [ ] Logging e monitoramento estão completos

## Próximos Passos

Após concluir esta etapa, seguir para:
- **Etapa 5**: Desenvolvimento do Frontend

## Notas Importantes

- Focar em qualidade do conteúdo gerado
- Monitorar custos continuamente
- Testar com diferentes tipos de livros
- Coletar feedback sobre qualidade dos podcasts
- Iterar nos prompts baseado em resultados
- Manter balanceamento entre qualidade e custo

