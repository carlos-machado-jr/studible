import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import { Toaster } from 'sonner'
import { Layout } from './components/layout/Layout'
import { Biblioteca } from './pages/Biblioteca'
import { DetalhesLivro } from './pages/DetalhesLivro'
import { ErrorBoundary } from './components/common/ErrorBoundary'

const queryClient = new QueryClient()

function App() {
  return (
    <ErrorBoundary>
      <QueryClientProvider client={queryClient}>
        <Router>
          <Layout>
            <Routes>
              <Route path="/" element={<Biblioteca />} />
              <Route path="/livro/:id" element={<DetalhesLivro />} />
            </Routes>
          </Layout>
          <Toaster position="top-right" theme="dark" closeButton />
        </Router>
      </QueryClientProvider>
    </ErrorBoundary>
  )
}

export default App
