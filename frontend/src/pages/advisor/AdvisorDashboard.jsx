
import { useCallback, useEffect, useMemo, useState } from 'react'
import {
  Activity,
  AlertCircle,
  ClipboardList,
  Clock3,
  FileText,
  RefreshCw,
  Search,
  ShieldCheck,
  Wrench,
  ArrowRight,
  CheckCircle2,
} from 'lucide-react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../../context/useAuth'
import api from '../../api/axios'

const ACTIVE_STATUSES = ['RECEIVED', 'WORKSHEET', 'ESTIMATE', 'APPROVED']

const statusStyles = {
  RECEIVED: 'bg-blue-50 text-blue-700',
  WORKSHEET: 'bg-amber-50 text-amber-700',
  ESTIMATE: 'bg-violet-50 text-violet-700',
  APPROVED: 'bg-emerald-50 text-emerald-700',
  COMPLETED: 'bg-slate-100 text-slate-600',
  CANCELLED: 'bg-red-50 text-red-700',
}

function formatDate(value) {
  if (!value) return '—'

  const date = new Date(value)

  if (Number.isNaN(date.getTime())) return '—'

  return date.toLocaleDateString('en-IN', {
    day: '2-digit',
    month: 'short',
    year: 'numeric',
  })
}

function formatCurrency(value) {
  const amount = Number(value || 0)

  return new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR',
    maximumFractionDigits: 2,
  }).format(amount)
}

function getList(data) {
  if (Array.isArray(data)) return data
  if (Array.isArray(data?.results)) return data.results
  return []
}

function StatCard({ title, value, subtitle, icon: Icon, color }) {
  return (
    <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm sm:p-5">
      <div className="flex items-start justify-between gap-3">
        <div className="min-w-0">
          <p className="text-sm font-medium text-slate-500">{title}</p>
          <p className="mt-2 break-words text-2xl font-bold text-slate-900 sm:text-3xl">
            {value}
          </p>
          <p className="mt-1 text-xs text-slate-500">{subtitle}</p>
        </div>

        <div className={`shrink-0 rounded-xl p-3 ${color}`}>
          <Icon size={21} />
        </div>
      </div>
    </div>
  )
}

