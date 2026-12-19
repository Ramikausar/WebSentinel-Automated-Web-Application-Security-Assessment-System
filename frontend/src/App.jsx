import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'

import GuestRoute from './components/GuestRoute'
import ProtectedRoute from './components/ProtectedRoute'
import AppShell from './components/layout/AppShell'
import { AuthProvider } from './context/AuthContext'
import LoginPage from './pages/LoginPage'
import OverviewPage from './pages/OverviewPage'
import RegisterPage from './pages/RegisterPage'

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <Routes>
          {/* Pages for unauthenticated visitors only */}
          <Route element={<GuestRoute />}>
            <Route path="/login" element={<LoginPage />} />
            <Route path="/register" element={<RegisterPage />} />
          </Route>

          {/* Authenticated application shell */}
          <Route element={<ProtectedRoute />}>
            <Route element={<AppShell />}>
              <Route index element={<OverviewPage />} />
            </Route>
          </Route>

          {/* Unknown paths fall back to the app root (which redirects to login if needed) */}
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </AuthProvider>
    </BrowserRouter>
  )
}
