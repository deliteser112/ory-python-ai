import React from 'react'
import { Routes, Route, Navigate } from 'react-router-dom'
import Navigation from './components/Navigation'
import LoginPage from './pages/LoginPage'
import UploadPage from './pages/UploadPage'
import QueryPage from './pages/QueryPage'
import DashboardPage from './pages/DashboardPage'
import { DocumentProvider } from './context/DocumentContext'
import { AuthProvider, useAuth } from './context/AuthContext'

const ProtectedRoute: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { isAuthenticated, isLoading } = useAuth()
  
  if (isLoading) {
    return <div className="min-h-screen flex items-center justify-center">Loading...</div>
  }
  
  if (!isAuthenticated) {
    return <Navigate to="/login" replace />
  }
  
  return <>{children}</>
}

function App() {
  return (
    <AuthProvider>
      <DocumentProvider>
        <div className="min-h-screen bg-gray-50">
          <Routes>
            <Route path="/login" element={<LoginPage />} />
            <Route path="/" element={
              <ProtectedRoute>
                <>
                  <Navigation />
                  <main className="container mx-auto px-4 py-8">
                    <UploadPage />
                  </main>
                </>
              </ProtectedRoute>
            } />
            <Route path="/upload" element={
              <ProtectedRoute>
                <>
                  <Navigation />
                  <main className="container mx-auto px-4 py-8">
                    <UploadPage />
                  </main>
                </>
              </ProtectedRoute>
            } />
            <Route path="/query" element={
              <ProtectedRoute>
                <>
                  <Navigation />
                  <main className="container mx-auto px-4 py-8">
                    <QueryPage />
                  </main>
                </>
              </ProtectedRoute>
            } />
            <Route path="/dashboard" element={
              <ProtectedRoute>
                <>
                  <Navigation />
                  <main className="container mx-auto px-4 py-8">
                    <DashboardPage />
                  </main>
                </>
              </ProtectedRoute>
            } />
          </Routes>
        </div>
      </DocumentProvider>
    </AuthProvider>
  )
}

export default App
