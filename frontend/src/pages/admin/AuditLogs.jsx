
import { useEffect, useState } from 'react'
import {
  ClipboardList,
  Search,
  RefreshCw,
  AlertCircle,
  User,
  Calendar,
} from 'lucide-react'

import api from '../../api/axios'

export default function AuditLogs() {
  const [logs, setLogs] = useState([])
  const [search, setSearch] = useState('')
  const [date, setDate] = useState('')
  const [action, setAction] = useState('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const fetchAuditLogs = async () => {
    try {
      setLoading(true)
      setError('')

      const response = await api.get('/workshop/audit-logs/')

      setLogs(
        Array.isArray(response.data)
          ? response.data
          : response.data.results || []
      )
    } catch (err) {
      console.error('Failed to load audit logs:', err)

      setError(
        err.response?.data?.detail ||
        'Unable to load audit logs. Please try again.'
      )
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    let ignore = false

    const loadAuditLogs = async () => {
      try {
        const response = await api.get('/workshop/audit-logs/')

        const data = Array.isArray(response.data)
          ? response.data
          : response.data.results || []

        if (!ignore) {
          setLogs(data)
        }
      } catch (err) {
        console.error('Failed to load audit logs:', err)

        if (!ignore) {
          setError(
            err.response?.data?.detail ||
            'Unable to load audit logs. Please try again.'
          )
        }
      } finally {
        if (!ignore) {
          setLoading(false)
        }
      }
    }

    loadAuditLogs()

    return () => {
      ignore = true
    }
  }, [])


  const filteredLogs = logs.filter((log) => {
    const searchText = search.toLowerCase()

    const matchesSearch =
      log.description?.toLowerCase().includes(searchText) ||
      log.actor_username?.toLowerCase().includes(searchText) ||
      log.action_display?.toLowerCase().includes(searchText) ||
      log.action?.toLowerCase().includes(searchText)

    const logDate = log.created_at
      ? new Date(log.created_at).toLocaleDateString('en-CA')
      : ''

    const matchesDate = !date || logDate === date

    const matchesAction = !action || log.action === action

    return matchesSearch && matchesDate && matchesAction
  })

  const formatDate = (value) => {
    if (!value) return '-'

    return new Date(value).toLocaleString('en-IN', {
      day: '2-digit',
      month: 'short',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    })
  }

  const getActionStyle = (action) => {
    switch (action) {
      case 'STAFF_CREATED':
      case 'STAFF_REACTIVATED':
      case 'LOGIN':
        return 'bg-green-100 text-green-700'

      case 'STAFF_DEACTIVATED':
      case 'LOGOUT':
        return 'bg-red-100 text-red-700'

      case 'STAFF_UPDATED':
      case 'WORKSHOP_SETTINGS_UPDATED':
        return 'bg-blue-100 text-blue-700'

      default:
        return 'bg-slate-100 text-slate-700'
    }
  }

  return (
    <div className="space-y-6">

      {/* Page heading */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-slate-800">
            Audit Logs
          </h1>

          <p className="mt-1 text-sm text-slate-500">
            Review important activities performed by ServiceBay users.
          </p>
        </div>

        <button
          onClick={fetchAuditLogs}
          disabled={loading}
          className="flex items-center gap-2 rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50 disabled:opacity-50"
        >
          <RefreshCw size={16} />
          Refresh
        </button>
      </div>

      {/* Summary */}
      <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
        <p className="text-sm text-slate-500">
          Total audit records
        </p>

        <h2 className="mt-1 text-3xl font-bold text-slate-800">
          {logs.length}
        </h2>
      </div>

      {/* Filters */}
      <div className="grid gap-3 rounded-xl border border-slate-200 bg-white p-4 shadow-sm md:grid-cols-3">

        <div className="relative">
          <Search
            size={18}
            className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400"
          />

          <input
            type="text"
            value={search}
            onChange={(event) => setSearch(event.target.value)}
            placeholder="Search activity or username"
            className="w-full rounded-lg border border-slate-300 py-2.5 pl-10 pr-3 text-sm outline-none focus:border-blue-500"
          />
        </div>

        <input
          type="date"
          value={date}
          onChange={(event) => setDate(event.target.value)}
          className="rounded-lg border border-slate-300 px-3 py-2.5 text-sm outline-none focus:border-blue-500"
        />

        <select
          value={action}
          onChange={(event) => setAction(event.target.value)}
          className="rounded-lg border border-slate-300 px-3 py-2.5 text-sm outline-none focus:border-blue-500"
        >
          <option value="">All activities</option>
          <option value="LOGIN">Login</option>
          <option value="LOGOUT">Logout</option>
          <option value="STAFF_CREATED">Staff Created</option>
          <option value="STAFF_UPDATED">Staff Updated</option>
          <option value="STAFF_DEACTIVATED">Staff Deactivated</option>
          <option value="STAFF_REACTIVATED">Staff Reactivated</option>
          <option value="WORKSHOP_SETTINGS_UPDATED">
            Workshop Settings Updated
          </option>
        </select>
      </div>

      {/* Error */}
      {error && (
        <div className="flex items-center gap-2 rounded-lg border border-red-200 bg-red-50 p-4 text-sm text-red-700">
          <AlertCircle size={18} />
          {error}
        </div>
      )}

      {/* Loading */}
      {loading ? (
        <div className="rounded-xl border border-slate-200 bg-white p-12 text-center">
          <RefreshCw className="mx-auto animate-spin text-blue-600" size={28} />

          <p className="mt-3 text-sm text-slate-500">
            Loading audit records...
          </p>
        </div>
      ) : (
        <div className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">

          {filteredLogs.length === 0 ? (
            <div className="p-12 text-center">
              <ClipboardList
                size={35}
                className="mx-auto text-slate-400"
              />

              <h2 className="mt-3 font-semibold text-slate-800">
                No audit records found
              </h2>

              <p className="mt-2 text-sm text-slate-500">
                Try changing your search or filter settings.
              </p>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm">

                <thead className="bg-slate-50 text-xs uppercase text-slate-500">
                  <tr>
                    <th className="px-5 py-4">Activity</th>
                    <th className="px-5 py-4">Performed By</th>
                    <th className="px-5 py-4">Description</th>
                    <th className="px-5 py-4">Target</th>
                    <th className="px-5 py-4">Date & Time</th>
                  </tr>
                </thead>

                <tbody className="divide-y divide-slate-100">

                  {filteredLogs.map((log) => (
                    <tr key={log.id} className="hover:bg-slate-50">

                      <td className="whitespace-nowrap px-5 py-4">
                        <span
                          className={`rounded-full px-3 py-1 text-xs font-semibold ${getActionStyle(log.action)}`}
                        >
                          {log.action_display || log.action}
                        </span>
                      </td>

                      <td className="whitespace-nowrap px-5 py-4">
                        <div className="flex items-center gap-2">
                          <User size={16} className="text-slate-400" />

                          <span className="font-medium text-slate-700">
                            {log.actor_username || 'Unknown user'}
                          </span>
                        </div>
                      </td>

                      <td className="min-w-56 px-5 py-4 text-slate-600">
                        {log.description}
                      </td>

                      <td className="whitespace-nowrap px-5 py-4 text-slate-600">
                        {log.target_type || '-'}
                        {log.target_id && ` #${log.target_id}`}
                      </td>

                      <td className="whitespace-nowrap px-5 py-4 text-slate-500">
                        <div className="flex items-center gap-2">
                          <Calendar size={15} />

                          {formatDate(log.created_at)}
                        </div>
                      </td>

                    </tr>
                  ))}

                </tbody>
              </table>
            </div>
          )}

          <div className="border-t border-slate-100 px-5 py-3 text-xs text-slate-500">
            Showing {filteredLogs.length} of {logs.length} records
          </div>

        </div>
      )}
    </div>
  )
}
