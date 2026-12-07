
import { useEffect, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import {
  ArrowLeft,
  Plus,
  ClipboardList,
  Package,
  CheckCircle,
  XCircle,
  Clock,
  FileText,
  RefreshCw,
} from 'lucide-react'
import api from '../../api/axios'

const WorksheetManagement = () => {
  const { jobCardId } = useParams()
  const navigate = useNavigate()

  const [workItems, setWorkItems] = useState([])
  const [partItems, setPartItems] = useState([])
  const [serviceItems, setServiceItems] = useState([])
  const [parts, setParts] = useState([])

  const [loading, setLoading] = useState(true)
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')

  const [workForm, setWorkForm] = useState({
    service_item: '',
    quantity: '1',
    discount_amount: '0',
  })

  const [partForm, setPartForm] = useState({
    part: '',
    quantity: '1',
    discount_amount: '0',
  })

  const [consentNotes, setConsentNotes] = useState({})

  const loadData = async () => {
    try {
      setLoading(true)
      setError('')

      const [
        workResponse,
        partResponse,
        serviceResponse,
        catalogPartResponse,
      ] = await Promise.all([
        api.get(`/workshop/job-cards/${jobCardId}/work-items/`),
        api.get(`/workshop/job-cards/${jobCardId}/part-items/`),
        api.get('/workshop/service-items/'),
        api.get('/workshop/parts/'),
      ])

      setWorkItems(workResponse.data.results || workResponse.data)
      setPartItems(partResponse.data.results || partResponse.data)
      setServiceItems(
        (serviceResponse.data.results || serviceResponse.data)
          .filter((item) => item.is_active)
      )
      setParts(
        (catalogPartResponse.data.results || catalogPartResponse.data)
          .filter((item) => item.is_active)
      )
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Unable to load worksheet information.'
      )
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadData()
  }, [jobCardId])

  const addWorkItem = async (e) => {
    e.preventDefault()

    try {
      setSubmitting(true)
      setError('')
      setSuccess('')

      await api.post(
        `/workshop/job-cards/${jobCardId}/work-items/`,
        {
          service_item: Number(workForm.service_item),
          quantity: workForm.quantity,
          discount_amount: workForm.discount_amount,
        }
      )

      setWorkForm({
        service_item: '',
        quantity: '1',
        discount_amount: '0',
      })

      setSuccess('Service item added successfully.')
      await loadData()
    } catch (err) {
      setError(
        JSON.stringify(err.response?.data || 'Unable to add service item.')
      )
    } finally {
      setSubmitting(false)
    }
  }

  const addPartItem = async (e) => {
    e.preventDefault()

    try {
      setSubmitting(true)
      setError('')
      setSuccess('')

      await api.post(
        `/workshop/job-cards/${jobCardId}/part-items/`,
        {
          part: Number(partForm.part),
          quantity: partForm.quantity,
          discount_amount: partForm.discount_amount,
        }
      )

      setPartForm({
        part: '',
        quantity: '1',
        discount_amount: '0',
      })

      setSuccess('Part added successfully.')
      await loadData()
    } catch (err) {
      setError(
        JSON.stringify(err.response?.data || 'Unable to add part.')
      )
    } finally {
      setSubmitting(false)
    }
  }

  const recordConsent = async (itemType, itemId, decision) => {
    try {
      setSubmitting(true)
      setError('')
      setSuccess('')

      await api.post(
        `/workshop/job-cards/${jobCardId}/${itemType}/${itemId}/consent/`,
        {
          decision,
          notes: consentNotes[`${itemType}-${itemId}`] || '',
        }
      )

      setSuccess('Consent decision recorded successfully.')
      await loadData()
    } catch (err) {
      setError(
        JSON.stringify(err.response?.data || 'Unable to record consent.')
      )
    } finally {
      setSubmitting(false)
    }
  }

  const generateEstimate = async () => {
    const confirmed = window.confirm(
      'Generate an estimate using all approved worksheet items?'
    )

    if (!confirmed) return

    try {
      setSubmitting(true)
      setError('')
      setSuccess('')

      const response = await api.post(
        `/workshop/job-cards/${jobCardId}/generate-estimate/`
      )

      setSuccess(
        `Estimate ${response.data.estimate_number} generated successfully.`
      )

      navigate('/advisor/estimates')
    } catch (err) {
      setError(
        JSON.stringify(err.response?.data || 'Unable to generate estimate.')
      )
    } finally {
      setSubmitting(false)
    }
  }

  const getStatusStyle = (status) => {
    switch (status) {
      case 'APPROVED':
        return 'bg-green-100 text-green-700'
      case 'DECLINED':
        return 'bg-red-100 text-red-700'
      case 'DEFERRED':
        return 'bg-yellow-100 text-yellow-700'
      default:
        return 'bg-gray-100 text-gray-700'
    }
  }

  const renderConsentActions = (itemType, item) => (
    <div className="mt-3 space-y-2">
      {item.consent_status === 'PENDING' && (
        <>
          <textarea
            value={consentNotes[`${itemType}-${item.id}`] || ''}
            onChange={(e) =>
              setConsentNotes((previous) => ({
                ...previous,
                [`${itemType}-${item.id}`]: e.target.value,
              }))
            }
            maxLength={1000}
            placeholder="Consent notes (optional)"
            className="w-full rounded-lg border border-gray-300 p-2 text-sm"
            rows={2}
          />

          <div className="flex flex-wrap gap-2">
            <button
              type="button"
              disabled={submitting}
              onClick={() =>
                recordConsent(itemType, item.id, 'APPROVED')
              }
              className="rounded-lg bg-green-600 px-3 py-2 text-sm text-white disabled:opacity-50"
            >
              Approve
            </button>

            <button
              type="button"
              disabled={submitting}
              onClick={() =>
                recordConsent(itemType, item.id, 'DECLINED')
              }
              className="rounded-lg bg-red-600 px-3 py-2 text-sm text-white disabled:opacity-50"
            >
              Decline
            </button>

            <button
              type="button"
              disabled={submitting}
              onClick={() =>
                recordConsent(itemType, item.id, 'DEFERRED')
              }
              className="rounded-lg bg-yellow-500 px-3 py-2 text-sm text-white disabled:opacity-50"
            >
              Defer
            </button>
          </div>
        </>
      )}
    </div>
  )

  const renderItem = (item, itemType) => (
    <div
      key={item.id}
      className="rounded-xl border border-gray-200 bg-white p-4"
    >
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <h4 className="font-semibold text-gray-900">
            {item.service_item_name || item.part_name}
          </h4>

          <p className="text-sm text-gray-500">
            Code: {item.service_item_code || item.part_code || '-'}
          </p>

          <p className="mt-1 text-sm text-gray-600">
            Quantity: {item.quantity}
          </p>

          <p className="text-sm text-gray-600">
            Discount: ₹{item.discount_amount}
          </p>
        </div>

        <span
          className={`rounded-full px-3 py-1 text-xs font-semibold ${getStatusStyle(item.consent_status)}`}
        >
          {item.consent_status}
        </span>
      </div>

      {renderConsentActions(itemType, item)}
    </div>
  )

  const approvedCount = [
    ...workItems,
    ...partItems,
  ].filter((item) => item.consent_status === 'APPROVED').length

  const pendingCount = [
    ...workItems,
    ...partItems,
  ].filter((item) => item.consent_status === 'PENDING').length

  if (loading) {
    return (
      <div className="p-6 text-gray-600">
        Loading worksheet...
      </div>
    )
  }

  return (
    <div className="space-y-6 p-4 md:p-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <button
            onClick={() => navigate('/advisor/job-cards')}
            className="mb-3 flex items-center gap-2 text-sm text-gray-500 hover:text-gray-900"
          >
            <ArrowLeft size={16} />
            Back to Vehicle Receiving
          </button>

          <h1 className="text-2xl font-bold text-gray-900">
            Worksheet Management
          </h1>

          <p className="mt-1 text-sm text-gray-500">
            Job Card #{jobCardId}
          </p>
        </div>

        <button
          onClick={loadData}
          disabled={submitting}
          className="flex items-center gap-2 rounded-lg border px-4 py-2 text-sm hover:bg-gray-50"
        >
          <RefreshCw size={16} />
          Refresh
        </button>
      </div>

      {error && (
        <div className="rounded-lg bg-red-50 p-3 text-sm text-red-700">
          {error}
        </div>
      )}

      {success && (
        <div className="rounded-lg bg-green-50 p-3 text-sm text-green-700">
          {success}
        </div>
      )}

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
        <div className="rounded-xl border bg-white p-4">
          <ClipboardList className="mb-2 text-blue-600" />
          <p className="text-sm text-gray-500">Service items</p>
          <p className="text-2xl font-bold">{workItems.length}</p>
        </div>

        <div className="rounded-xl border bg-white p-4">
          <Package className="mb-2 text-purple-600" />
          <p className="text-sm text-gray-500">Part items</p>
          <p className="text-2xl font-bold">{partItems.length}</p>
        </div>

        <div className="rounded-xl border bg-white p-4">
          <CheckCircle className="mb-2 text-green-600" />
          <p className="text-sm text-gray-500">Approved items</p>
          <p className="text-2xl font-bold">{approvedCount}</p>
        </div>
      </div>

      <section className="rounded-xl border bg-white p-5">
        <h2 className="mb-4 flex items-center gap-2 text-lg font-semibold">
          <ClipboardList size={20} />
          Add Service Work
        </h2>

        <form onSubmit={addWorkItem} className="grid gap-4 md:grid-cols-3">
          <select
            required
            value={workForm.service_item}
            onChange={(e) =>
              setWorkForm({ ...workForm, service_item: e.target.value })
            }
            className="rounded-lg border p-3"
          >
            <option value="">Select service item</option>
            {serviceItems.map((item) => (
              <option key={item.id} value={item.id}>
                {item.name} {item.malayalam_name ? `(${item.malayalam_name})` : ''}
              </option>
            ))}
          </select>

          <input
            type="number"
            min="0.01"
            step="0.01"
            required
            value={workForm.quantity}
            onChange={(e) =>
              setWorkForm({ ...workForm, quantity: e.target.value })
            }
            placeholder="Quantity"
            className="rounded-lg border p-3"
          />

          <input
            type="number"
            min="0"
            step="0.01"
            required
            value={workForm.discount_amount}
            onChange={(e) =>
              setWorkForm({ ...workForm, discount_amount: e.target.value })
            }
            placeholder="Discount amount"
            className="rounded-lg border p-3"
          />

          <button
            type="submit"
            disabled={submitting}
            className="flex items-center justify-center gap-2 rounded-lg bg-blue-600 p-3 text-white disabled:opacity-50 md:col-span-3"
          >
            <Plus size={18} />
            Add Service Work
          </button>
        </form>
      </section>

      <section className="rounded-xl border bg-white p-5">
        <h2 className="mb-4 flex items-center gap-2 text-lg font-semibold">
          <Package size={20} />
          Add Parts
        </h2>

        <form onSubmit={addPartItem} className="grid gap-4 md:grid-cols-3">
          <select
            required
            value={partForm.part}
            onChange={(e) =>
              setPartForm({ ...partForm, part: e.target.value })
            }
            className="rounded-lg border p-3"
          >
            <option value="">Select part</option>
            {parts.map((part) => (
              <option key={part.id} value={part.id}>
                {part.name} ({part.code})
              </option>
            ))}
          </select>

          <input
            type="number"
            min="0.01"
            step="0.01"
            required
            value={partForm.quantity}
            onChange={(e) =>
              setPartForm({ ...partForm, quantity: e.target.value })
            }
            placeholder="Quantity"
            className="rounded-lg border p-3"
          />

          <input
            type="number"
            min="0"
            step="0.01"
            required
            value={partForm.discount_amount}
            onChange={(e) =>
              setPartForm({ ...partForm, discount_amount: e.target.value })
            }
            placeholder="Discount amount"
            className="rounded-lg border p-3"
          />

          <button
            type="submit"
            disabled={submitting}
            className="flex items-center justify-center gap-2 rounded-lg bg-purple-600 p-3 text-white disabled:opacity-50 md:col-span-3"
          >
            <Plus size={18} />
            Add Part
          </button>
        </form>
      </section>

      <section className="space-y-3">
        <h2 className="text-lg font-semibold">
          Service Work Items
        </h2>

        {workItems.length === 0 ? (
          <p className="rounded-xl border bg-white p-5 text-sm text-gray-500">
            No service work items added yet.
          </p>
        ) : (
          workItems.map((item) => renderItem(item, 'work'))
        )}
      </section>

      <section className="space-y-3">
        <h2 className="text-lg font-semibold">
          Part Items
        </h2>

        {partItems.length === 0 ? (
          <p className="rounded-xl border bg-white p-5 text-sm text-gray-500">
            No parts added yet.
          </p>
        ) : (
          partItems.map((item) => renderItem(item, 'part'))
        )}
      </section>

      <section className="rounded-xl border bg-white p-5">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h2 className="font-semibold">Generate Estimate</h2>
            <p className="mt-1 text-sm text-gray-500">
              Only approved work and parts are included.
            </p>
            <p className="mt-1 text-sm text-gray-500">
              Pending items: {pendingCount}
            </p>
          </div>

          <button
            type="button"
            onClick={generateEstimate}
            disabled={submitting || approvedCount === 0}
            className="flex items-center gap-2 rounded-lg bg-green-600 px-5 py-3 text-white disabled:cursor-not-allowed disabled:opacity-50"
          >
            <FileText size={18} />
            Generate Estimate
          </button>
        </div>
      </section>
    </div>
  )
}

export default WorksheetManagement
