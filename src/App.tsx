import { useEffect } from 'react'
import { BrowserRouter, Routes, Route } from 'react-router-dom'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { useAuth } from '@/hooks/useAuth'
import { AuthGuard } from '@/components/AuthGuard'
import { Layout } from '@/components/Layout'
import { Login } from '@/pages/Login'
import { Register } from '@/pages/Register'
import { Dashboard } from '@/pages/Dashboard'
import { Customers } from '@/pages/Customers'
import { CustomerDetail } from '@/pages/CustomerDetail'
import { Appointments } from '@/pages/Appointments'
import { Services } from '@/pages/Services'

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 1000 * 60,
      retry: 1,
    },
  },
})

function AppRoutes() {
  const { initialize } = useAuth()

  useEffect(() => {
    initialize()
  }, [initialize])

  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route path="/register" element={<Register />} />
      <Route
        path="/"
        element={
          <AuthGuard>
            <Layout><Dashboard /></Layout>
          </AuthGuard>
        }
      />
      <Route
        path="/customers"
        element={
          <AuthGuard>
            <Layout><Customers /></Layout>
          </AuthGuard>
        }
      />
      <Route
        path="/customers/:id"
        element={
          <AuthGuard>
            <Layout><CustomerDetail /></Layout>
          </AuthGuard>
        }
      />
      <Route
        path="/appointments"
        element={
          <AuthGuard>
            <Layout><Appointments /></Layout>
          </AuthGuard>
        }
      />
      <Route
        path="/services"
        element={
          <AuthGuard>
            <Layout><Services /></Layout>
          </AuthGuard>
        }
      />
    </Routes>
  )
}

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <AppRoutes />
      </BrowserRouter>
    </QueryClientProvider>
  )
}
