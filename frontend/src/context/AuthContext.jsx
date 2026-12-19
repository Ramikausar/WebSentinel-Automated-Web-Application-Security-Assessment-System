import { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react'

import { authApi } from '../api/auth'

const TOKEN_STORAGE_KEY = 'wesentinel.access_token'

const AuthContext = createContext(null)

/**
 * Holds the authenticated session.
 *
 * The JWT access token is persisted in localStorage so a page refresh keeps
 * the user signed in. On startup we call /auth/me to verify the token and
 * load the current profile; an invalid or expired token is discarded silently.
 */
export function AuthProvider({ children }) {
  const [token, setToken] = useState(() => localStorage.getItem(TOKEN_STORAGE_KEY))
  const [user, setUser] = useState(null)
  const [initializing, setInitializing] = useState(() =>
    Boolean(localStorage.getItem(TOKEN_STORAGE_KEY)),
  )

  const clearSession = useCallback(() => {
    localStorage.removeItem(TOKEN_STORAGE_KEY)
    setToken(null)
    setUser(null)
  }, [])

  useEffect(() => {
    const storedToken = localStorage.getItem(TOKEN_STORAGE_KEY)
    if (!storedToken) {
      setInitializing(false)
      return undefined
    }

    let cancelled = false
    const controller = new AbortController()

    ;(async () => {
      try {
        const profile = await authApi.me(storedToken, controller.signal)
        if (!cancelled) {
          setToken(storedToken)
          setUser(profile)
        }
      } catch (error) {
        if (!cancelled && error?.name !== 'AbortError') {
          clearSession()
        }
      } finally {
        if (!cancelled) setInitializing(false)
      }
    })()

    return () => {
      cancelled = true
      controller.abort()
    }
  }, [clearSession])

  const login = useCallback(async (email, password) => {
    const data = await authApi.login(email, password)
    localStorage.setItem(TOKEN_STORAGE_KEY, data.access_token)
    setToken(data.access_token)
    setUser(data.user)
    return data.user
  }, [])

  const register = useCallback(
    async ({ fullName, email, password }) => {
      await authApi.register({ fullName, email, password })
      // Sign the new user in immediately so they land on the app after registering.
      return login(email, password)
    },
    [login],
  )

  const logout = useCallback(async () => {
    const currentToken = localStorage.getItem(TOKEN_STORAGE_KEY)
    try {
      if (currentToken) await authApi.logout(currentToken)
    } catch {
      // The token may already be expired or the server unreachable;
      // the local session is cleared either way.
    } finally {
      clearSession()
    }
  }, [clearSession])

  const value = useMemo(
    () => ({
      user,
      token,
      initializing,
      isAuthenticated: Boolean(user),
      login,
      register,
      logout,
    }),
    [user, token, initializing, login, register, logout],
  )

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth() {
  const context = useContext(AuthContext)
  if (!context) {
    throw new Error('useAuth must be used inside an AuthProvider')
  }
  return context
}