export default function AdvisorDashboard() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  const [jobs, setJobs] = useState([])
  const [estimates, setEstimates] = useState([])
  const [loading, setLoading] = useState(true)
  const [refreshing, setRefreshing] = useState(false)
  const [error, setError] = useState('')
  const [search, setSearch] = useState('')

  const loadDashboard = useCallback(async (showRefresh = false) => {
    if (showRefresh) {
      setRefreshing(true)
    } else {
      setLoading(true)
    }

    setError('')

    try {
      const [jobsResult, estimatesResult] = await Promise.all([
        api.get('/workshop/job-cards/'),
        api.get('/workshop/estimates/'),
      ])

      setJobs(getList(jobsResult.data))
      setEstimates(getList(estimatesResult.data))
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Unable to load dashboard information. Please try again.'
      )
    } finally {
      setLoading(false)
      setRefreshing(false)
    }
  }, [])

  useEffect(() => {
    const timer = setTimeout(() => {
      loadDashboard()
    }, 0)

    return () => clearTimeout(timer)
  }, [loadDashboard])

  const activeJobs = useMemo(
    () => jobs.filter(job => ACTIVE_STATUSES.includes(job.status)),
    [jobs]
  )

  const consentJobs = useMemo(
    () => activeJobs.filter(job => Number(job.pending_count) > 0),
    [activeJobs]
  )

  const pendingConsentValue = useMemo(
    () =>
      consentJobs.reduce(
        (total, job) => total + Number(job.pending_total || 0),
        0
      ),
    [consentJobs]
  )

  const pendingApprovalJobs = useMemo(
    () =>
      [...consentJobs].sort(
        (a, b) =>
          new Date(b.received_at || 0) -
          new Date(a.received_at || 0)
      ),
    [consentJobs]
  )

  const filteredJobs = useMemo(() => {
    const query = search.trim().toLowerCase()

    return [...jobs]
      .sort(
        (a, b) =>
          new Date(b.received_at || 0) -
          new Date(a.received_at || 0)
      )
      .filter(job => {
        if (!query) return true

        return [
          job.job_card_number,
          job.customer_name,
          job.vehicle_registration,
          job.vehicle_model_name,
        ].some(value =>
          String(value || '').toLowerCase().includes(query)
        )
      })
      .slice(0, 8)
  }, [jobs, search])

  const handleLogout = async () => {
    await logout()
    navigate('/login')
  }

  return (
    <div className="min-h-screen bg-slate-50">
      {/* Header */}
      <header className="sticky top-0 z-20 border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-7xl items-center justify-between gap-3 px-4 py-3 sm:px-6 lg:px-8">
          <div className="flex min-w-0 items-center gap-3">
            <div className="shrink-0 rounded-xl bg-blue-600 p-2 text-white">
              <Wrench size={22} />
            </div>

            <div className="min-w-0">
              <h1 className="truncate text-lg font-bold text-slate-900">
                ServiceBay
              </h1>
              <p className="text-xs text-slate-500">
                Service Advisor
              </p>
            </div>
          </div>

          <div className="flex shrink-0 items-center gap-2 sm:gap-3">
            <span className="hidden max-w-40 truncate text-sm font-medium text-slate-600 sm:block">
              {user?.first_name || user?.username || 'Advisor'}
            </span>

            <button
              type="button"
              onClick={handleLogout}
              className="min-h-10 rounded-lg border border-slate-200 px-3 py-2 text-sm font-medium text-slate-600 transition hover:bg-slate-50"
            >
              Logout
            </button>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-7xl space-y-6 px-4 py-5 sm:px-6 sm:py-6 lg:px-8">

        {/* Welcome */}
        <section className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
          <div className="min-w-0">
            <p className="text-sm font-semibold tracking-wide text-blue-600">
              WORKSHOP OVERVIEW
            </p>

            <h2 className="mt-1 break-words text-2xl font-bold text-slate-900 sm:text-3xl">
              Welcome, {user?.first_name || 'Advisor'}
            </h2>

            <p className="mt-1 text-sm text-slate-500">
              Manage vehicle receiving, worksheets and customer approvals.
            </p>
          </div>

          <button
            type="button"
            onClick={() => loadDashboard(true)}
            disabled={refreshing || loading}
            className="inline-flex min-h-11 w-full items-center justify-center gap-2 rounded-xl border border-slate-200 bg-white px-4 py-2 text-sm font-semibold text-slate-700 shadow-sm transition hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-50 sm:w-auto"
          >
            <RefreshCw
              size={16}
              className={refreshing ? 'animate-spin' : ''}
            />
            {refreshing ? 'Refreshing...' : 'Refresh'}
          </button>
        </section>

        {/* Error */}
        {error && (
          <div
            role="alert"
            className="flex flex-col gap-3 rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700 sm:flex-row sm:items-center"
          >
            <div className="flex min-w-0 items-start gap-3">
              <AlertCircle size={19} className="mt-0.5 shrink-0" />
              <p>{error}</p>
            </div>

            <button
              type="button"
              onClick={() => loadDashboard()}
              className="min-h-10 shrink-0 rounded-lg border border-red-200 bg-white px-3 font-semibold hover:bg-red-100"
            >
              Try again
            </button>
          </div>
        )}

        {/* Statistics */}
        <section className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
          <StatCard
            title="Active Job Cards"
            value={loading ? '—' : activeJobs.length}
            subtitle="Currently open workshop jobs"
            icon={ClipboardList}
            color="bg-blue-50 text-blue-600"
          />

          <StatCard
            title="Awaiting Consent"
            value={loading ? '—' : consentJobs.length}
            subtitle="Jobs with pending items"
            icon={Clock3}
            color="bg-amber-50 text-amber-600"
          />

          <StatCard
            title="Pending Consent Value"
            value={loading ? '—' : formatCurrency(pendingConsentValue)}
            subtitle="Value awaiting customer approval"
            icon={ShieldCheck}
            color="bg-orange-50 text-orange-600"
          />

          <StatCard
            title="Total Estimates"
            value={loading ? '—' : estimates.length}
            subtitle="Estimate records created"
            icon={FileText}
            color="bg-violet-50 text-violet-600"
          />
        </section>

        {/* Quick Actions */}
        <section className="grid grid-cols-1 gap-4 lg:grid-cols-3">
          <Link
            to="/advisor/job-cards"
            className="group flex min-h-28 items-center justify-between gap-3 rounded-2xl bg-blue-600 p-5 text-white shadow-sm transition hover:bg-blue-700"
          >
            <div className="flex min-w-0 items-center gap-4">
              <div className="shrink-0 rounded-xl bg-white/15 p-3">
                <Wrench size={23} />
              </div>

              <div className="min-w-0">
                <h3 className="font-semibold">Vehicle Receiving</h3>
                <p className="mt-1 text-sm text-blue-100">
                  Create and manage job cards
                </p>
              </div>
            </div>

            <ArrowRight size={20} className="shrink-0 transition group-hover:translate-x-1" />
          </Link>

          <Link
            to="/advisor/estimates"
            className="group flex min-h-28 items-center justify-between gap-3 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm transition hover:border-blue-200 hover:bg-blue-50/40"
          >
            <div className="flex min-w-0 items-center gap-4">
              <div className="shrink-0 rounded-xl bg-violet-50 p-3 text-violet-600">
                <FileText size={23} />
              </div>

              <div className="min-w-0">
                <h3 className="font-semibold text-slate-900">
                  Estimate Management
                </h3>
                <p className="mt-1 text-sm text-slate-500">
                  View and manage estimates
                </p>
              </div>
            </div>

            <ArrowRight size={20} className="shrink-0 text-slate-400 transition group-hover:translate-x-1" />
          </Link>

          <div className="flex min-h-28 items-center gap-4 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
            <div className="shrink-0 rounded-xl bg-emerald-50 p-3 text-emerald-600">
              <Activity size={23} />
            </div>

            <div className="min-w-0">
              <h3 className="font-semibold text-slate-900">
                Workshop Activity
              </h3>
              <p className="mt-1 text-sm text-slate-500">
                {loading ? 'Loading...' : `${jobs.length} job cards recorded`}
              </p>
            </div>
          </div>
        </section>

        {/* Pending Customer Approvals */}
        <section className="overflow-hidden rounded-2xl border border-amber-200 bg-white shadow-sm">
          <div className="flex flex-col gap-2 border-b border-amber-100 bg-amber-50/70 p-4 sm:flex-row sm:items-center sm:justify-between sm:p-5">
            <div>
              <h3 className="text-lg font-bold text-slate-900">
                Pending Customer Approvals
              </h3>
              <p className="mt-1 text-sm text-slate-600">
                Review work and parts awaiting customer consent.
              </p>
            </div>

            <span className="w-fit rounded-full bg-amber-100 px-3 py-1 text-sm font-semibold text-amber-800">
              {loading ? '...' : `${pendingApprovalJobs.length} pending jobs`}
            </span>
          </div>

          {loading ? (
            <div className="p-6 text-center text-sm text-slate-500">
              Loading pending approvals...
            </div>
          ) : pendingApprovalJobs.length === 0 ? (
            <div className="p-7 text-center">
              <CheckCircle2
                size={32}
                className="mx-auto text-emerald-500"
              />

              <p className="mt-2 font-semibold text-slate-800">
                No pending customer approvals
              </p>

              <p className="mt-1 text-sm text-slate-500">
                There are no active job cards awaiting consent.
              </p>
            </div>
          ) : (
            <>
              <div className="divide-y divide-slate-100">
                {pendingApprovalJobs.slice(0, 5).map(job => (
                  <div
                    key={job.id}
                    className="flex flex-col gap-3 p-4 transition hover:bg-amber-50/30 sm:flex-row sm:items-center sm:justify-between sm:px-5"
                  >
                    <div className="min-w-0">
                      <p className="break-words font-semibold text-slate-900">
                        {job.job_card_number}
                      </p>

                      <p className="mt-1 text-sm text-slate-700">
                        {job.customer_name || 'Customer'}
                      </p>

                      <p className="mt-1 break-words text-xs text-slate-500">
                        {job.vehicle_registration || 'Vehicle'}
                        {' · '}
                        {job.pending_count} pending item(s)
                      </p>
                    </div>

                    <div className="flex items-center justify-between gap-3 sm:justify-end">
                      <div className="text-left sm:text-right">
                        <p className="text-xs text-slate-500">
                          Pending value
                        </p>
                        <p className="font-bold text-amber-700">
                          {formatCurrency(job.pending_total)}
                        </p>
                      </div>

                      <Link
                        to={`/advisor/job-cards/${job.id}/worksheet`}
                        className="inline-flex min-h-11 shrink-0 items-center justify-center gap-2 rounded-lg bg-amber-600 px-4 py-2 text-sm font-semibold text-white transition hover:bg-amber-700"
                      >
                        Review
                        <ArrowRight size={15} />
                      </Link>
                    </div>
                  </div>
                ))}
              </div>

              {pendingApprovalJobs.length > 5 && (
                <div className="border-t border-amber-100 p-4 text-center">
                  <Link
                    to="/advisor/job-cards"
                    className="text-sm font-semibold text-blue-600 hover:text-blue-700"
                  >
                    View all {pendingApprovalJobs.length} pending jobs
                  </Link>
                </div>
              )}
            </>
          )}
        </section>

        {/* Recent Job Cards */}
        <section className="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm">
          <div className="flex flex-col gap-3 border-b border-slate-100 p-4 sm:flex-row sm:items-center sm:justify-between sm:p-5">
            <div>
              <h3 className="text-lg font-bold text-slate-900">
                Recent Job Cards
              </h3>

              <p className="mt-1 text-sm text-slate-500">
                Open a job card to continue its worksheet.
              </p>
            </div>

            <div className="relative w-full sm:max-w-xs">
              <Search
                size={17}
                className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400"
              />

              <input
                type="search"
                value={search}
                onChange={event => setSearch(event.target.value)}
                placeholder="Search job, customer or vehicle"
                aria-label="Search job cards"
                className="min-h-11 w-full rounded-xl border border-slate-200 py-2 pl-10 pr-3 text-sm outline-none transition focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
              />
            </div>
          </div>

          {loading ? (
            <div className="p-10 text-center text-sm text-slate-500">
              Loading job cards...
            </div>
          ) : filteredJobs.length === 0 ? (
            <div className="p-10 text-center">
              <ClipboardList
                size={32}
                className="mx-auto text-slate-300"
              />

              <p className="mt-3 font-medium text-slate-700">
                No job cards found
              </p>

              <p className="mt-1 text-sm text-slate-500">
                Create a job card or change your search.
              </p>
            </div>
          ) : (
            <div className="divide-y divide-slate-100">
              {filteredJobs.map(job => (
                <div
                  key={job.id}
                  className="flex flex-col gap-3 p-4 transition hover:bg-slate-50 sm:flex-row sm:items-center sm:justify-between sm:px-5"
                >
                  <div className="min-w-0">
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="break-words font-semibold text-slate-900">
                        {job.job_card_number}
                      </span>

                      <span
                        className={`rounded-full px-2.5 py-1 text-xs font-semibold ${
                          statusStyles[job.status] || 'bg-slate-100 text-slate-600'
                        }`}
                      >
                        {job.status}
                      </span>
                    </div>

                    <p className="mt-1 font-medium text-slate-700">
                      {job.customer_name || 'Customer'}
                    </p>

                    <p className="mt-1 break-words text-sm text-slate-500">
                      {job.vehicle_registration || 'Vehicle'}
                      {' · '}
                      {job.make_name || ''} {job.vehicle_model_name || ''}
                    </p>

                    <p className="mt-1 text-xs text-slate-400">
                      Received: {formatDate(job.received_at)}
                    </p>
                  </div>

                  <div className="flex items-center justify-between gap-3 sm:justify-end">
                    {Number(job.pending_count) > 0 && (
                      <div className="text-left sm:text-right">
                        <p className="text-xs font-semibold text-amber-700">
                          {job.pending_count} pending
                        </p>

                        <p className="text-xs text-slate-500">
                          {formatCurrency(job.pending_total)}
                        </p>
                      </div>
                    )}

                    <Link
                      to={`/advisor/job-cards/${job.id}/worksheet`}
                      className="inline-flex min-h-11 shrink-0 items-center justify-center gap-2 rounded-lg bg-slate-900 px-4 py-2 text-sm font-semibold text-white transition hover:bg-slate-700"
                    >
                      Open
                      <ArrowRight size={15} />
                    </Link>
                  </div>
                </div>
              ))}
            </div>
          )}

          <div className="border-t border-slate-100 p-4 text-center">
            <Link
              to="/advisor/job-cards"
              className="text-sm font-semibold text-blue-600 hover:text-blue-700"
            >
              View all job cards
            </Link>
          </div>
        </section>
      </main>
    </div>
  )
}
