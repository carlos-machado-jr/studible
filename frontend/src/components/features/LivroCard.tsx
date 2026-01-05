import React from 'react'
import { Link } from 'react-router-dom'
import { Play, Loader2, AlertCircle, BookOpen } from 'lucide-react'
import { Book } from '../../types'

interface LivroCardProps {
  book: Book
  onClick?: () => void
}

export const LivroCard: React.FC<LivroCardProps> = ({ book, onClick }) => {
  const getStatusIcon = () => {
    switch (book.status) {
      case 'In Progress':
        return <Loader2 className="w-5 h-5 text-deezer-pink animate-spin" />
      case 'Completed':
        return <Play className="w-5 h-5 text-white" fill="currentColor" />
      case 'Failed':
        return <AlertCircle className="w-5 h-5 text-red-500" />
      default:
        return <BookOpen className="w-5 h-5 text-deezer-gray" />
    }
  }

  const isClickable = book.status === 'Completed' || book.status === 'In Progress'

  return (
    <Link 
      to={isClickable ? `/livro/${book.id}` : '#'}
      onClick={isClickable ? onClick : (e) => e.preventDefault()}
      className={`group relative bg-deezer-dark rounded-lg p-4 transition-all duration-300 hover:bg-white/5 ${!isClickable ? 'opacity-60 cursor-not-allowed' : 'cursor-pointer'}`}
    >
      {/* Capa do Livro */}
      <div className="aspect-square w-full bg-white/5 rounded-md mb-4 overflow-hidden relative shadow-lg group-hover:shadow-deezer-pink/10 group-hover:-translate-y-1 transition-all">
        {book.cover_url ? (
          <img src={book.cover_url} alt={book.title} className="w-full h-full object-cover" />
        ) : (
          <div className="w-full h-full bg-gradient-to-br from-deezer-pink/20 to-deezer-dark flex flex-col items-center justify-center p-4">
            <span className="text-deezer-pink/40 mb-2">
              <BookOpen size={48} />
            </span>
            <span className="text-[10px] font-bold text-center text-deezer-gray uppercase tracking-widest px-2">
              {book.title}
            </span>
          </div>
        )}

        {/* Overlay de Status (no hover) */}
        {isClickable && (
          <div className="absolute inset-0 bg-black/40 flex items-center justify-center opacity-0 group-hover:opacity-100 transition-opacity">
            <div className="w-12 h-12 bg-deezer-pink rounded-full flex items-center justify-center shadow-xl">
              <Play className="text-white ml-1" fill="currentColor" size={24} />
            </div>
          </div>
        )}
        
        {/* Badge de Status Fixo */}
        <div className="absolute bottom-2 right-2 bg-deezer-black/80 backdrop-blur-md p-1.5 rounded-full border border-white/5">
          {getStatusIcon()}
        </div>
      </div>

      {/* Informações */}
      <div className="flex flex-col min-w-0">
        <h3 className="text-sm font-semibold text-white truncate group-hover:text-deezer-pink transition-colors">
          {book.title}
        </h3>
        <p className="text-xs text-deezer-gray truncate mt-1">
          {book.author || 'Autor Desconhecido'}
        </p>
        <div className="mt-3 flex items-center justify-between">
          <span className="text-[10px] font-medium text-deezer-gray uppercase tracking-tighter">
            {book.total_chapters} Capítulos
          </span>
          {book.status === 'In Progress' && (
            <span className="text-[10px] text-deezer-pink font-bold animate-pulse">
              PROCESSANDO...
            </span>
          )}
        </div>
      </div>
    </Link>
  )
}

