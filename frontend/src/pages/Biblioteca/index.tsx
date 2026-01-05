import React, { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { bookService } from '../../services/api'
import { LivroCard } from '../../components/features/LivroCard'
import { UploadModal } from '../../components/features/UploadModal'
import { Plus, Library, RefreshCcw } from 'lucide-react'

export const Biblioteca: React.FC = () => {
  const [isUploadModalOpen, setIsUploadModalOpen] = useState(false)

  const { data: books, isLoading, isError, refetch, isFetching } = useQuery({
    queryKey: ['books'],
    queryFn: bookService.listBooks,
    refetchInterval: (query) => {
      // Faz polling se houver algum livro em processamento
      const hasProcessing = query.state.data?.some(b => b.status === 'In Progress' || b.status === 'Pending')
      return hasProcessing ? 5000 : false
    }
  })

  return (
    <div className="p-8 max-w-7xl mx-auto w-full">
      <header className="flex items-center justify-between mb-10">
        <div className="flex items-center gap-3">
          <Library className="text-deezer-pink w-8 h-8" />
          <h1 className="text-3xl font-bold tracking-tight">Minha Biblioteca</h1>
        </div>

        <div className="flex items-center gap-4">
           <button 
            onClick={() => refetch()}
            disabled={isFetching}
            className="p-2 text-deezer-gray hover:text-white transition-colors disabled:opacity-50"
          >
            <RefreshCcw size={20} className={isFetching ? 'animate-spin' : ''} />
          </button>
          <button 
            onClick={() => setIsUploadModalOpen(true)}
            className="flex items-center gap-2 bg-deezer-pink hover:bg-deezer-pink/90 text-white px-4 py-2 rounded-full font-bold text-sm transition-all active:scale-95 shadow-lg shadow-deezer-pink/20"
          >
            <Plus size={18} />
            ADICIONAR LIVRO
          </button>
        </div>
      </header>

      {isLoading ? (
        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-6">
          {[...Array(8)].map((_, i) => (
            <div key={i} className="bg-deezer-dark rounded-lg p-4 animate-pulse">
              <div className="aspect-square w-full bg-white/5 rounded-md mb-4"></div>
              <div className="h-4 bg-white/5 rounded w-3/4 mb-2"></div>
              <div className="h-3 bg-white/5 rounded w-1/2"></div>
            </div>
          ))}
        </div>
      ) : isError ? (
        <div className="flex flex-col items-center justify-center py-20 text-center">
          <div className="bg-red-500/10 p-4 rounded-full mb-4">
            <RefreshCcw size={48} className="text-red-500" />
          </div>
          <h2 className="text-xl font-bold mb-2">Erro ao carregar biblioteca</h2>
          <p className="text-deezer-gray mb-6">Não conseguimos conectar com o servidor.</p>
          <button 
            onClick={() => refetch()}
            className="bg-white text-deezer-black px-6 py-2 rounded-full font-bold hover:bg-deezer-gray transition-colors"
          >
            Tentar Novamente
          </button>
        </div>
      ) : books?.length === 0 ? (
        <div className="flex flex-col items-center justify-center py-20 text-center">
          <div className="bg-white/5 p-8 rounded-full mb-6">
            <Plus size={64} className="text-deezer-gray" />
          </div>
          <h2 className="text-2xl font-bold mb-2">Sua biblioteca está vazia</h2>
          <p className="text-deezer-gray mb-8 max-w-md">Faça o upload do seu primeiro PDF para começar a transformar seus livros em podcasts.</p>
          <button 
            onClick={() => setIsUploadModalOpen(true)}
            className="bg-deezer-pink text-white px-8 py-3 rounded-full font-bold hover:bg-deezer-pink/90 transition-all shadow-xl shadow-deezer-pink/20"
          >
            Fazer Primeiro Upload
          </button>
        </div>
      ) : (
        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-6">
          {books?.map((book) => (
            <LivroCard key={book.id} book={book} />
          ))}
        </div>
      )}

      <UploadModal 
        isOpen={isUploadModalOpen} 
        onClose={() => setIsUploadModalOpen(false)} 
      />
    </div>
  )
}

