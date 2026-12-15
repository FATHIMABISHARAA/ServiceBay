
import { useCallback, useEffect, useState } from 'react'
import {
  Users,
  ShieldCheck,
  ClipboardList,
  Settings,
  UserCheck,
  Wrench,
  RefreshCw,
  AlertCircle,
  ArrowRight,
  CarFront,
  FileText,
  UserRound,
  Package,
  MessageSquare,
} from 'lucide-react'
import { Link } from 'react-router-dom'
import { useAuth } from '../../context/useAuth'
import api from '../../api/axios'

const statCards = [
  {
    title: 'Total Staff',
    valueKey: 'staff',
    subtitle: 'Registered workshop staff',
    icon: Users,
    color: 'bg-blue-50 text-blue-700',
  },
  {
    title: 'Active Staff',
    valueKey: 'active',
    subtitle: 'Currently active accounts',
    icon: UserCheck,
    color: 'bg-green-50 text-green-700',
  },
  {
    title: 'Total Job Cards',
    valueKey: 'jobs',
    subtitle: 'Workshop job records',
    icon: Wrench,
    color: 'bg-purple-50 text-purple-700',
  },
  {
    title: 'Customers',
    valueKey: 'customers',
    subtitle: 'Registered customers',
    icon: UserRound,
    color: 'bg-cyan-50 text-cyan-700',
  },
  {
    title: 'Registered Vehicles',
    valueKey: 'vehicles',
    subtitle: 'Customer vehicles',
    icon: CarFront,
    color: 'bg-orange-50 text-orange-700',
  },
  {
    title: 'Audit Records',
    valueKey: 'audit',
    subtitle: 'Recorded system activities',
    icon: ClipboardList,
    color: 'bg-amber-50 text-amber-700',
  },
]

const quickLinks = [
  {
    title: 'Staff Management',
    description: 'Create staff accounts and manage their active status.',
    path: '/admin/staff',
    icon: Users,
    color: 'text-blue-600 bg-blue-50',
  },
  {
    title: 'Roles & Permissions',
    description: 'Review access responsibilities for each staff role.',
    path: '/admin/permissions',
    icon: ShieldCheck,
    color: 'text-green-600 bg-green-50',
  },
  {
    title: 'Workshop Settings',
    description: 'Configure workshop details and preferences.',
    path: '/admin/settings',
    icon: Settings,
    color: 'text-purple-600 bg-purple-50',
  },
  {
    title: 'Customer Management',
    description: 'View and manage registered customers.',
    path: '/admin/customers',
    icon: UserRound,
    color: 'text-cyan-600 bg-cyan-50',
  },
  {
    title: 'Vehicle Management',
    description: 'Manage registered customer vehicles.',
    path: '/admin/vehicles',
    icon: CarFront,
    color: 'text-orange-600 bg-orange-50',
  },
  {
    title: 'Service Catalogue',
    description: 'Manage service categories and service items.',
    path: '/admin/service-items',
    icon: Wrench,
    color: 'text-indigo-600 bg-indigo-50',
  },
  {
    title: 'Parts Management',
    description: 'Manage workshop parts and pricing.',
    path: '/admin/parts',
    icon: Package,
    color: 'text-emerald-600 bg-emerald-50',
  },
  {
    title: 'Complaint Management',
    description: 'Configure customer complaints and mappings.',
    path: '/admin/complaints',
    icon: MessageSquare,
    color: 'text-pink-600 bg-pink-50',
  },
  {
    title: 'Service Packages',
    description: 'Configure workshop service packages.',
    path: '/admin/service-packages',
    icon: FileText,
    color: 'text-violet-600 bg-violet-50',
  },
  {
    title: 'Audit Logs',
    description: 'Review recorded administrative activities.',
    path: '/admin/audit-logs',
    icon: ClipboardList,
    color: 'text-amber-600 bg-amber-50',
  },
]

function getList(data) {
  if (Array.isArray(data)) return data
  if (Array.isArray(data?.results)) return data.results
  return []
}

