import React from 'react'

interface ErrorBoundaryProps {
  children: React.ReactNode
}

interface ErrorBoundaryState {
  hasError: boolean
}

export class ErrorBoundary extends React.Component<ErrorBoundaryProps, ErrorBoundaryState> {
  constructor(props: ErrorBoundaryProps) {
    super(props)
    this.state = { hasError: false }
  }

  static getDerivedStateFromError(_: Error) {
    return { hasError: true }
  }

  componentDidCatch(error: Error, errorInfo: React.ErrorInfo) {
    console.error('ErrorBoundary caught an error:', error, errorInfo)
  }

  render() {
    if (this.state.hasError) {
      return (
        <div className="flex flex-col items-center justify-center h-screen bg-deezer-black text-white p-6 text-center">
          <h2 className="text-2xl font-bold mb-4">Ops! Algo deu errado.</h2>
          <p className="text-deezer-gray mb-8">
            Ocorreu um erro inesperado na interface. Tente recarregar a página.
          </p>
          <button
            onClick={() => window.location.reload()}
            className="bg-deezer-pink text-white px-8 py-3 rounded-full font-bold hover:bg-deezer-pink/90 transition-all"
          >
            Recarregar Página
          </button>
        </div>
      )
    }

    return this.props.children
  }
}

