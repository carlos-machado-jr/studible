import React, { useState } from 'react'
import { X, Upload, FileText, Loader2, CheckCircle2, AlertCircle } from 'lucide-react'
import { bookService } from '../../services/api'
import { toast } from 'sonner'
import { useQueryClient } from '@tanstack/react-query'

interface UploadModalProps {
  isOpen: boolean
  onClose: () => void
}

export const UploadModal: React.FC<UploadModalProps> = ({ isOpen, onClose }) => {
  const [file, setFile] = useState<File | null>(null)
  const [title, setTitle] = useState('')
  const [author, setAuthor] = useState('')
  const [isUploading, setIsUploading] = useState(false)
  const queryClient = useQueryClient()

  if (!isOpen) return null

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      const selectedFile = e.target.files[0]
      if (selectedFile.type !== 'application/pdf') {
        toast.error('Apenas arquivos PDF são permitidos')
        return
      }
      setFile(selectedFile)
      // Tentar extrair nome do arquivo como título inicial
      if (!title) {
        setTitle(selectedFile.name.replace('.pdf', ''))
      }
    }
  }

  const handleUpload = async () => {
    if (!file) return

    setIsUploading(true)
    try {
      await bookService.uploadBook(file, title, author)
      toast.success('Livro enviado com sucesso! O processamento começou.')
      queryClient.invalidateQueries({ queryKey: ['books'] })
      onClose()
      // Reset form
      setFile(null)
      setTitle('')
      setAuthor('')
    } catch (error) {
      console.error(error)
      toast.error('Erro ao enviar o livro. Tente novamente.')
    } finally {
      setIsUploading(false)
    }
  }

  return (
    <div className="fixed inset-0 z-[100] flex items-center justify-center p-4">
      {/* Overlay */}
      <div 
        className="absolute inset-0 bg-black/80 backdrop-blur-sm"
        onClick={!isUploading ? onClose : undefined}
      />
      
      {/* Modal Content */}
      <div className="relative w-full max-w-md bg-deezer-dark rounded-xl shadow-2xl border border-white/5 p-6 overflow-hidden">
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-xl font-bold">Adicionar Novo Livro</h2>
          <button 
            onClick={onClose}
            disabled={isUploading}
            className="text-deezer-gray hover:text-white transition-colors"
          >
            <X size={24} />
          </button>
        </div>

        <div className="space-y-4">
          {/* File Drop Zone */}
          <div className={`relative border-2 border-dashed rounded-lg p-8 transition-colors flex flex-col items-center justify-center ${file ? 'border-deezer-pink bg-deezer-pink/5' : 'border-white/10 hover:border-white/20'}`}>
            <input
              type="file"
              accept=".pdf"
              onChange={handleFileChange}
              disabled={isUploading}
              className="absolute inset-0 w-full h-full opacity-0 cursor-pointer disabled:cursor-not-allowed"
            />
            {file ? (
              <>
                <FileText className="text-deezer-pink w-12 h-12 mb-2" />
                <p className="text-sm font-medium text-center truncate w-full px-4">{file.name}</p>
                <p className="text-[10px] text-deezer-gray mt-1 uppercase">{(file.size / 1024 / 1024).toFixed(2)} MB</p>
              </>
            ) : (
              <>
                <Upload className="text-deezer-gray w-12 h-12 mb-2" />
                <p className="text-sm font-medium">Clique ou arraste seu PDF aqui</p>
                <p className="text-xs text-deezer-gray mt-1">PDF até 100MB</p>
              </>
            )}
          </div>

          <div className="space-y-3">
            <div>
              <label className="text-[10px] font-bold text-deezer-gray uppercase mb-1 block">Título do Livro (Opcional)</label>
              <input
                type="text"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                disabled={isUploading}
                placeholder="Ex: O Pequeno Príncipe"
                className="w-full bg-white/5 border border-white/10 rounded-md px-3 py-2 text-sm focus:outline-none focus:border-deezer-pink transition-colors"
              />
            </div>
            <div>
              <label className="text-[10px] font-bold text-deezer-gray uppercase mb-1 block">Autor (Opcional)</label>
              <input
                type="text"
                value={author}
                onChange={(e) => setAuthor(e.target.value)}
                disabled={isUploading}
                placeholder="Ex: Antoine de Saint-Exupéry"
                className="w-full bg-white/5 border border-white/10 rounded-md px-3 py-2 text-sm focus:outline-none focus:border-deezer-pink transition-colors"
              />
            </div>
          </div>

          <button
            onClick={handleUpload}
            disabled={!file || isUploading}
            className={`w-full py-3 rounded-md font-bold text-sm transition-all flex items-center justify-center gap-2 ${!file || isUploading ? 'bg-white/10 text-deezer-gray cursor-not-allowed' : 'bg-deezer-pink text-white hover:bg-deezer-pink/90 active:scale-95'}`}
          >
            {isUploading ? (
              <>
                <Loader2 size={18} className="animate-spin" />
                ENVIANDO...
              </>
            ) : (
              <>
                <CheckCircle2 size={18} />
                COMEÇAR PROCESSAMENTO
              </>
            )}
          </button>
        </div>
      </div>
    </div>
  )
}

