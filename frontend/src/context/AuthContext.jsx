import {
  useCallback,
  useEffect,
  useState,
} from 'react'

import api from '../api/axios'
import AuthContext from './AuthContext'

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)

  const fetchCurrentUser = useCallback(async () => {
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
  }, [])

  useEffect(() => {
    let cancelled = false

    Promise.resolve().then(() => {
      if (!cancelled) {
        fetchCurrentUser()
      }
    })

    return () => {
      cancelled = true
    }
  }, [fetchCurrentUser])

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
