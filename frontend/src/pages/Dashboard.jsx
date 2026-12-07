
import {
  LogOut,
  Wrench,
  ClipboardList,
  FileText,
} from 'lucide-react'
import { Link } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

export default function Dashboard({ title, description }) {
  const { user, logout } = useAuth()

  async function handleLogout() {
    await logout()
  }

  return (
    <div className="min-h-screen bg-slate-100">
      <header className="flex items-center justify-between bg-white px-8 py-5 shadow-sm">
        <div className="flex items-center gap-3">
          <div className="rounded-lg bg-blue-600 p-2 text-white">
            <Wrench size={22} />
          </div>
          <h1 className="text-xl font-bold text-slate-900">
            ServiceBay
          </h1>
        </div>

        <div className="flex items-center gap-4">
          <span className="text-sm font-medium text-slate-600">
            {user?.username}
          </span>

          <button
            onClick={handleLogout}
            className="flex items-center gap-2 rounded-lg bg-red-600 px-4 py-2 text-sm text-white hover:bg-red-700"
          >
            <LogOut size={17} />
            Logout
          </button>
        </div>
      </header>

      <main className="p-8">
        <p className="mb-2 text-sm font-semibold text-blue-600">
          {user?.role}
        </p>

        <h2 className="text-2xl font-bold text-slate-900">
          {title}
        </h2>

        <p className="mt-2 text-slate-600">
          {description}
        </p>

        {['ADMIN', 'ADVISOR'].includes(user?.role) && (
          <div className="mt-8 flex flex-wrap gap-5">
            <Link
              to="/advisor/job-cards"
              className="inline-flex items-center gap-3 rounded-xl bg-white p-5 shadow-sm transition hover:shadow-md"
            >
              <div className="rounded-lg bg-blue-100 p-3 text-blue-700">
                <ClipboardList size={24} />
              </div>

              <div>
                <h3 className="font-semibold text-slate-900">
                  Vehicle Receiving
                </h3>
                <p className="mt-1 text-sm text-slate-500">
                  Create and manage vehicle job cards.
                </p>
              </div>
            </Link>

            <Link
              to="/advisor/estimates"
              className="inline-flex items-center gap-3 rounded-xl bg-white p-5 shadow-sm transition hover:shadow-md"
            >
              <div className="rounded-lg bg-green-100 p-3 text-green-700">
                <FileText size={24} />
              </div>

              <div>
                <h3 className="font-semibold text-slate-900">
                  Estimate Management
                </h3>
                <p className="mt-1 text-sm text-slate-500">
                  View, manage and send customer estimates.
                </p>
              </div>
            </Link>
          </div>
        )}
      </main>
    </div>
  )
}
