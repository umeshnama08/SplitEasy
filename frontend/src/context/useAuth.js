import { createContext, useContext } from 'react'

// Context shares a value with every component below its provider, without passing props.
export const AuthContext = createContext(null)

// Components call this hook: const { user, login } = useAuth()
export function useAuth() {
  return useContext(AuthContext)
}
