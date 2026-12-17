
import { Fragment, useCallback, useEffect, useState } from 'react'
import {
  AlertCircle,
  ClipboardList,
  LoaderCircle,
  LogOut,
  Plus,
  RefreshCw,
  Search,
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
  const [searchTerm, setSearchTerm] = useState('')
  const [expandedJobId, setExpandedJobId] = useState(null)
  const [repairNotes, setRepairNotes] = useState({})
  const [repairSavingKey, setRepairSavingKey] = useState(null)
  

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

      setSuccess('Technical finding added successfully.')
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
  async function handleSubmitInspection(jobId) {
    setSavingId(jobId)
    setError('')
    setSuccess('')

    try {
      await api.post(
        `/workshop/technician/job-cards/${jobId}/submit/`,
        {}
      )

      setSuccess('Inspection submitted successfully for advisor review.')
      await loadJobs()
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Unable to submit the inspection. Please try again.'
      )
    } finally {
      setSavingId(null)
    }
  }
  const handleStartRepair = async (jobId, itemType, itemId) => {
    const savingKey = `${jobId}-${itemType}-${itemId}`

    try {
      setRepairSavingKey(savingKey)
      setError('')
      setSuccess('')

      await api.post(
        `/workshop/technician/job-cards/${jobId}/repair-items/${itemType}/${itemId}/start/`
      )

      setSuccess('Repair started successfully.')
      await loadJobs()
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Unable to start repair. Please try again.'
      )
    } finally {
      setRepairSavingKey(null)
    }
  }
  const handleSubmitRepair = async (jobId, itemType, itemId) => {
    const savingKey = `${jobId}-${itemType}-${itemId}`
    const notesKey = `${itemType}-${itemId}`
    const notes = repairNotes[notesKey] || ''

    try {
      setRepairSavingKey(savingKey)
      setError('')
      setSuccess('')

      await api.post(
        `/workshop/technician/job-cards/${jobId}/repair-items/${itemType}/${itemId}/submit/`,
        {
          repair_completion_notes: notes,
        }
      )

      setSuccess('Repair submitted for advisor verification.')
      setRepairNotes((prev) => ({
        ...prev,
        [notesKey]: '',
      }))

      await loadJobs()
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Unable to submit repair. Please try again.'
      )
    } finally {
      setRepairSavingKey(null)
    }
  }

  const renderRepairControls = (job, item, itemType) => {
    const savingKey = `${job.id}-${itemType}-${item.id}`
    const notesKey = `${itemType}-${item.id}`
    const repairStatus = item.repair_status || 'NOT_STARTED'
    const consentStatus = item.consent_status || 'PENDING'
    const isSaving = repairSavingKey === savingKey

    return (
      <div className="mt-3 rounded-lg border border-gray-200 bg-gray-50 p-3">
        <div className="flex flex-wrap items-center gap-2 text-sm">
          <span className="font-medium text-gray-600">Customer decision:</span>
          <span className="rounded-full bg-gray-200 px-2 py-1 text-xs font-medium">
            {consentStatus.replaceAll('_', ' ')}
          </span>

          <span className="font-medium text-gray-600">Repair:</span>
          <span className="rounded-full bg-blue-100 px-2 py-1 text-xs font-medium text-blue-800">
            {repairStatus.replaceAll('_', ' ')}
          </span>
        </div>

        {consentStatus !== 'APPROVED' && (
          <p className="mt-2 text-xs text-amber-700">
            Repair cannot begin until the customer approves this item.
          </p>
        )}

        {consentStatus === 'APPROVED' &&
          ['NOT_STARTED', 'NEEDS_REWORK'].includes(repairStatus) && (
            <button
              type="button"
              disabled={isSaving}
              onClick={() => handleStartRepair(job.id, itemType, item.id)}
              className="mt-3 rounded-lg bg-blue-600 px-3 py-2 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50"
            >
              {isSaving ? 'Starting...' : repairStatus === 'NEEDS_REWORK' ? 'Restart Repair' : 'Start Repair'}
            </button>
          )}

        {consentStatus === 'APPROVED' && repairStatus === 'IN_PROGRESS' && (
          <div className="mt-3 space-y-2">
            <textarea
              rows={2}
              value={repairNotes[notesKey] || ''}
              onChange={(event) =>
                setRepairNotes((prev) => ({
                  ...prev,
                  [notesKey]: event.target.value,
                }))
              }
              placeholder="Describe the completed repair work..."
              maxLength={2000}
              className="w-full rounded-lg border border-gray-300 p-2 text-sm focus:border-blue-500 focus:outline-none"
            />
            <button
              type="button"
              disabled={isSaving}
              onClick={() => handleSubmitRepair(job.id, itemType, item.id)}
              className="rounded-lg bg-green-600 px-3 py-2 text-sm font-medium text-white hover:bg-green-700 disabled:opacity-50"
            >
              {isSaving ? 'Submitting...' : 'Submit for Verification'}
            </button>
          </div>
        )}

        {repairStatus === 'SUBMITTED' && (
          <p className="mt-2 text-sm text-blue-700">
            Submitted. Waiting for advisor verification.
          </p>
        )}

        {repairStatus === 'VERIFIED' && (
          <p className="mt-2 text-sm font-medium text-green-700">
            Verified by advisor.
          </p>
        )}
      </div>
    )
  }
  async function handleLogout() {
    await logout()
    navigate('/login')
  }

  const displayName =
    user?.first_name ||
    user?.username ||
    'Technician'

  const filteredJobs = jobs.filter((job) => {
    const search = searchTerm.trim().toLowerCase()

    if (!search) return true

    return [
      job.job_card_number,
      job.vehicle_registration,
      job.make_name,
      job.vehicle_model_name,
      job.status,
    ].some((value) =>
      String(value || '').toLowerCase().includes(search)
    )
  })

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
            <ClipboardList size={36} className="mx-auto text-slate-400" />
            <h3 className="mt-3 font-semibold text-slate-800">
              No active jobs
            </h3>
            <p className="mt-1 text-sm text-slate-500">
              New workshop jobs will appear here.
            </p>
          </div>
        ) : (
          <section className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">
            {/* SEARCH */}
            <div className="border-b border-slate-200 p-4">
              <div className="relative max-w-md">
                <Search
                  size={18}
                  className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400"
                />
                <input
                  type="text"
                  value={searchTerm}
                  onChange={(event) => setSearchTerm(event.target.value)}
                  placeholder="Search job card, registration, vehicle or status..."
                  className="w-full rounded-lg border border-slate-300 py-2.5 pl-10 pr-3 text-sm outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
                />
              </div>

              <p className="mt-2 text-xs text-slate-500">
                Showing {filteredJobs.length} of {jobs.length} workshop jobs
              </p>
            </div>

            {/* TABLE */}
            {filteredJobs.length === 0 ? (
              <div className="px-5 py-12 text-center">
                <p className="font-medium text-slate-700">
                  No matching job cards found.
                </p>
                <p className="mt-1 text-sm text-slate-500">
                  Try another search term.
                </p>
              </div>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full min-w-[950px] text-left text-sm">
                  <thead className="bg-slate-50 text-xs uppercase text-slate-500">
                    <tr>
                      <th className="px-4 py-3 font-semibold">Job Card</th>
                      <th className="px-4 py-3 font-semibold">Vehicle</th>
                      <th className="px-4 py-3 font-semibold">Odometer</th>
                      <th className="px-4 py-3 font-semibold">Status</th>
                      <th className="px-4 py-3 font-semibold">Complaints</th>
                      <th className="px-4 py-3 font-semibold">Work Items</th>
                      <th className="px-4 py-3 text-right font-semibold">Action</th>
                    </tr>
                  </thead>

                  <tbody className="divide-y divide-slate-100">
                    {filteredJobs.map((job) => (
                      <Fragment key={job.id}>
                        <tr key={job.id} className="hover:bg-slate-50">
                          <td className="whitespace-nowrap px-4 py-4 font-semibold text-slate-800">
                            {job.job_card_number}
                          </td>

                          <td className="px-4 py-4">
                            <p className="font-medium text-slate-800">
                              {job.vehicle_registration}
                            </p>
                            <p className="mt-1 text-xs text-slate-500">
                              {job.make_name} {job.vehicle_model_name}
                            </p>
                          </td>

                          <td className="whitespace-nowrap px-4 py-4 text-slate-600">
                            {job.odometer_reading ?? 'Not available'}
                          </td>

                          <td className="px-4 py-4">
                            <div className="flex flex-col items-start gap-2">
                              <span className="inline-flex rounded-full bg-blue-50 px-3 py-1 text-xs font-semibold text-blue-700">
                                {job.status}
                              </span>

                              <span className="inline-flex rounded-full bg-purple-50 px-3 py-1 text-xs font-semibold text-purple-700">
                                Technician: {job.technician_status?.replace(/_/g, ' ') || 'NOT STARTED'}
                              </span>
                            </div>
                          </td>

                          <td className="px-4 py-4 text-slate-600">
                            {job.complaints?.length || 0}
                          </td>

                          <td className="px-4 py-4 text-slate-600">
                            {job.work_items?.length || 0}
                          </td>

                          <td className="px-4 py-4 text-right">
                            <button
                              type="button"
                              onClick={() =>
                                setExpandedJobId((previous) =>
                                  previous === job.id ? null : job.id
                                )
                              }
                              className="rounded-lg border border-blue-200 px-3 py-2 text-xs font-semibold text-blue-700 hover:bg-blue-50"
                            >
                              {expandedJobId === job.id
                                ? 'Hide Details'
                                : 'View Details'}
                            </button>
                          </td>
                        </tr>

                        {expandedJobId === job.id && (
                          <tr key={`${job.id}-details`}>
                            <td colSpan={7} className="bg-slate-50 p-4 sm:p-6">
                              <div className="grid gap-6 lg:grid-cols-2">
                                {/* CUSTOMER COMPLAINTS */}
                                <section>
                                  <h4 className="font-semibold text-slate-800">
                                    Customer Complaints
                                  </h4>

                                  {job.complaints?.length ? (
                                    <ul className="mt-3 space-y-2">
                                      {job.complaints.map((complaint, index) => (
                                        <li
                                          key={complaint.id || index}
                                          className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm text-slate-700"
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

                                {/* WORK ITEMS AND REPAIR PROGRESS */}
                                <section>
                                  <h4 className="font-semibold text-slate-800">
                                    Work Items & Repair Progress
                                  </h4>

                                  {job.work_items?.length ? (
                                    <div className="mt-3 space-y-3">
                                      {job.work_items.map((item) => (
                                        <div
                                          key={item.id}
                                          className="rounded-lg border border-slate-200 bg-white p-3"
                                        >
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

                                          {renderRepairControls(job, item, 'work')}
                                        </div>
                                      ))}
                                    </div>
                                  ) : (
                                    <p className="mt-3 text-sm text-slate-500">
                                      No work items assigned yet.
                                    </p>
                                  )}
                                </section>

                                {/* PARTS AND REPAIR PROGRESS */}
                                <section>
                                  <h4 className="font-semibold text-slate-800">
                                    Parts & Repair Progress
                                  </h4>

                                  {job.part_items?.length ? (
                                    <div className="mt-3 space-y-3">
                                      {job.part_items.map((item) => (
                                        <div
                                          key={item.id}
                                          className="rounded-lg border border-slate-200 bg-white p-3"
                                        >
                                          <p className="text-sm font-medium text-slate-800">
                                            {item.part_name || 'Unnamed part'}
                                          </p>

                                          {item.part_code && (
                                            <p className="mt-1 text-xs text-slate-500">
                                              Part code: {item.part_code}
                                            </p>
                                          )}

                                          <p className="mt-1 text-xs text-slate-500">
                                            Quantity: {item.quantity}
                                          </p>

                                          {renderRepairControls(job, item, 'part')}
                                        </div>
                                      ))}
                                    </div>
                                  ) : (
                                    <p className="mt-3 text-sm text-slate-500">
                                      No parts assigned yet.
                                    </p>
                                  )}
                                </section>

                                {/* TECHNICIAN INSPECTION WORKFLOW */}
                                <section className="border-t border-slate-200 pt-5 lg:col-span-2">
                                  <div className="flex flex-wrap items-center justify-between gap-3">
                                    <div>
                                      <h4 className="font-semibold text-slate-800">
                                        Technician Inspection
                                      </h4>

                                      <p className="mt-1 text-sm text-slate-500">
                                        Status: {job.technician_status?.replace(/_/g, ' ') || 'NOT STARTED'}
                                      </p>
                                    </div>

                                    {['NOT_STARTED', 'IN_PROGRESS'].includes(job.technician_status) && (
                                      <button
                                        type="button"
                                        onClick={() => handleSubmitInspection(job.id)}
                                        disabled={savingId === job.id}
                                        className="flex min-h-10 items-center gap-2 rounded-lg bg-green-600 px-4 py-2 text-sm font-semibold text-white hover:bg-green-700 disabled:opacity-50"
                                      >
                                        {savingId === job.id ? (
                                          <LoaderCircle size={17} className="animate-spin" />
                                        ) : (
                                          <ClipboardList size={17} />
                                        )}
                                        Submit Inspection
                                      </button>
                                    )}
                                  </div>

                                  {['NOT_STARTED', 'IN_PROGRESS'].includes(job.technician_status) ? (
                                    <div className="mt-5">
                                      <h4 className="font-semibold text-slate-800">
                                        Report Additional Finding
                                      </h4>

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
                                        placeholder="Describe the technical issue (5–200 characters)"
                                        className="mt-3 w-full rounded-lg border border-slate-300 bg-white p-3 text-sm outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
                                      />

                                      <div className="mt-2 flex flex-wrap items-center justify-between gap-3">
                                        <span className="text-xs text-slate-500">
                                          {(descriptions[job.id] || '').length}/200 characters
                                        </span>

                                        <button
                                          type="button"
                                          onClick={() => handleAddFinding(job.id)}
                                          disabled={savingId === job.id}
                                          className="flex min-h-10 items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-sm font-semibold text-white hover:bg-blue-700 disabled:opacity-50"
                                        >
                                          {savingId === job.id ? (
                                            <LoaderCircle size={17} className="animate-spin" />
                                          ) : (
                                            <Plus size={17} />
                                          )}
                                          Submit Finding
                                        </button>
                                      </div>
                                    </div>
                                  ) : (
                                    <p className="mt-4 rounded-lg bg-slate-100 p-3 text-sm text-slate-600">
                                      {job.technician_status === 'SUBMITTED'
                                        ? 'Inspection submitted. Waiting for advisor review.'
                                        : 'Inspection reviewed by the advisor. No further findings can be added.'}
                                    </p>
                                  )}
                                </section>
                              </div>
                            </td>
                          </tr>
                        )}
                      </Fragment>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </section>
        )}

      </main>
    </div>
  )
}
