import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import App from './App'
import { userManager } from './auth'
import { AuthGate } from './components/AuthGate'
import './index.css'

const queryClient = new QueryClient()

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <QueryClientProvider client={queryClient}>
      <AuthGate userManager={userManager}>
        <App />
      </AuthGate>
    </QueryClientProvider>
  </StrictMode>,
)
