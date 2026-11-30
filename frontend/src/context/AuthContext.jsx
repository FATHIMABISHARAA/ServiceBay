
import {
  createContext,
  useContext,
  useEffect,
  useState,
} from 'react'

import api from '../api/axios'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)

  async function fetchCurrentUser() {
    try {
      const response = await api.get('/auth/me/')
      setUser(response.data.user)
      return response.data.user
    } catch {
      setUser(null)
      return null
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchCurrentUser()
  }, [])

  async function login(username, password) {
    await api.get('/auth/csrf/')

    const response = await api.post('/auth/login/', {
      username,
      password,
    })

    setUser(response.data.user)

    return response.data.user
  }

  async function logout() {
    try {
      await api.post('/auth/logout/')
    } finally {
      setUser(null)
    }
  }

  return (
    <AuthContext.Provider
      value={{
        user,
        loading,
        login,
        logout,
        fetchCurrentUser,
      }}
    >
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  return useContext(AuthContext)
}
