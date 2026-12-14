import { beforeEach, describe, expect, it, vi } from 'vitest'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes } from 'react-router-dom'

import Login from './Login'

const { mockUseAuth, mockLogin } = vi.hoisted(() => ({
  mockUseAuth: vi.fn(),
  mockLogin: vi.fn(),
}))

vi.mock('../context/useAuth', () => ({
  useAuth: mockUseAuth,
}))

function renderLogin(initialUser = null) {
  mockUseAuth.mockReturnValue({
    user: initialUser,
    login: mockLogin,
  })

  return render(
    <MemoryRouter initialEntries={['/login']}>
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="/admin" element={<p>Admin Dashboard</p>} />
        <Route path="/advisor" element={<p>Advisor Dashboard</p>} />
        <Route path="/technician" element={<p>Technician Dashboard</p>} />
        <Route path="/dashboard" element={<p>Dashboard</p>} />
      </Routes>
    </MemoryRouter>
  )
}

describe('Login', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    mockLogin.mockReset()
  })

  it('renders the login form', () => {
    renderLogin()

    expect(screen.getByText('ServiceBay')).toBeInTheDocument()
    expect(screen.getByText('Staff Login')).toBeInTheDocument()
    expect(
      screen.getByPlaceholderText('Enter username or phone number')
    ).toBeInTheDocument()
    expect(
      screen.getByPlaceholderText('Enter your password')
    ).toBeInTheDocument()
    expect(
      screen.getByRole('button', { name: 'Sign In' })
    ).toBeInTheDocument()
  })

  it('logs in an ADMIN and navigates to admin dashboard', async () => {
    const user = userEvent.setup()
    mockLogin.mockResolvedValue({ role: 'ADMIN' })

    renderLogin()

    await user.type(
      screen.getByPlaceholderText('Enter username or phone number'),
      'admin'
    )
    await user.type(
      screen.getByPlaceholderText('Enter your password'),
      'password123'
    )
    await user.click(screen.getByRole('button', { name: 'Sign In' }))

    expect(mockLogin).toHaveBeenCalledWith('admin', 'password123')
    expect(await screen.findByText('Admin Dashboard')).toBeInTheDocument()
  })

  it('logs in an ADVISOR and navigates to advisor dashboard', async () => {
    const user = userEvent.setup()
    mockLogin.mockResolvedValue({ role: 'ADVISOR' })

    renderLogin()

    await user.type(
      screen.getByPlaceholderText('Enter username or phone number'),
      'advisor'
    )
    await user.type(
      screen.getByPlaceholderText('Enter your password'),
      'password123'
    )
    await user.click(screen.getByRole('button', { name: 'Sign In' }))

    expect(await screen.findByText('Advisor Dashboard')).toBeInTheDocument()
  })

  it('logs in a TECHNICIAN and navigates to technician dashboard', async () => {
    const user = userEvent.setup()
    mockLogin.mockResolvedValue({ role: 'TECHNICIAN' })

    renderLogin()

    await user.type(
      screen.getByPlaceholderText('Enter username or phone number'),
      'technician'
    )
    await user.type(
      screen.getByPlaceholderText('Enter your password'),
      'password123'
    )
    await user.click(screen.getByRole('button', { name: 'Sign In' }))

    expect(
      await screen.findByText('Technician Dashboard')
    ).toBeInTheDocument()
  })

  it('displays the server error when login fails', async () => {
    const user = userEvent.setup()

    mockLogin.mockRejectedValue({
      response: {
        data: {
          message: 'Invalid credentials.',
        },
      },
    })

    renderLogin()

    await user.type(
      screen.getByPlaceholderText('Enter username or phone number'),
      'wrong-user'
    )
    await user.type(
      screen.getByPlaceholderText('Enter your password'),
      'wrong-password'
    )
    await user.click(screen.getByRole('button', { name: 'Sign In' }))

    expect(await screen.findByText('Invalid credentials.')).toBeInTheDocument()
  })

  it('displays the fallback error when no server message exists', async () => {
    const user = userEvent.setup()
    mockLogin.mockRejectedValue(new Error('Network error'))

    renderLogin()

    await user.type(
      screen.getByPlaceholderText('Enter username or phone number'),
      'admin'
    )
    await user.type(
      screen.getByPlaceholderText('Enter your password'),
      'password123'
    )
    await user.click(screen.getByRole('button', { name: 'Sign In' }))

    expect(
      await screen.findByText(
        'Login failed. Check your username and password.'
      )
    ).toBeInTheDocument()
  })

  it('displays an error for an invalid account role', async () => {
    const user = userEvent.setup()
    mockLogin.mockResolvedValue({ role: 'UNKNOWN' })

    renderLogin()

    await user.type(
      screen.getByPlaceholderText('Enter username or phone number'),
      'staff'
    )
    await user.type(
      screen.getByPlaceholderText('Enter your password'),
      'password123'
    )
    await user.click(screen.getByRole('button', { name: 'Sign In' }))

    expect(
      await screen.findByText(
        'Your account does not have a valid role.'
      )
    ).toBeInTheDocument()
  })

  it('redirects an already authenticated user to dashboard', () => {
    renderLogin({ id: 1, role: 'ADMIN' })

    expect(screen.getByText('Dashboard')).toBeInTheDocument()
    expect(screen.queryByText('Staff Login')).not.toBeInTheDocument()
    expect(mockLogin).not.toHaveBeenCalled()
  })

  it('disables the button and shows loading text while signing in', async () => {
    const user = userEvent.setup()

    let resolveLogin

    mockLogin.mockReturnValue(
      new Promise((resolve) => {
        resolveLogin = resolve
      })
    )

    renderLogin()

    await user.type(
      screen.getByPlaceholderText('Enter username or phone number'),
      'admin'
    )
    await user.type(
      screen.getByPlaceholderText('Enter your password'),
      'password123'
    )
    await user.click(screen.getByRole('button', { name: 'Sign In' }))

    const button = screen.getByRole('button', { name: 'Signing in...' })

    expect(button).toBeDisabled()

    resolveLogin({ role: 'ADMIN' })

    await waitFor(() => {
      expect(screen.getByText('Admin Dashboard')).toBeInTheDocument()
    })
  })
})
