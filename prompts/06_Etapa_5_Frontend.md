# Etapa 5: Frontend - Interface de Usuário

## Objetivo

Desenvolver a Single-Page Application (SPA) React com TypeScript que fornece uma interface intuitiva e funcional para os usuários gerenciarem seus livros, visualizarem capítulos e reproduzirem podcasts. A interface será inspirada no design do Deezer para garantir familiaridade e usabilidade.

## Duração Estimada

7-10 dias

## Dependências

- Etapa 2 concluída (Backend CRUD)
- Etapa 4 concluída (Sistema de Agentes de IA)

## Tarefas Detalhadas

### 5.1 Setup do Projeto Frontend

#### 5.1.1 Inicialização do Projeto
- [ ] Criar projeto React com Vite + TypeScript
- [ ] Configurar estrutura de diretórios:
```
frontend/
├── src/
│   ├── components/          # Componentes reutilizáveis
│   │   ├── common/         # Componentes comuns (Button, Card, etc.)
│   │   ├── layout/         # Componentes de layout (Sidebar, Player)
│   │   └── features/       # Componentes específicos de features
│   ├── pages/              # Páginas/Views
│   │   ├── Biblioteca/
│   │   └── DetalhesLivro/
│   ├── hooks/              # Custom hooks
│   ├── services/           # Serviços de API
│   ├── store/              # Estado global (se usar Redux/Zustand)
│   ├── types/              # TypeScript types
│   ├── utils/              # Utilitários
│   ├── styles/             # Estilos globais
│   ├── App.tsx
│   └── main.tsx
├── public/
├── package.json
├── tsconfig.json
├── vite.config.ts
└── .env.example
```

#### 5.1.2 Configuração de Dependências
- [ ] Instalar dependências principais:
  - React Router DOM (roteamento)
  - Axios (chamadas API)
  - @tanstack/react-query (gerenciamento de estado servidor)
  - Zustand (estado global)
  - Tailwind CSS (estilização)
  - Lucide React (ícones)
  - Sonner (notificações/toasts)

#### 5.1.3 Configuração de Build
- [ ] Configurar Vite
- [ ] Configurar TypeScript
- [ ] Configurar ESLint e Prettier
- [ ] Configurar variáveis de ambiente (`VITE_API_URL`)

#### 5.1.4 Configuração de Estilização (Tailwind)
- [ ] Inicializar Tailwind CSS (`npx tailwindcss init -p`)
- [ ] Configurar `tailwind.config.js` com caminhos dos componentes
- [ ] Adicionar diretivas do Tailwind ao `src/index.css`

### 5.2 Componentes de Layout

#### 5.2.1 Sidebar Fixa (Esquerda)
- [ ] Criar componente `Sidebar`:
  - Logo da aplicação
  - Link "Minha Biblioteca" (ativo por padrão)
  - Botão "Adicionar Novo Livro"
  - Estilo fixo à esquerda
  - Responsivo (colapsar em mobile)

#### 5.2.2 Player Fixo (Inferior)
- [ ] Criar componente `AudioPlayer`:
  - Fixo na parte inferior da tela
  - Visível em todas as páginas
  - Exibir capa do livro atual
  - Título do capítulo atual
  - Controles: anterior, play/pause, próximo
  - Barra de progresso (scrubber)
  - Controle de velocidade (1x, 1.5x, 2x)
  - Indicador de tempo atual / tempo total
  - Estado persistente (manter ao navegar)

#### 5.2.3 Layout Principal
- [ ] Criar componente `Layout`:
  - Integrar Sidebar e Player
  - Área de conteúdo principal
  - Gerenciar espaçamento adequado

### 5.3 Página: Minha Biblioteca (Home)

#### 5.3.1 Estrutura da Página
- [ ] Criar página `Biblioteca`:
  - Header com título "Minha Biblioteca"
  - Grade de cards responsiva
  - Loading state
  - Empty state (sem livros)
  - Error state

#### 5.3.2 Card de Livro
- [ ] Criar componente `LivroCard`:
  - Imagem da capa (com fallback/placeholder visual baseado no título)
  - Título do livro
  - Nome do autor
  - Selo de status visual:
    - Ícone de carregamento para "Processando"
    - Ícone de play para "Concluído"
    - Ícone de erro para "Falha"
  - Hover effects
  - Click para navegar para detalhes (se concluído)

#### 5.3.3 Integração com API
- [ ] Criar hook `useLivros`:
  - Buscar lista de livros
  - Gerenciar estado de loading/error
  - Atualizar automaticamente (polling ou websocket)

### 5.4 Página: Detalhes do Livro

#### 5.4.1 Header da Página
- [ ] Criar seção de header:
  - Capa do livro (tamanho maior, à esquerda)
  - Informações à direita:
    - Título do livro
    - Nome do autor
    - Número total de capítulos
    - Duração total (soma de todos os podcasts)
  - Botão grande "Ouça Agora" (inicia primeiro capítulo)

#### 5.4.2 Lista de Capítulos
- [ ] Criar componente `CapitulosList`:
  - Tabela com colunas:
    - `#`: Número do capítulo
    - `TÍTULO`: Título do capítulo
    - `DURAÇÃO`: Duração do episódio
    - `STATUS`: Ícone indicando se está pronto
  - Linhas clicáveis (inicia reprodução)
  - Destaque do capítulo atual sendo reproduzido
  - Loading state para capítulos em processamento

