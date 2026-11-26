import { Navigate, Outlet } from 'react-router-dom'
import { useAuth } from '../context/useAuth'

// Wraps pages that need a logged-in user. This is only for navigation:
// the API checks the token itself, which is what actually protects the data.
export default function ProtectedRoute() {
  const { user, loading } = useAuth()

  if (loading) return <p className="loading">Loading…</p>
  if (!user) return <Navigate to="/login" replace />

  return <Outlet /> // renders the matching child route
}
