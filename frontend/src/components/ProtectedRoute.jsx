import { Navigate, Outlet, useLocation } from 'react-router-dom'

import { useAuth } from '../context/AuthContext'
import FullPageLoader from './ui/FullPageLoader'

/**
 * Guards authenticated routes. Unauthenticated visitors are sent to /login and
 * the attempted location is remembered so they return there after signing in.
 */
export default function ProtectedRoute() {
  const { isAuthenticated, initializing } = useAuth()
  const location = useLocation()

  if (initializing) {
    return <FullPageLoader label="Checking your session..." />
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" replace state={{ from: location }} />
  }

  return <Outlet />
}
