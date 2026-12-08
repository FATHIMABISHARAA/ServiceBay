
import { useState } from 'react'
import { Navigate, useNavigate } from 'react-router-dom'
import { Wrench, Lock, User } from 'lucide-react'

import { useAuth } from '../context/AuthContext'

export default function Login() {
  const { user, login } = useAuth()
  const navigate = useNavigate()

  const [identifier, setIdentifier] = useState('')  
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [submitting, setSubmitting] = useState(false)

  if (user) {
    return <Navigate to="/dashboard" replace />
  }

  async function handleSubmit(event) {
    event.preventDefault()

    setError('')
    setSubmitting(true)

    try {
      const loggedInUser = await login(identifier, password)
      if (loggedInUser.role === 'ADMIN') {
        navigate('/admin', { replace: true })
      } else if (loggedInUser.role === 'ADVISOR') {
        navigate('/advisor', { replace: true })
      } else if (loggedInUser.role === 'TECHNICIAN') {
        navigate('/technician', { replace: true })
      } else {
        setError('Your account does not have a valid role.')
      }
    } catch (err) {
      setError(
        err.response?.data?.message ||
        'Login failed. Check your username and password.'
      )
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="flex min-h-screen items-center justify-center bg-slate-100 px-4">

      <div className="w-full max-w-md rounded-2xl bg-white p-8 shadow-xl">

        <div className="mb-8 text-center">

          <div className="mx-auto mb-4 flex h-16 w-16 items-center justify-center rounded-2xl bg-blue-600 text-white">
            <Wrench size={32} />
          </div>

          <h1 className="text-3xl font-bold text-slate-900">
            ServiceBay
          </h1>

          <p className="mt-2 text-sm text-slate-500">
            Workshop Management System
          </p>

        </div>

        <h2 className="mb-6 text-xl font-semibold text-slate-800">
          Staff Login
        </h2>

        {error && (
          <div className="mb-4 rounded-lg bg-red-50 p-3 text-sm text-red-700">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit}>

          <label className="mb-2 block text-sm font-medium text-slate-700">
            Username or Phone Number
          </label>

          <div className="mb-5 flex items-center rounded-lg border border-slate-300 px-3 focus-within:border-blue-600">
            <User size={18} className="text-slate-400" />

            <input
              type="text"
              value={identifier}
              onChange={(event) => setIdentifier(event.target.value)}
              placeholder="Enter username or phone number"
              autoComplete="username"
              required
              className="w-full bg-transparent px-3 py-3 outline-none"
            />
          </div>

          <label className="mb-2 block text-sm font-medium text-slate-700">
            Password
          </label>

          <div className="mb-6 flex items-center rounded-lg border border-slate-300 px-3 focus-within:border-blue-600">
            <Lock size={18} className="text-slate-400" />

            <input
              type="password"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              placeholder="Enter your password"
              autoComplete="current-password"
              required
              className="w-full bg-transparent px-3 py-3 outline-none"
            />
          </div>

          <button
            type="submit"
            disabled={submitting}
            className="w-full rounded-lg bg-blue-600 py-3 font-semibold text-white transition hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-60"
          >
            {submitting ? 'Signing in...' : 'Sign In'}
          </button>

        </form>

        <p className="mt-6 text-center text-xs text-slate-400">
          Authorized ServiceBay staff only
        </p>

      </div>

    </div>
  )
}
