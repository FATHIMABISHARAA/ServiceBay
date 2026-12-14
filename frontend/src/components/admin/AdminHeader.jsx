
import { Menu, UserCircle, LogOut } from 'lucide-react'
import { useAuth } from '../../context/useAuth'
import { useNavigate } from 'react-router-dom'

export default function AdminHeader({ onMenuClick }) {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  async function handleLogout() {
    await logout()
    navigate('/login', { replace: true })
  }

  return (
    <header className="sticky top-0 z-30 flex min-h-16 items-center justify-between gap-3 border-b border-slate-200 bg-white px-4 sm:px-6 lg:px-8">
      <div className="flex min-w-0 items-center gap-3">
        <button
          type="button"
          onClick={onMenuClick}
          aria-label="Open navigation menu"
          className="rounded-lg p-2 text-slate-600 hover:bg-slate-100 md:hidden"
        >
          <Menu size={22} />
        </button>

        <div className="min-w-0">
          <h2 className="truncate text-base font-semibold text-slate-800 sm:text-lg">
            Administration
          </h2>
          <p className="hidden text-xs text-slate-500 sm:block">
            Workshop management
          </p>
        </div>
      </div>

      <div className="flex shrink-0 items-center gap-2 sm:gap-4">
        <div className="hidden items-center gap-2 sm:flex">
          <UserCircle size={27} className="text-slate-500" />

          <div className="max-w-36">
            <p className="truncate text-sm font-semibold text-slate-800">
              {user?.first_name || user?.username || 'Administrator'}
            </p>
            <p className="text-xs text-slate-500">Administrator</p>
          </div>
        </div>

        <button
          type="button"
          onClick={handleLogout}
          className="flex min-h-10 items-center gap-2 rounded-lg bg-red-600 px-3 py-2 text-sm font-medium text-white transition hover:bg-red-700 sm:px-4"
        >
          <LogOut size={17} />
          <span className="hidden sm:inline">Logout</span>
        </button>
      </div>
    </header>
  )
}
