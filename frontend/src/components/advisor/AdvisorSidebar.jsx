import { NavLink } from 'react-router-dom'
import {
  LayoutDashboard,
  ClipboardList,
  PlusCircle,
  FileText,
  Wrench,
  X,
} from 'lucide-react'

const menuItems = [
  {
    label: 'Dashboard',
    icon: LayoutDashboard,
    path: '/advisor',
    end: true,
  },
  {
    label: 'Vehicle Receiving',
    icon: PlusCircle,
    path: '/advisor/vehicle-receiving',
  },
  {
    label: 'Job Card List',
    icon: ClipboardList,
    path: '/advisor/job-cards',
  },
  {
    label: 'Estimates',
    icon: FileText,
    path: '/advisor/estimates',
  },
]

export default function AdvisorSidebar({ isOpen = false, onClose }) {
  return (
    <aside
      className={`fixed inset-y-0 left-0 z-50 flex w-72 max-w-[85vw] flex-col bg-slate-900 text-white transition-transform duration-300 md:w-64 md:translate-x-0 ${
        isOpen ? 'translate-x-0' : '-translate-x-full'
      }`}
    >
      <div className="flex h-20 items-center justify-between border-b border-slate-700 px-5">
        <div className="flex items-center gap-3">
          <div className="rounded-xl bg-blue-600 p-2">
            <Wrench size={22} />
          </div>
          <div>
            <h1 className="text-lg font-bold tracking-wide">ServiceBay</h1>
            <p className="text-xs text-slate-400">Advisor Panel</p>
          </div>
        </div>

        <button
          type="button"
          onClick={onClose}
          aria-label="Close navigation menu"
          className="rounded-lg p-2 text-slate-400 hover:bg-slate-800 hover:text-white md:hidden"
        >
          <X size={20} />
        </button>
      </div>

      <nav className="flex-1 space-y-2 overflow-y-auto px-3 py-5">
        <p className="px-3 pb-2 text-xs font-semibold uppercase tracking-wider text-slate-500">
          Workspace
        </p>

        {menuItems.map((item) => {
          const Icon = item.icon

          return (
            <NavLink
              key={item.path}
              to={item.path}
              end={item.end}
              onClick={onClose}
              className={({ isActive }) =>
                `flex items-center gap-3 rounded-lg px-3 py-3 text-sm font-medium transition ${
                  isActive
                    ? 'bg-blue-600 text-white shadow-lg shadow-blue-950/30'
                    : 'text-slate-300 hover:bg-slate-800 hover:text-white'
                }`
              }
            >
              <Icon size={19} />
              <span>{item.label}</span>
            </NavLink>
          )
        })}
      </nav>

      <div className="border-t border-slate-700 px-5 py-4">
        <p className="text-sm font-medium text-slate-300">
          ServiceBay Workshop
        </p>
        <p className="mt-1 text-xs text-slate-500">
          Service Advisor Access
        </p>
      </div>
    </aside>
  )
}