export default function AdminDashboard() {
  const { user } = useAuth()

  const [stats, setStats] = useState({
    staff: null,
    active: null,
    jobs: null,
    customers: null,
    vehicles: null,
    audit: null,
  })

  const [loading, setLoading] = useState(true)
  const [refreshing, setRefreshing] = useState(false)
  const [error, setError] = useState('')

  const loadDashboard = useCallback(async (isRefresh = false) => {
    if (isRefresh) {
      setRefreshing(true)
    } else {
      setLoading(true)
    }

    setError('')

    const results = await Promise.allSettled([
      api.get('/auth/staff/'),
      api.get('/workshop/job-cards/'),
      api.get('/workshop/customers/'),
      api.get('/workshop/vehicles/'),
      api.get('/workshop/audit-logs/'),
    ])

    const [
      staffResult,
      jobsResult,
      customersResult,
      vehiclesResult,
      auditResult,
    ] = results

    const nextStats = {
      staff: null,
      active: null,
      jobs: null,
      customers: null,
      vehicles: null,
      audit: null,
    }

    const errors = []

    if (staffResult.status === 'fulfilled') {
      const staff = getList(staffResult.value.data)
      nextStats.staff = staff.length
      nextStats.active = staff.filter(person => person.is_active).length
    } else {
      errors.push('staff')
    }

    if (jobsResult.status === 'fulfilled') {
      nextStats.jobs = getList(jobsResult.value.data).length
    } else {
      errors.push('job cards')
    }

    if (customersResult.status === 'fulfilled') {
      nextStats.customers = getList(customersResult.value.data).length
    } else {
      errors.push('customers')
    }

    if (vehiclesResult.status === 'fulfilled') {
      nextStats.vehicles = getList(vehiclesResult.value.data).length
    } else {
      errors.push('vehicles')
    }

    if (auditResult.status === 'fulfilled') {
      nextStats.audit = getList(auditResult.value.data).length
    } else {
      errors.push('audit records')
    }

    setStats(nextStats)

    if (errors.length > 0) {
      setError(
        `Unable to load ${errors.join(', ')}. Other available statistics are still displayed.`
      )
    }

    setLoading(false)
    setRefreshing(false)
  }, [])

  useEffect(() => {
    const timer = setTimeout(() => {
      loadDashboard()
    }, 0)

    return () => clearTimeout(timer)
  }, [loadDashboard])

  const displayValue = key => {
    if (stats[key] === null) {
      return loading ? '...' : '—'
    }

    return stats[key].toLocaleString('en-IN')
  }

  return (
    <div className="mx-auto w-full max-w-7xl space-y-6 sm:space-y-8">

      {/* Welcome and refresh */}
      <section className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div className="min-w-0">
          <p className="text-sm font-semibold tracking-wide text-blue-600">
            SERVICEBAY ADMINISTRATION
          </p>

          <h1 className="mt-1 break-words text-2xl font-bold text-slate-900 sm:text-3xl">
            Welcome, {user?.first_name || user?.username || 'Administrator'}
          </h1>

          <p className="mt-2 text-sm text-slate-500">
            Monitor your workshop system and manage its configuration.
          </p>
        </div>

        <button
          type="button"
          onClick={() => loadDashboard(true)}
          disabled={loading || refreshing}
          className="inline-flex min-h-11 w-full items-center justify-center gap-2 rounded-xl border border-slate-200 bg-white px-4 py-2 text-sm font-semibold text-slate-700 shadow-sm transition hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-50 sm:w-auto"
        >
          <RefreshCw
            size={16}
            className={refreshing ? 'animate-spin' : ''}
          />
          {refreshing ? 'Refreshing...' : 'Refresh'}
        </button>
      </section>

      {/* Error message */}
      {error && (
        <div
          role="alert"
          className="flex flex-col gap-3 rounded-xl border border-amber-200 bg-amber-50 p-4 text-sm text-amber-800 sm:flex-row sm:items-center"
        >
          <div className="flex min-w-0 items-start gap-3">
            <AlertCircle size={19} className="mt-0.5 shrink-0" />
            <p>{error}</p>
          </div>

          <button
            type="button"
            onClick={() => loadDashboard(true)}
            disabled={refreshing}
            className="min-h-10 shrink-0 rounded-lg border border-amber-200 bg-white px-3 font-semibold hover:bg-amber-100 disabled:opacity-50"
          >
            Retry
          </button>
        </div>
      )}

      {/* Statistics */}
      <section>
        <div className="mb-4">
          <h2 className="text-lg font-bold text-slate-800">
            Workshop Overview
          </h2>

          <p className="mt-1 text-sm text-slate-500">
            Current records available in the system.
          </p>
        </div>

        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-3">
          {statCards.map(card => {
            const Icon = card.icon

            return (
              <div
                key={card.valueKey}
                className="min-w-0 rounded-2xl border border-slate-200 bg-white p-4 shadow-sm transition hover:shadow-md sm:p-5"
              >
                <div className="flex items-start justify-between gap-3">
                  <div className="min-w-0">
                    <p className="text-sm font-medium text-slate-500">
                      {card.title}
                    </p>

                    <p className="mt-3 break-words text-2xl font-bold tabular-nums text-slate-900 sm:text-3xl">
                      {displayValue(card.valueKey)}
                    </p>

                    <p className="mt-1 text-xs text-slate-500">
                      {card.subtitle}
                    </p>
                  </div>

                  <div className={`shrink-0 rounded-xl p-3 ${card.color}`}>
                    <Icon size={22} />
                  </div>
                </div>
              </div>
            )
          })}
        </div>
      </section>

      {/* Administration information */}
      <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm sm:p-6">
        <div className="flex items-start gap-4">
          <div className="shrink-0 rounded-xl bg-blue-50 p-3 text-blue-600">
            <ShieldCheck size={24} />
          </div>

          <div className="min-w-0">
            <h2 className="text-lg font-bold text-slate-800">
              Administration
            </h2>

            <p className="mt-2 max-w-3xl text-sm leading-6 text-slate-600">
              Manage staff access, workshop information, service catalogues,
              customer records, vehicle records and pricing from one place.
              Use the sections below to access common administrative tasks.
            </p>
          </div>
        </div>
      </section>

      {/* Quick access */}
      <section>
        <div className="mb-4">
          <h2 className="text-lg font-bold text-slate-800">
            Quick Access
          </h2>

          <p className="mt-1 text-sm text-slate-500">
            Open an administration section.
          </p>
        </div>

        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-3">
          {quickLinks.map(item => {
            const Icon = item.icon

            return (
              <Link
                key={item.path}
                to={item.path}
                className="group flex min-h-28 min-w-0 items-start gap-4 rounded-2xl border border-slate-200 bg-white p-4 shadow-sm transition hover:-translate-y-0.5 hover:border-blue-200 hover:shadow-md focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 sm:p-5"
              >
                <div className={`shrink-0 rounded-xl p-3 ${item.color}`}>
                  <Icon size={22} />
                </div>

                <div className="min-w-0 flex-1">
                  <h3 className="font-semibold text-slate-800">
                    {item.title}
                  </h3>

                  <p className="mt-1 text-sm leading-5 text-slate-500">
                    {item.description}
                  </p>
                </div>

                <ArrowRight
                  size={18}
                  className="mt-1 shrink-0 text-slate-400 transition group-hover:translate-x-1 group-hover:text-blue-600"
                />
              </Link>
            )
          })}
        </div>
      </section>
    </div>
  )
}
