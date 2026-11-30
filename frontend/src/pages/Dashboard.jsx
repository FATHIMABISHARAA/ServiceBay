
import { LogOut, Wrench } from 'lucide-react'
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
      </main>
    </div>
  )
}
