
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
  Car ,
   

  

} from 'lucide-react'

const menuItems = [
  {
    label: 'Dashboard',
    icon: LayoutDashboard,
    path: '/admin',
    end: true,
  },
  {
    label: 'Staff Management',
    icon: Users,
    path: '/admin/staff',
  },
  {
  label: 'Customer Management',
  icon: Users,
  path: '/admin/customers',
  },
  {
    label: 'Roles & Permissions',
    icon: ShieldCheck,
    path: '/admin/permissions',
  },
  {
    label: 'Workshop Settings',
    icon: Settings,
    path: '/admin/settings',
  },
  {
  label: 'Service Categories',
  icon: Tags,
  path: '/admin/service-categories',
  },
  {
  label: 'Service Items',
  icon: Wrench,
  path: '/admin/service-items',
  },
  {
  label: 'Parts',
  icon: Package,
  path: '/admin/parts',
  },
    {
    label: 'Service Part Kits',
    icon: Package,
    path: '/admin/service-part-kits',
  },
  {
  label: 'Service Packages',
  icon: Package,
  path: '/admin/service-packages',
 },

  {
  label: 'Vehicle Makes & Models',
  icon: CarFront,
  path: '/admin/vehicle-makes-models',
  },
  {
  label: 'Vehicle Management',
  icon: Car,
  path: '/admin/vehicles',
},
  {
  label: 'Complaint Management',
  icon: MessageSquare,
  path: '/admin/complaints',
  },
  {
    label: 'Audit Logs',
    icon: ClipboardList,
    path: '/admin/audit-logs',
  },
  {
  label: 'Vehicle Receiving',
  icon: ClipboardList,
  path: '/advisor/job-cards',
},
]

export default function AdminSidebar() {
  return (
    <aside className="flex min-h-screen w-64 shrink-0 flex-col bg-slate-900 text-white">
      <div className="flex items-center gap-3 border-b border-slate-700 px-6 py-6">
        <div className="rounded-lg bg-blue-600 p-2">
          <Wrench size={22} />
        </div>

        <div>
          <h1 className="text-xl font-bold">ServiceBay</h1>
          <p className="text-xs text-slate-400">Admin Panel</p>
        </div>
      </div>

      <nav className="flex-1 space-y-2 px-3 py-6">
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
              className={({ isActive }) =>
                `flex items-center gap-3 rounded-lg px-3 py-3 text-sm font-medium transition ${
                  isActive
                    ? 'bg-blue-600 text-white'
                    : 'text-slate-300 hover:bg-slate-800 hover:text-white'
                }`
              }
            >
              <Icon size={19} />
              {item.label}
            </NavLink>
          )
        })}
      </nav>

      <div className="border-t border-slate-700 px-6 py-4">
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
