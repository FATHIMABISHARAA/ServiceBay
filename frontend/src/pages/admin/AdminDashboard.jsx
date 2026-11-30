
import { useEffect, useState } from 'react'
import {
  Users,
  ShieldCheck,
  ClipboardList,
  Settings,
  UserCheck,
  Wrench,
} from 'lucide-react'
import api from '../../api/axios'

const statCards = [
  {
    title: 'Total Staff',
    valueKey: 'staff',
    icon: Users,
    color: 'bg-blue-100 text-blue-700',
  },
  {
    title: 'Active Staff',
    valueKey: 'active',
    icon: UserCheck,
    color: 'bg-green-100 text-green-700',
  },
  {
    title: 'Total Jobs',
    valueKey: 'jobs',
    icon: Wrench,
    color: 'bg-purple-100 text-purple-700',
  },
  {
    title: 'Audit Records',
    valueKey: 'audit',
    icon: ClipboardList,
    color: 'bg-orange-100 text-orange-700',
  },
]

export default function AdminDashboard() {
  const [staff, setStaff] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    async function loadStaff() {
      try {
        const response = await api.get('/auth/staff/')
        const data = Array.isArray(response.data)
          ? response.data
          : response.data.results || []

        setStaff(data)
      } catch {
        setError('Unable to load staff information.')
      } finally {
        setLoading(false)
      }
    }

    loadStaff()
  }, [])

  const activeStaff = staff.filter((person) => person.is_active).length

  const stats = {
    staff: loading ? '...' : error ? '—' : staff.length,
    active: loading ? '...' : error ? '—' : activeStaff,
    jobs: 'Not available',
    audit: 'Not available',
  }

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-bold text-slate-800">
          Admin Dashboard
        </h1>
        <p className="mt-1 text-sm text-slate-500">
          Overview of your ServiceBay workshop system.
        </p>
      </div>

      {error && (
        <div className="rounded-lg bg-red-50 p-4 text-sm text-red-700">
          {error}
        </div>
      )}

      <div className="grid gap-5 sm:grid-cols-2 xl:grid-cols-4">
        {statCards.map((card) => {
          const Icon = card.icon

          return (
            <div
              key={card.title}
              className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm"
            >
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-slate-500">{card.title}</p>
                  <p className="mt-3 text-2xl font-bold text-slate-800">
                    {stats[card.valueKey]}
                  </p>
                </div>

                <div className={`rounded-lg p-3 ${card.color}`}>
                  <Icon size={22} />
                </div>
              </div>
            </div>
          )
        })}
      </div>

      <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <h2 className="text-lg font-semibold text-slate-800">
          Welcome to ServiceBay
        </h2>
        <p className="mt-2 text-sm leading-6 text-slate-600">
          Manage your workshop staff, review role access and configure
          workshop information from the Admin Panel.
        </p>
      </section>

      <section className="grid gap-5 md:grid-cols-3">
        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <Users className="mb-3 text-blue-600" size={24} />
          <h3 className="font-semibold text-slate-800">Staff Management</h3>
          <p className="mt-2 text-sm text-slate-500">
            Create staff accounts and manage their active status.
          </p>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <ShieldCheck className="mb-3 text-green-600" size={24} />
          <h3 className="font-semibold text-slate-800">Roles & Permissions</h3>
          <p className="mt-2 text-sm text-slate-500">
            Review the access responsibilities of each staff role.
          </p>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <Settings className="mb-3 text-purple-600" size={24} />
          <h3 className="font-semibold text-slate-800">Workshop Settings</h3>
          <p className="mt-2 text-sm text-slate-500">
            Review the workshop configuration areas.
          </p>
        </div>
      </section>
    </div>
  )
}
