import { Navigate, Outlet } from 'react-router-dom'

import { useAuth } from '../context/AuthContext'
import FullPageLoader from './ui/FullPageLoader'

/**
 * Guards pages meant only for unauthenticated visitors (login, register).
 * Signed-in users are redirected to the workspace.
 */
export default function GuestRoute() {
  const { isAuthenticated, initializing } = useAuth()

  if (initializing) {
    return <FullPageLoader label="Checking your session..." />
  }

  if (isAuthenticated) {
    return <Navigate to="/" replace />
  }

  return <Outlet />
}
