import { useAuth } from '../context/useAuth'

// Placeholder until the groups feature is built.
export default function Groups() {
  const { user, logout } = useAuth()

  return (
    <main className="card">
      <h1>Your groups</h1>
      <p>Hi {user.name}. Groups are coming soon.</p>
      <button type="button" className="secondary" onClick={logout}>
        Log out
      </button>
    </main>
  )
}