#### 5.4.3 Integração com API
- [ ] Criar hook `useLivroDetalhes`:
  - Buscar detalhes do livro
  - Buscar lista de capítulos
  - Gerenciar estado de loading/error
  - Atualizar status em tempo real

### 5.5 Funcionalidade de Upload

#### 5.5.1 Modal de Upload
- [ ] Criar componente `UploadModal`:
  - Input de arquivo (drag & drop)
  - Preview do arquivo selecionado
  - Validação (formato PDF, tamanho máximo)
  - Botão de upload
  - Loading state durante upload
  - Feedback de sucesso/erro

#### 5.5.2 Integração com API
- [ ] Criar função de upload:
  - Upload multipart/form-data
  - Mostrar progresso
  - Criar livro no backend após upload
  - Navegar para detalhes do livro

### 5.6 Gerenciamento de Estado do Player

#### 5.6.1 Estado Global do Player
- [ ] Criar store/context para player (Zustand):
  - Livro atual
  - Capítulo atual
  - Estado de reprodução (playing/paused)
  - Tempo atual
  - Duração total
  - Velocidade de reprodução
  - Fila de reprodução (próximos capítulos)
  - Implementar persistência com `persist` middleware do Zustand (opcional para progresso)

#### 5.6.2 Controles do Player
- [ ] Implementar funções:
  - `play()`: Iniciar reprodução
  - `pause()`: Pausar reprodução
  - `next()`: Próximo capítulo
  - `previous()`: Capítulo anterior
  - `seek()`: Ir para posição específica
  - `setSpeed()`: Alterar velocidade
  - `loadChapter()`: Carregar novo capítulo

#### 5.6.3 Integração com HTML5 Audio
- [ ] Criar hook `useAudioPlayer`:
  - Gerenciar elemento `<audio>` nativo
  - Obter URL assinada do backend
  - Controlar reprodução
  - Atualizar progresso em tempo real
  - Tratar eventos (ended, error, etc.)

### 5.7 Atualização em Tempo Real

#### 5.7.1 Polling de Status
- [ ] Implementar polling com React Query:
  - Configurar `refetchInterval` para livros/capítulos em processamento
  - Invalidar queries relacionadas quando o status mudar
  - Parar polling quando todos os capítulos estiverem "Completed" ou "Failed"

#### 5.7.2 WebSockets (Opcional)
- [ ] Implementar WebSockets (se disponível):
  - Conexão com backend
  - Receber atualizações em tempo real
  - Atualizar UI instantaneamente

### 5.8 Estilização e Design

#### 5.8.1 Sistema de Design
- [ ] Definir design system:
  - Cores principais
  - Tipografia
  - Espaçamentos
  - Componentes base
  - Tema claro/escuro (opcional)

#### 5.8.2 Responsividade
- [ ] Implementar responsividade:
  - Mobile-first approach
  - Breakpoints adequados
  - Sidebar colapsável em mobile
  - Player adaptável
  - Grid responsivo

#### 5.8.3 Animações e Transições
- [ ] Adicionar animações sutis:
  - Transições de página
  - Loading states
  - Hover effects
  - Feedback de ações

### 5.9 Tratamento de Erros

#### 5.9.1 Error Boundaries
- [ ] Implementar Error Boundaries:
  - Capturar erros de renderização
  - Exibir UI de erro amigável
  - Logging de erros

#### 5.9.2 Tratamento de Erros de API
- [ ] Tratar erros de API:
  - Mensagens de erro amigáveis
  - Retry automático quando apropriado
  - Fallbacks quando possível

### 5.10 Otimizações

#### 5.10.1 Performance
- [ ] Implementar otimizações:
  - Lazy loading de componentes
  - Code splitting
  - Memoização quando necessário
  - Otimização de re-renders

#### 5.10.2 Caching
- [ ] Implementar cache:
  - Cache de dados da API (React Query)
  - Cache de imagens
  - Cache de URLs assinadas (quando válidas)

### 5.11 Acessibilidade

#### 5.11.1 ARIA e Semântica
- [ ] Implementar acessibilidade:
  - Labels adequados
  - ARIA attributes
  - Navegação por teclado
  - Contraste adequado

### 5.12 Testes

#### 5.12.1 Testes de Componentes
- [ ] Criar testes:
  - Componentes principais
  - Hooks customizados
  - Funções utilitárias

#### 5.12.2 Testes E2E (Opcional)
- [ ] Testes end-to-end:
  - Fluxo completo de upload
  - Reprodução de áudio
  - Navegação entre páginas

## Critérios de Conclusão

- [ ] Interface completa e funcional
- [ ] Player de áudio funcionando corretamente
- [ ] Upload de PDF funcionando
- [ ] Visualização de biblioteca funcionando
- [ ] Visualização de detalhes do livro funcionando
- [ ] Atualização de status em tempo real funcionando
- [ ] Design responsivo implementado
- [ ] Tratamento de erros implementado
- [ ] Performance adequada
- [ ] Acessibilidade básica implementada

## Próximos Passos

Após concluir esta etapa, seguir para:
- **Etapa 6**: Integração, Testes e Deploy

## Notas Importantes

- Manter UX simples e intuitiva
- Focar em performance (carregamento rápido)
- Garantir que player funcione em diferentes navegadores
- Testar com diferentes tamanhos de tela
- Considerar offline-first para player (cache de áudio)
- Manter consistência visual com design inspirado no Deezer

