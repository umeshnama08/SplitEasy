import { useEffect, useState } from 'react'
import api, { LOGOUT_EVENT, TOKEN_KEY } from '../api/client'
import { AuthContext } from './useAuth'

export function AuthProvider({ children }) {
  // State: when it changes, React re-renders the components that use it.
  const [user, setUser] = useState(null)
  // True while we check a saved token, so we don't redirect to /login too early.
  const [loading, setLoading] = useState(() => Boolean(localStorage.getItem(TOKEN_KEY)))

  // An effect runs after rendering. The empty [] means "only when first shown".
  useEffect(() => {
    const handleLogout = () => setUser(null)
    window.addEventListener(LOGOUT_EVENT, handleLogout)

    // After a page reload, use the saved token to fetch the user again.
    if (localStorage.getItem(TOKEN_KEY)) {
      api
        .get('/api/auth/me')
        .then((response) => setUser(response.data))
        .catch(() => {}) // a 401 is handled in client.js
        .finally(() => setLoading(false))
    }

    return () => window.removeEventListener(LOGOUT_EVENT, handleLogout) // cleanup
  }, [])

  async function login(email, password) {
    const { data } = await api.post('/api/auth/login', { email, password })
    localStorage.setItem(TOKEN_KEY, data.access_token)
    const me = await api.get('/api/auth/me')
    setUser(me.data)
  }

  async function register(name, email, password) {
    await api.post('/api/auth/register', { name, email, password })
    // Register returns no token, so log in straight away.
    await login(email, password)
  }

  function logout() {
    localStorage.removeItem(TOKEN_KEY)
    setUser(null)
  }

  return (
    <AuthContext.Provider value={{ user, loading, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  )
}
