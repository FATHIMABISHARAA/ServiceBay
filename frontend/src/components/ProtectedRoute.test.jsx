import { beforeEach, describe, expect, it, vi } from 'vitest'
import { render, screen } from '@testing-library/react'
import { MemoryRouter, Route, Routes } from 'react-router-dom'

import ProtectedRoute from './ProtectedRoute'

const { mockUseAuth } = vi.hoisted(() => ({
  mockUseAuth: vi.fn(),
}))

vi.mock('../context/useAuth', () => ({
  useAuth: mockUseAuth,
}))

function renderProtectedRoute(authState, allowedRoles = ['ADMIN']) {
  mockUseAuth.mockReturnValue(authState)

  return render(
    <MemoryRouter initialEntries={['/protected']}>
      <Routes>
        <Route path="/login" element={<p>Login Page</p>} />
        <Route path="/unauthorized" element={<p>Unauthorized Page</p>} />

        <Route element={<ProtectedRoute allowedRoles={allowedRoles} />}>
          <Route path="/protected" element={<p>Protected Dashboard</p>} />
        </Route>
      </Routes>
    </MemoryRouter>
  )
}

describe('ProtectedRoute', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('shows loading message while authentication is being checked', () => {
    renderProtectedRoute({
      user: null,
      loading: true,
    })

    expect(
      screen.getByText('Checking authentication...')
    ).toBeInTheDocument()

    expect(screen.queryByText('Protected Dashboard')).not.toBeInTheDocument()
  })

  it('redirects unauthenticated users to login', () => {
    renderProtectedRoute({
      user: null,
      loading: false,
    })

    expect(screen.getByText('Login Page')).toBeInTheDocument()
  })

  it('redirects users with unauthorized roles', () => {
    renderProtectedRoute(
      {
        user: { id: 1, role: 'TECHNICIAN' },
        loading: false,
      },
      ['ADMIN', 'ADVISOR']
    )

    expect(screen.getByText('Unauthorized Page')).toBeInTheDocument()
  })

  it('allows ADMIN access when ADMIN role is permitted', () => {
    renderProtectedRoute({
      user: { id: 1, role: 'ADMIN' },
      loading: false,
    })

    expect(screen.getByText('Protected Dashboard')).toBeInTheDocument()
  })

  it('allows ADVISOR access when ADVISOR role is permitted', () => {
    renderProtectedRoute(
      {
        user: { id: 2, role: 'ADVISOR' },
        loading: false,
      },
      ['ADMIN', 'ADVISOR']
    )

    expect(screen.getByText('Protected Dashboard')).toBeInTheDocument()
  })

  it('allows TECHNICIAN access when TECHNICIAN role is permitted', () => {
    renderProtectedRoute(
      {
        user: { id: 3, role: 'TECHNICIAN' },
        loading: false,
      },
      ['TECHNICIAN']
    )

    expect(screen.getByText('Protected Dashboard')).toBeInTheDocument()
  })
})
