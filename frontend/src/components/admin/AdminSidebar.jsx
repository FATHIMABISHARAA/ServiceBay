
import { NavLink } from 'react-router-dom'
import {
  LayoutDashboard,
  Users,
  ShieldCheck,
  Settings,
  ClipboardList,
  Wrench,
  Tags,
  Package,
  CarFront,
  MessageSquare,
  Car,
  X,
} from 'lucide-react'

const menuItems = [
  { label: 'Dashboard', icon: LayoutDashboard, path: '/admin', end: true },
  { label: 'Staff Management', icon: Users, path: '/admin/staff' },
  { label: 'Customer Management', icon: Users, path: '/admin/customers' },
  { label: 'Roles & Permissions', icon: ShieldCheck, path: '/admin/permissions' },
  { label: 'Workshop Settings', icon: Settings, path: '/admin/settings' },
  { label: 'Service Categories', icon: Tags, path: '/admin/service-categories' },
  { label: 'Service Items', icon: Wrench, path: '/admin/service-items' },
  { label: 'Parts', icon: Package, path: '/admin/parts' },
  { label: 'Service Part Kits', icon: Package, path: '/admin/service-part-kits' },
  { label: 'Service Packages', icon: Package, path: '/admin/service-packages' },
  { label: 'Vehicle Makes & Models', icon: CarFront, path: '/admin/vehicle-makes-models' },
  { label: 'Vehicle Management', icon: Car, path: '/admin/vehicles' },
  { label: 'Complaint Management', icon: MessageSquare, path: '/admin/complaints' },
  { label: 'Audit Logs', icon: ClipboardList, path: '/admin/audit-logs' },
  { label: 'Vehicle Receiving', icon: ClipboardList, path: '/advisor/vehicle-receiving' },
]

export default function AdminSidebar({ isOpen = false, onClose }) {
  return (
    <aside
      className={`
        fixed inset-y-0 left-0 z-50 flex w-72 max-w-[85vw]
        flex-col bg-slate-900 text-white shadow-xl
        transition-transform duration-300 ease-in-out
        md:w-64 md:translate-x-0 md:shadow-none
        ${isOpen ? 'translate-x-0' : '-translate-x-full'}
      `}
    >
      <div className="flex shrink-0 items-center justify-between border-b border-slate-700 px-5 py-5">
        <div className="flex items-center gap-3">
          <div className="rounded-lg bg-blue-600 p-2">
            <Wrench size={22} />
          </div>

          <div>
            <h1 className="text-xl font-bold">ServiceBay</h1>
            <p className="text-xs text-slate-400">Admin Panel</p>
          </div>
        </div>

        <button
          type="button"
          onClick={onClose}
          aria-label="Close navigation menu"
          className="rounded-lg p-2 text-slate-400 hover:bg-slate-800 hover:text-white md:hidden"
        >
          <X size={21} />
        </button>
      </div>

      <nav className="min-h-0 flex-1 space-y-1 overflow-y-auto px-3 py-5">
        <p className="mb-3 px-3 text-xs font-semibold uppercase tracking-wider text-slate-500">
          Main Menu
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
                `flex min-h-11 items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition ${
                  isActive
                    ? 'bg-blue-600 text-white shadow-sm'
                    : 'text-slate-300 hover:bg-slate-800 hover:text-white'
                }`
              }
            >
              <Icon size={19} className="shrink-0" />
              <span>{item.label}</span>
            </NavLink>
          )
        })}
      </nav>

      <div className="shrink-0 border-t border-slate-700 px-5 py-4">
        <p className="text-xs text-slate-400">
          ServiceBay Workshop Management
        </p>
        <p className="mt-1 text-xs text-slate-500">
          Admin access
        </p>
      </div>
    </aside>
  )
}
