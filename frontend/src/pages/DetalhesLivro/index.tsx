import React from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { bookService, chapterService } from '../../services/api'
import { usePlayerStore } from '../../store/usePlayerStore'
import { 
  Play, 
  ArrowLeft, 
  Clock, 
  BookOpen, 
  Loader2, 
  CheckCircle2, 
  AlertCircle,
  MoreHorizontal
} from 'lucide-react'
import { Chapter } from '../../types'

export const DetalhesLivro: React.FC = () => {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const { setBook, setChapter, setQueue, currentChapter, isPlaying, setPlaying } = usePlayerStore()

  // Buscar detalhes do livro
  const { data: book, isLoading: isLoadingBook } = useQuery({
    queryKey: ['book', id],
    queryFn: () => bookService.getBook(id!),
    enabled: !!id
  })

  // Buscar capítulos com polling se houver algum em processamento
  const { data: chapters, isLoading: isLoadingChapters } = useQuery({
    queryKey: ['chapters', id],
    queryFn: () => chapterService.listChapters(id!),
    enabled: !!id,
    refetchInterval: (query) => {
      const hasProcessing = query.state.data?.some(ch => ch.status === 'In Progress' || ch.status === 'Pending')
      return hasProcessing ? 5000 : false
    }
  })

  const handlePlayChapter = async (chapter: Chapter) => {
    if (!book || !chapters) return

    // Se o capítulo não tiver áudio ainda, não faz nada
    if (chapter.status !== 'Completed') return

    // Se for o capítulo atual e já tiver uma URL válida, apenas alterna play/pause
    if (currentChapter?.id === chapter.id && currentChapter.signed_audio_url) {
      const url = currentChapter.signed_audio_url.trim()
      if (url && url !== '') {
        setPlaying(!isPlaying)
        return
      }
    }

    try {
      // Obter nova URL assinada ANTES de definir o capítulo
      const { audio_url } = await chapterService.getChapterAudioUrl(chapter.id)
      
      // Validar URL antes de usar
      if (!audio_url || audio_url.trim() === '') {
        console.error("Erro: URL do áudio está vazia ou inválida")
        return
      }

      // Definir livro e fila primeiro
      setBook(book)
      setQueue(chapters.filter(ch => ch.status === 'Completed'))
      
      // Definir capítulo com URL válida - o hook useAudioPlayer vai aguardar o carregamento antes de reproduzir
      setChapter({ ...chapter, signed_audio_url: audio_url })
    } catch (error: any) {
      console.error("Erro ao carregar áudio do capítulo:", error)
      if (error.response) {
        console.error("Status:", error.response.status)
        console.error("Dados:", error.response.data)
      } else if (error.request) {
        console.error("Erro de rede: não foi possível conectar ao servidor")
      } else {
        console.error("Erro:", error.message)
      }
    }
  }

  const formatDuration = (seconds?: number) => {
    if (!seconds) return '--:--'
    const mins = Math.floor(seconds / 60)
    const secs = Math.floor(seconds % 60)
    return `${mins}:${secs.toString().padStart(2, '0')}`
  }

  const getTotalDuration = () => {
    if (!chapters) return '0 min'
    const totalSeconds = chapters.reduce((acc, ch) => acc + (ch.duration_seconds || 0), 0)
    return `${Math.round(totalSeconds / 60)} min`
  }

  if (isLoadingBook || isLoadingChapters) {
    return (
      <div className="flex flex-col items-center justify-center h-full">
        <Loader2 className="w-10 h-10 text-deezer-pink animate-spin mb-4" />
        <p className="text-deezer-gray">Carregando livro...</p>
      </div>
    )
  }

  if (!book) return null

  return (
    <div className="flex-1 overflow-y-auto">
      {/* Header com Gradiente */}
      <div className="relative min-h-[400px] lg:h-80 bg-linear-to-b from-deezer-dark to-deezer-black p-6 lg:p-8 flex flex-col lg:flex-end lg:flex-row items-center lg:items-end gap-6 lg:gap-8 border-b border-white/5">
        <button 
          onClick={() => navigate('/')}
          className="absolute top-4 lg:top-8 left-4 lg:left-8 p-2 bg-black/20 hover:bg-black/40 rounded-full transition-colors z-10"
          aria-label="Voltar para biblioteca"
        >
          <ArrowLeft size={24} />
        </button>

        {/* Capa */}
        <div className="w-40 h-40 lg:w-52 lg:h-52 bg-white/5 rounded-lg shadow-2xl overflow-hidden shrink-0 flex items-center justify-center border border-white/10 mt-8 lg:mt-0">
          {book.cover_url ? (
            <img src={book.cover_url} alt={book.title} className="w-full h-full object-cover" />
          ) : (
            <div className="w-full h-full bg-linear-to-br from-deezer-pink/20 to-deezer-dark flex items-center justify-center">
              <BookOpen size={48} lg:size={64} className="text-deezer-pink/40" />
            </div>
          )}
        </div>

        {/* Info do Livro */}
        <div className="flex flex-col items-center lg:items-start gap-2 mb-2 text-center lg:text-left">
          <span className="text-[10px] lg:text-xs font-bold uppercase tracking-widest text-deezer-gray">LIVRO</span>
          <h1 className="text-3xl lg:text-5xl font-black mb-2">{book.title}</h1>
          <div className="flex flex-wrap justify-center lg:justify-start items-center gap-3 lg:gap-4 text-xs lg:text-sm text-deezer-gray">
            <span className="text-white font-medium">{book.author}</span>
            <span className="hidden sm:inline">•</span>
            <span>{book.total_chapters} capítulos</span>
            <span className="hidden sm:inline">•</span>
            <div className="flex items-center gap-1">
              <Clock size={14} />
              <span>{getTotalDuration()}</span>
            </div>
          </div>
          
          <div className="flex items-center gap-4 mt-6">
            <button 
              onClick={() => chapters?.[0] && handlePlayChapter(chapters[0])}
              disabled={!chapters || chapters[0]?.status !== 'Completed'}
              className="bg-deezer-pink hover:bg-deezer-pink/90 text-white px-6 lg:px-8 py-2.5 lg:py-3 rounded-full font-bold flex items-center gap-2 transition-all active:scale-95 disabled:opacity-50 disabled:cursor-not-allowed shadow-xl shadow-deezer-pink/20 text-sm lg:text-base"
            >
              <Play fill="currentColor" size={18} lg:size={20} />
              OUVIR AGORA
            </button>
            <button className="p-2.5 lg:p-3 border border-white/10 rounded-full hover:bg-white/5 transition-colors" aria-label="Mais opções">
              <MoreHorizontal size={20} />
            </button>
          </div>
        </div>
      </div>

      {/* Lista de Capítulos */}
      <div className="p-4 lg:p-8 pb-32 overflow-x-auto">
        <table className="w-full text-left border-collapse min-w-[500px]">
          <thead>
            <tr className="text-deezer-gray text-[10px] font-bold uppercase tracking-widest border-b border-white/5">
              <th className="py-3 px-4 w-12">#</th>
              <th className="py-3 px-4">TÍTULO</th>
              <th className="py-3 px-4 w-24">DURAÇÃO</th>
              <th className="py-3 px-4 w-32">STATUS</th>
              <th className="py-3 px-4 w-12 text-right"></th>
            </tr>
          </thead>
          <tbody>
            {chapters?.map((chapter, index) => {
              const isActive = currentChapter?.id === chapter.id
              const isCompleted = chapter.status === 'Completed'
              const isProcessing = chapter.status === 'In Progress' || chapter.status === 'Pending'

              return (
                <tr 
                  key={chapter.id}
                  onClick={() => isCompleted && handlePlayChapter(chapter)}
                  className={`group border-b border-white/5 transition-colors ${isCompleted ? 'hover:bg-white/5 cursor-pointer' : 'opacity-60'} ${isActive ? 'bg-white/5' : ''}`}
                >
                  <td className="py-4 px-4 text-sm text-deezer-gray font-medium">
                    {isActive && isPlaying ? (
                      <div className="flex items-end gap-0.5 h-3">
                        <div className="w-0.5 bg-deezer-pink animate-music-bar-1"></div>
                        <div className="w-0.5 bg-deezer-pink animate-music-bar-2"></div>
                        <div className="w-0.5 bg-deezer-pink animate-music-bar-3"></div>
                      </div>
                    ) : (
                      index + 1
                    )}
                  </td>
                  <td className="py-4 px-4">
                    <div className="flex flex-col">
                      <span className={`text-sm font-semibold transition-colors ${isActive ? 'text-deezer-pink' : 'text-white'}`}>
                        {chapter.title}
                      </span>
                    </div>
                  </td>
                  <td className="py-4 px-4 text-sm text-deezer-gray">
                    {formatDuration(chapter.duration_seconds)}
                  </td>
                  <td className="py-4 px-4">
                    <div className="flex items-center gap-2">
                      {isCompleted ? (
                        <CheckCircle2 size={16} className="text-green-500" />
                      ) : isProcessing ? (
                        <Loader2 size={16} className="text-deezer-pink animate-spin" />
                      ) : (
                        <AlertCircle size={16} className="text-red-500" />
                      )}
                      <span className="text-[10px] font-bold uppercase tracking-tight">
                        {chapter.status === 'Completed' ? 'Pronto' : 
                         chapter.status === 'In Progress' ? 'Gerando Áudio' : 
                         chapter.status === 'Pending' ? 'Na Fila' : 'Falhou'}
                      </span>
                    </div>
                  </td>
                  <td className="py-4 px-4 text-right">
                    <button className="opacity-0 group-hover:opacity-100 text-deezer-gray hover:text-white transition-opacity p-2">
                      <MoreHorizontal size={16} />
                    </button>
                  </td>
                </tr>
              )
            })}
          </tbody>
        </table>
        
        {chapters?.length === 0 && !isLoadingChapters && (
          <div className="flex flex-col items-center justify-center py-20 text-deezer-gray">
            <BookOpen size={48} className="mb-4 opacity-20" />
            <p>Nenhum capítulo processado ainda.</p>
          </div>
        )}
      </div>
    </div>
  )
}

