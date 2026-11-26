import axios from 'axios'

// localStorage keeps the token across page reloads. Any script on the page can read it,
// which is an accepted trade-off for this learning project.
export const TOKEN_KEY = 'spliteasy_token'
// Fired when the server rejects our token; AuthContext listens for it.
export const LOGOUT_EVENT = 'spliteasy:logout'

const api = axios.create({ baseURL: import.meta.env.VITE_API_URL })

// Interceptors are like middleware around every request and response.
api.interceptors.request.use((config) => {
  const token = localStorage.getItem(TOKEN_KEY)
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

api.interceptors.response.use(
  (response) => response,
  (error) => {
    const token = localStorage.getItem(TOKEN_KEY)
    // Log out only if the request that failed used the current token. A wrong password
    // on the login form is also a 401, and must just show an error.
    const tokenRejected =
      error.response?.status === 401 &&
      error.config.url !== '/api/auth/login' &&
      token &&
      error.config.headers.Authorization === `Bearer ${token}`

    if (tokenRejected) {
      localStorage.removeItem(TOKEN_KEY)
      window.dispatchEvent(new Event(LOGOUT_EVENT))
    }
    return Promise.reject(error) // the caller still receives the error
  },
)

export default api
