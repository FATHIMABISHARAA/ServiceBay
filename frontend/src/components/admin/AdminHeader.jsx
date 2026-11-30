
import { Bell, UserCircle, LogOut } from 'lucide-react'
import { useAuth } from '../../context/AuthContext'
import { useNavigate } from 'react-router-dom'

export default function AdminHeader() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  async function handleLogout() {
    await logout()
    navigate('/login', { replace: true })
  }

  return (
    <header className="flex h-16 items-center justify-between border-b border-slate-200 bg-white px-8">

      <div>
        <h2 className="text-lg font-semibold text-slate-800">
          Administration
        </h2>
      </div>

      <div className="flex items-center gap-5">

        <button
          type="button"
          className="rounded-full p-2 text-slate-500 hover:bg-slate-100"
          aria-label="Notifications"
        >
          <Bell size={20} />
        </button>

        <div className="flex items-center gap-2">
          <UserCircle size={27} className="text-slate-500" />

          <div>
            <p className="text-sm font-semibold text-slate-800">
              {user?.first_name || user?.username}
            </p>

            <p className="text-xs text-slate-500">
              Administrator
            </p>
          </div>
        </div>

        <button
          type="button"
          onClick={handleLogout}
          className="flex items-center gap-2 rounded-lg bg-red-600 px-4 py-2 text-sm font-medium text-white transition hover:bg-red-700"
        >
          <LogOut size={17} />
          Logout
        </button>

      </div>
    </header>
  )
}
