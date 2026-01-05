import React from 'react'
import { Play, Pause, SkipBack, SkipForward, Volume2, VolumeX, Repeat, Shuffle, Loader2 } from 'lucide-react'
import { usePlayerStore } from '../../store/usePlayerStore'
import { useAudioPlayer } from '../../hooks/useAudioPlayer'

export const AudioPlayer: React.FC = () => {
  const {
    currentChapter,
    currentBook,
    isPlaying,
    currentTime,
    duration,
    volume,
    setPlaying,
    setVolume,
    playNext,
    playPrevious
  } = usePlayerStore()

  const { seek, isLoading } = useAudioPlayer()

  const [previousVolume, setPreviousVolume] = React.useState(volume)

  const toggleMute = () => {
    if (volume > 0) {
      setPreviousVolume(volume)
      setVolume(0)
    } else {
      setVolume(previousVolume || 0.7)
    }
  }

  const formatTime = (time: number) => {
    const minutes = Math.floor(time / 60)
    const seconds = Math.floor(time % 60)
    return `${minutes}:${seconds.toString().padStart(2, '0')}`
  }

  const handleSeek = (e: React.MouseEvent<HTMLDivElement>) => {
    const rect = e.currentTarget.getBoundingClientRect()
    const x = e.clientX - rect.left
    const percentage = x / rect.width
    seek(percentage * duration)
  }

  return (
    <div className="fixed bottom-0 left-0 right-0 h-24 bg-deezer-dark/95 backdrop-blur-md border-t border-white/5 px-4 lg:px-6 flex items-center justify-between z-50">
      {/* Informações da Faixa */}
      <div className="flex items-center gap-3 lg:gap-4 w-1/2 lg:w-1/3">
        <div className="w-12 h-12 lg:w-14 lg:h-14 bg-white/10 rounded overflow-hidden flex items-center justify-center shrink-0">
          {currentBook?.cover_url ? (
            <img src={currentBook.cover_url} alt={currentBook.title} className="w-full h-full object-cover" />
          ) : (
            <div className="w-full h-full bg-linear-to-br from-deezer-pink/20 to-transparent flex items-center justify-center">
              <span className="text-[10px] text-deezer-gray font-bold uppercase p-1 text-center">
                {currentBook?.title?.substring(0, 2) || 'ST'}
              </span>
            </div>
          )}
        </div>
        <div className="flex flex-col min-w-0">
          <span className="text-xs lg:text-sm font-medium truncate flex items-center gap-2">
            {currentChapter?.title || 'Selecione um capítulo'}
            {isLoading && <Loader2 size={12} className="animate-spin text-deezer-pink" />}
          </span>
          <span className="text-[10px] lg:text-xs text-deezer-gray truncate">
            {currentBook?.author || 'Studible Player'}
          </span>
        </div>
      </div>

      {/* Controles Principais */}
      <div className="flex flex-col items-center gap-1 lg:gap-2 flex-1 max-w-xl px-4 lg:px-0">
        <div className="flex items-center gap-4 lg:gap-6">
          <button className="hidden sm:block text-deezer-gray hover:text-white transition-colors" aria-label="Shuffle">
            <Shuffle size={16} />
          </button>
          <button 
            onClick={playPrevious}
            className="text-deezer-gray hover:text-white transition-colors"
            aria-label="Anterior"
          >
            <SkipBack size={20} fill="currentColor" />
          </button>
          <button 
            onClick={() => setPlaying(!isPlaying)}
            disabled={!currentChapter}
            aria-label={isPlaying ? "Pausar" : "Reproduzir"}
            className="w-8 h-8 lg:w-10 lg:h-10 bg-white text-deezer-black rounded-full flex items-center justify-center hover:scale-105 transition-transform disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {isPlaying ? (
              <Pause size={20} fill="currentColor" />
            ) : (
              <Play size={20} className="ml-1" fill="currentColor" />
            )}
          </button>
          <button 
            onClick={playNext}
            className="text-deezer-gray hover:text-white transition-colors"
            aria-label="Próximo"
          >
            <SkipForward size={20} fill="currentColor" />
          </button>
          <button className="hidden sm:block text-deezer-gray hover:text-white transition-colors" aria-label="Repeat">
            <Repeat size={16} />
          </button>
        </div>
        
        {/* Barra de Progresso */}
        <div className="w-full flex items-center gap-2 lg:gap-3">
          <span className="text-[9px] lg:text-[10px] text-deezer-gray w-7 lg:w-8 text-right">
            {formatTime(currentTime)}
          </span>
          <div 
            onClick={handleSeek}
            className="flex-1 h-1 lg:h-1.5 bg-white/10 rounded-full relative group cursor-pointer"
          >
            <div 
              style={{ width: `${(currentTime / duration) * 100 || 0}%` }}
              className="absolute inset-y-0 left-0 bg-deezer-pink rounded-full transition-all duration-100"
            >
              <div className="absolute right-0 top-1/2 -translate-y-1/2 w-2.5 h-2.5 bg-white rounded-full opacity-0 group-hover:opacity-100 transition-opacity shadow-lg"></div>
            </div>
          </div>
          <span className="text-[9px] lg:text-[10px] text-deezer-gray w-7 lg:w-8">
            {formatTime(duration)}
          </span>
        </div>
      </div>

      {/* Controles Extras (Volume, etc) */}
      <div className="hidden lg:flex items-center justify-end gap-4 w-1/3">
        <div className="flex items-center gap-2 group">
          <button 
            onClick={toggleMute}
            className="text-deezer-gray hover:text-white transition-colors"
          >
            {volume === 0 ? <VolumeX size={20} /> : <Volume2 size={20} />}
          </button>
          <input 
            type="range"
            min="0"
            max="1"
            step="0.01"
            value={volume}
            onChange={(e) => setVolume(parseFloat(e.target.value))}
            aria-label="Volume"
            className="w-24 h-1 bg-white/10 rounded-full appearance-none cursor-pointer accent-deezer-pink"
          />
        </div>
      </div>
    </div>
  )
}

