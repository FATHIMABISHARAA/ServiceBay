import { beforeEach, describe, expect, it, vi } from 'vitest'
import { act, render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'

import { AuthProvider } from './AuthContext.jsx'
import { useAuth } from './useAuth'

const { mockGet, mockPost } = vi.hoisted(() => ({
  mockGet: vi.fn(),
  mockPost: vi.fn(),
}))

vi.mock('../api/axios', () => ({
  default: {
    get: mockGet,
    post: mockPost,
  },
}))

function AuthConsumer() {
  const { user, loading, login, logout, fetchCurrentUser } = useAuth()

  return (
    <div>
      <p data-testid="loading">{String(loading)}</p>
      <p data-testid="user">{user ? user.username : 'No user'}</p>

      <button onClick={() => login('admin', 'password123')}>
        Login
      </button>

      <button onClick={() => logout().catch(() => {})}>

        Logout
      </button>

      <button onClick={fetchCurrentUser}>
        Refresh session
      </button>
    </div>
  )
}

function renderAuthProvider() {
  return render(
    <AuthProvider>
      <AuthConsumer />
    </AuthProvider>
  )
}

describe('AuthContext', () => {
  beforeEach(() => {
    vi.clearAllMocks()

    mockGet.mockImplementation((url) => {
      if (url === '/auth/me/') {
        return Promise.resolve({
          data: { user: null },
        })
      }

      if (url === '/auth/csrf/') {
        return Promise.resolve({ data: {} })
      }

      return Promise.resolve({ data: {} })
    })

    mockPost.mockResolvedValue({
      data: { user: null },
    })
  })

  it('loads the current authenticated session', async () => {
    const admin = {
      id: 1,
      username: 'admin',
      role: 'ADMIN',
    }

    mockGet.mockResolvedValueOnce({
      data: { user: admin },
    })

    renderAuthProvider()

    await waitFor(() => {
      expect(screen.getByTestId('user')).toHaveTextContent('admin')
      expect(screen.getByTestId('loading')).toHaveTextContent('false')
    })

    expect(mockGet).toHaveBeenCalledWith('/auth/me/')
  })

  it('sets user to null when session loading fails', async () => {
    mockGet.mockRejectedValueOnce(new Error('Session expired'))

    renderAuthProvider()

    await waitFor(() => {
      expect(screen.getByTestId('user')).toHaveTextContent('No user')
      expect(screen.getByTestId('loading')).toHaveTextContent('false')
    })
  })

  it('logs in successfully and updates the authenticated user', async () => {
    const user = userEvent.setup()

    const admin = {
      id: 1,
      username: 'admin',
      role: 'ADMIN',
    }

    mockPost.mockResolvedValueOnce({
      data: { user: admin },
    })

    renderAuthProvider()

    await waitFor(() => {
      expect(screen.getByTestId('loading')).toHaveTextContent('false')
    })

    await user.click(screen.getByRole('button', { name: 'Login' }))

    await waitFor(() => {
      expect(screen.getByTestId('user')).toHaveTextContent('admin')
    })

    expect(mockGet).toHaveBeenCalledWith('/auth/csrf/')
    expect(mockPost).toHaveBeenCalledWith('/auth/login/', {
      username: 'admin',
      password: 'password123',
    })
  })

  it('logs out successfully and clears the authenticated user', async () => {
    const user = userEvent.setup()

    mockGet.mockResolvedValueOnce({
      data: {
        user: {
          id: 1,
          username: 'admin',
          role: 'ADMIN',
        },
      },
    })

    renderAuthProvider()

    await waitFor(() => {
      expect(screen.getByTestId('user')).toHaveTextContent('admin')
    })

    await user.click(screen.getByRole('button', { name: 'Logout' }))

    await waitFor(() => {
      expect(screen.getByTestId('user')).toHaveTextContent('No user')
    })

    expect(mockPost).toHaveBeenCalledWith('/auth/logout/')
  })

  it('clears the authenticated user even when logout API fails', async () => {
    const user = userEvent.setup()

    mockGet.mockResolvedValueOnce({
      data: {
        user: {
          id: 1,
          username: 'admin',
          role: 'ADMIN',
        },
      },
    })

    mockPost.mockRejectedValueOnce(new Error('Logout request failed'))

    renderAuthProvider()

    await waitFor(() => {
      expect(screen.getByTestId('user')).toHaveTextContent('admin')
    })

    await act(async () => {
      await user.click(screen.getByRole('button', { name: 'Logout' }))
    })

    await waitFor(() => {
      expect(screen.getByTestId('user')).toHaveTextContent('No user')
    })
  })

  it('refreshes the current session when requested', async () => {
    const user = userEvent.setup()

    renderAuthProvider()

    await waitFor(() => {
      expect(screen.getByTestId('loading')).toHaveTextContent('false')
    })

    const advisor = {
      id: 2,
      username: 'advisor',
      role: 'ADVISOR',
    }

    mockGet.mockResolvedValueOnce({
      data: { user: advisor },
    })

    await user.click(screen.getByRole('button', { name: 'Refresh session' }))

    await waitFor(() => {
      expect(screen.getByTestId('user')).toHaveTextContent('advisor')
    })
  })
})
