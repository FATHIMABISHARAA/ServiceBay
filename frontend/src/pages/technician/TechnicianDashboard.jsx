
import { useCallback, useEffect, useState } from 'react'
import {
  AlertCircle,
  ClipboardList,
  LoaderCircle,
  LogOut,
  Plus,
  RefreshCw,
  Wrench,
} from 'lucide-react'
import { useAuth } from '../../context/useAuth'
import { useNavigate } from 'react-router-dom'
import api from '../../api/axios'

export default function TechnicianDashboard() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  const [jobs, setJobs] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [descriptions, setDescriptions] = useState({})
  const [savingId, setSavingId] = useState(null)
  const [success, setSuccess] = useState('')

  const loadJobs = useCallback(async () => {
    setLoading(true)
    setError('')

    try {
      const response = await api.get('/workshop/technician/job-cards/')
      const data = response.data
      setJobs(Array.isArray(data) ? data : data.results || [])
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Unable to load workshop jobs. Please try again.'
      )
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    const timer = setTimeout(() => {
      loadJobs()
    }, 0)

    return () => clearTimeout(timer)
  }, [loadJobs])

  async function handleAddFinding(jobId) {
    const description = (descriptions[jobId] || '').trim()

    if (description.length < 5) {
      setError('Please enter a finding with at least 5 characters.')
      return
    }

    setSavingId(jobId)
    setError('')
    setSuccess('')

    try {
      await api.post(
        `/workshop/technician/job-cards/${jobId}/findings/`,
        { description }
      )

      setDescriptions((previous) => ({
        ...previous,
        [jobId]: '',
      }))

      setSuccess('Technical finding submitted for advisor review.')
      await loadJobs()
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        err.response?.data?.description?.[0] ||
        'Unable to submit the finding. Please try again.'
      )
    } finally {
      setSavingId(null)
    }
  }

  async function handleLogout() {
    await logout()
    navigate('/login')
  }

  const displayName =
    user?.first_name ||
    user?.username ||
    'Technician'

  return (
    <div className="min-h-screen bg-slate-50">
      <header className="sticky top-0 z-20 border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-6xl items-center justify-between gap-3 px-4 py-4 sm:px-6">
          <div className="flex min-w-0 items-center gap-3">
            <div className="rounded-xl bg-blue-100 p-2 text-blue-700">
              <Wrench size={23} />
            </div>
            <div className="min-w-0">
              <h1 className="truncate text-lg font-bold text-slate-900">
                ServiceBay
              </h1>
              <p className="text-xs text-slate-500">
                Technician workspace
              </p>
            </div>
          </div>

          <button
            type="button"
            onClick={handleLogout}
            className="flex min-h-11 items-center gap-2 rounded-lg border border-slate-200 px-3 text-sm font-medium text-slate-600 hover:bg-slate-100"
          >
            <LogOut size={17} />
            <span className="hidden sm:inline">Logout</span>
          </button>
        </div>
      </header>

      <main className="mx-auto max-w-6xl space-y-6 px-4 py-6 sm:px-6 sm:py-8">
        <section className="rounded-2xl bg-slate-900 p-5 text-white sm:p-7">
          <p className="text-sm text-slate-300">Welcome back</p>
          <h2 className="mt-1 text-2xl font-bold">
            {displayName}
          </h2>
          <p className="mt-2 text-sm text-slate-300">
            View workshop jobs and report additional technical findings.
          </p>

          <div className="mt-5 flex items-center gap-3">
            <div className="rounded-xl bg-white/10 p-3">
              <ClipboardList size={23} />
            </div>
            <div>
              <p className="text-2xl font-bold">{jobs.length}</p>
              <p className="text-xs text-slate-300">
                Active workshop jobs
              </p>
            </div>
          </div>
        </section>

        {error && (
          <div
            role="alert"
            className="flex items-start gap-2 rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700"
          >
            <AlertCircle size={19} className="mt-0.5 shrink-0" />
            {error}
          </div>
        )}

        {success && (
          <div
            role="status"
            className="rounded-xl border border-green-200 bg-green-50 p-4 text-sm text-green-700"
          >
            {success}
          </div>
        )}

        <div className="flex items-center justify-between gap-3">
          <div>
            <h2 className="text-xl font-bold text-slate-900">
              Active jobs
            </h2>
            <p className="mt-1 text-sm text-slate-500">
              Select a job to review or report findings.
            </p>
          </div>

          <button
            type="button"
            onClick={loadJobs}
            disabled={loading}
            className="flex min-h-11 items-center gap-2 rounded-lg border border-slate-200 bg-white px-3 text-sm font-medium text-slate-700 hover:bg-slate-100 disabled:opacity-50"
          >
            <RefreshCw size={16} className={loading ? 'animate-spin' : ''} />
            <span className="hidden sm:inline">Refresh</span>
          </button>
        </div>

        {loading ? (
          <div className="flex justify-center py-16 text-slate-500">
            <LoaderCircle className="animate-spin" size={28} />
          </div>
        ) : jobs.length === 0 ? (
          <div className="rounded-2xl border border-dashed border-slate-300 bg-white px-5 py-12 text-center">
            <ClipboardList
              size={36}
              className="mx-auto text-slate-400"
            />
            <h3 className="mt-3 font-semibold text-slate-800">
              No active jobs
            </h3>
            <p className="mt-1 text-sm text-slate-500">
              New workshop jobs will appear here.
            </p>
          </div>
        ) : (
          <div className="grid gap-4 lg:grid-cols-2">
            {jobs.map((job) => (
              <article
                key={job.id}
                className="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm"
              >
                <div className="border-b border-slate-100 p-4 sm:p-5">
                  <div className="flex flex-wrap items-start justify-between gap-2">
                    <div>
                      <p className="text-xs font-medium text-slate-500">
                        Job card
                      </p>
                      <h3 className="mt-1 font-bold text-slate-900">
                        {job.job_card_number}
                      </h3>
                    </div>

                    <span className="rounded-full bg-blue-50 px-3 py-1 text-xs font-semibold text-blue-700">
                      {job.status}
                    </span>
                  </div>

                  <h4 className="mt-4 text-lg font-semibold text-slate-900">
                    {job.vehicle_registration}
                  </h4>
                  <p className="text-sm text-slate-600">
                    {job.make_name} {job.vehicle_model_name}
                  </p>
                  <p className="mt-1 text-xs text-slate-500">
                    Odometer: {job.odometer_reading ?? 'Not available'}
                  </p>
                </div>

                <div className="space-y-4 p-4 sm:p-5">
                  <section>
                    <h5 className="text-sm font-semibold text-slate-800">
                      Customer complaints
                    </h5>

                    {job.complaints?.length ? (
                      <ul className="mt-2 space-y-1">
                        {job.complaints.map((complaint, index) => (
                          <li
                            key={complaint.id || index}
                            className="rounded-lg bg-slate-50 px-3 py-2 text-sm text-slate-700"
                          >
                            {complaint.complaint_name ||
                              complaint.complaint_item_name ||
                              complaint.description ||
                              'Complaint'}
                          </li>
                        ))}
                      </ul>
                    ) : (
                      <p className="mt-2 text-sm text-slate-500">
                        No complaints recorded.
                      </p>
                    )}
                  </section>

                  <section>
                    <h5 className="text-sm font-semibold text-slate-800">
                      Existing work items
                    </h5>

                    {job.work_items?.length ? (
                      <ul className="mt-2 space-y-2">
                        {job.work_items.map((item) => (
                          <li
                            key={item.id}
                            className="flex items-start justify-between gap-3 rounded-lg bg-slate-50 px-3 py-2"
                          >
                            <div className="min-w-0">
                              <p className="text-sm font-medium text-slate-800">
                                {item.service_item_name ||
                                  item.custom_label ||
                                  'Technical finding'}
                              </p>
                              {item.custom_label && item.service_item_name && (
                                <p className="mt-1 text-xs text-slate-500">
                                  Finding: {item.custom_label}
                                </p>
                              )}
                            </div>
                            <span className="shrink-0 rounded-full bg-amber-50 px-2 py-1 text-xs font-medium text-amber-700">
                              {item.consent_status}
                            </span>
                          </li>
                        ))}
                      </ul>
                    ) : (
                      <p className="mt-2 text-sm text-slate-500">
                        No work items recorded yet.
                      </p>
                    )}
                  </section>

                  <section className="border-t border-slate-100 pt-4">
                    <label
                      htmlFor={`finding-${job.id}`}
                      className="text-sm font-semibold text-slate-800"
                    >
                      Report additional finding
                    </label>

                    <textarea
                      id={`finding-${job.id}`}
                      rows={3}
                      maxLength={200}
                      value={descriptions[job.id] || ''}
                      onChange={(event) =>
                        setDescriptions((previous) => ({
                          ...previous,
                          [job.id]: event.target.value,
                        }))
                      }
                      placeholder={`Describe the technical issue (5\u2013200 characters)`}
                      className="mt-2 w-full rounded-xl border border-slate-300 p-3 text-sm outline-none transition focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
                    />

                    <div className="mt-2 flex flex-wrap items-center justify-between gap-2">
                      <span className="text-xs text-slate-500">
                        {(descriptions[job.id] || '').length}/200
                      </span>

                      <button
                        type="button"
                        onClick={() => handleAddFinding(job.id)}
                        disabled={savingId === job.id}
                        className="flex min-h-11 items-center justify-center gap-2 rounded-xl bg-blue-600 px-4 py-2 text-sm font-semibold text-white hover:bg-blue-700 disabled:opacity-50"
                      >
                        {savingId === job.id ? (
                          <LoaderCircle size={17} className="animate-spin" />
                        ) : (
                          <Plus size={17} />
                        )}
                        Submit finding
                      </button>
                    </div>
                  </section>
                </div>
              </article>
            ))}
          </div>
        )}
      </main>
    </div>
  )
}
