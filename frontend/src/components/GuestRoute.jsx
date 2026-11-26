import { Navigate, Outlet } from 'react-router-dom'
import { useAuth } from '../context/useAuth'

// For login and register. Once there is a user, including right after
// logging in or registering, this sends them to /groups.
export default function GuestRoute() {
  const { user, loading } = useAuth()

  if (loading) return <p className="loading">Loading…</p>
  if (user) return <Navigate to="/groups" replace />

  return <Outlet />
}
