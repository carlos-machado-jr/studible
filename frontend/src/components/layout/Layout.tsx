import React from 'react'
import { Sidebar } from './Sidebar'
import { AudioPlayer } from './AudioPlayer'

interface LayoutProps {
  children: React.ReactNode
}

export const Layout: React.FC<LayoutProps> = ({ children }) => {
  return (
    <div className="flex h-screen bg-deezer-black text-white overflow-hidden">
      {/* Sidebar - Fixa à esquerda (Desktop) ou Menu Mobile */}
      <Sidebar />

      {/* Área Principal de Conteúdo */}
      <main className="flex-1 flex flex-col min-w-0 relative overflow-y-auto pb-24 lg:ml-64 pt-16 lg:pt-0">
        {children}
      </main>

      {/* Player - Fixo na parte inferior */}
      <AudioPlayer />
    </div>
  )
}

