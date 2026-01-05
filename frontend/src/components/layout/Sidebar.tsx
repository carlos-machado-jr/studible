import React, { useState } from 'react'
import { Link, useLocation } from 'react-router-dom'
import { Library, PlusSquare, Headset, X, Menu } from 'lucide-react'
import { UploadModal } from '../features/UploadModal'

export const Sidebar: React.FC = () => {
  const location = useLocation()
  const [isUploadModalOpen, setIsUploadModalOpen] = useState(false)
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false)

  const navItems = [
    { name: 'Minha Biblioteca', icon: Library, path: '/' },
  ]

  const SidebarContent = () => (
    <div className="flex flex-col h-full bg-deezer-dark border-r border-white/5">
      <div className="p-6 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <Headset className="text-deezer-pink w-8 h-8" />
          <span className="text-2xl font-bold tracking-tight">Studible</span>
        </div>
        <button 
          onClick={() => setIsMobileMenuOpen(false)}
          className="lg:hidden p-2 text-deezer-gray"
        >
          <X size={24} />
        </button>
      </div>

      <nav className="flex-1 px-4 py-4 space-y-2">
        {navItems.map((item) => (
          <Link
            key={item.path}
            to={item.path}
            onClick={() => setIsMobileMenuOpen(false)}
            aria-label={item.name}
            className={`flex items-center gap-3 px-3 py-2 rounded-md transition-colors ${
              location.pathname === item.path
                ? 'bg-white/10 text-white font-medium'
                : 'text-deezer-gray hover:text-white hover:bg-white/5'
            }`}
          >
            <item.icon size={20} />
            {item.name}
          </Link>
        ))}
      </nav>

      <div className="p-4 border-t border-white/5">
        <button 
          onClick={() => {
            setIsUploadModalOpen(true)
            setIsMobileMenuOpen(false)
          }}
          aria-label="Adicionar Novo Livro"
          className="flex items-center gap-3 w-full px-3 py-2 bg-deezer-pink hover:bg-deezer-pink/90 text-white rounded-md transition-all font-medium"
        >
          <PlusSquare size={20} />
          Adicionar Livro
        </button>
      </div>
    </div>
  )

  return (
    <>
      {/* Desktop Sidebar */}
      <aside className="hidden lg:flex w-64 flex-col fixed inset-y-0 left-0 z-50">
        <SidebarContent />
      </aside>

      {/* Mobile Menu Button */}
      <div className="lg:hidden fixed top-0 left-0 right-0 h-16 bg-deezer-dark/80 backdrop-blur-md z-40 px-6 flex items-center justify-between border-b border-white/5">
        <div className="flex items-center gap-3">
          <Headset className="text-deezer-pink w-6 h-6" />
          <span className="text-xl font-bold tracking-tight">Studible</span>
        </div>
        <button 
          onClick={() => setIsMobileMenuOpen(true)}
          className="p-2 text-deezer-gray hover:text-white"
          aria-label="Abrir menu"
        >
          <Menu size={24} />
        </button>
      </div>

      {/* Mobile Sidebar Overlay */}
      {isMobileMenuOpen && (
        <div className="lg:hidden fixed inset-0 z-[60] flex">
          <div className="fixed inset-0 bg-black/60 backdrop-blur-sm" onClick={() => setIsMobileMenuOpen(false)} />
          <div className="relative w-64 animate-in slide-in-from-left duration-300">
            <SidebarContent />
          </div>
        </div>
      )}

      <UploadModal 
        isOpen={isUploadModalOpen} 
        onClose={() => setIsUploadModalOpen(false)} 
      />
    </>
  )
}

