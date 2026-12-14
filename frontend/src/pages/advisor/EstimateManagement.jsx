
import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  ArrowLeft,
  FileText,
  Send,
  RefreshCw,
  Copy,
  Check,
  FileDown,
} from 'lucide-react'
import api from '../../api/axios'

export default function EstimateManagement() {
  const [estimates, setEstimates] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [sendingId, setSendingId] = useState(null)
  const [copiedId, setCopiedId] = useState(null)
  const [downloadingId, setDownloadingId] = useState(null)
  const [message, setMessage] = useState('')

  async function fetchEstimates() {
    try {
      setLoading(true)
      setError('')

      const response = await api.get('/workshop/estimates/')
      setEstimates(response.data)
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Unable to load estimates.'
      )
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    let cancelled = false

    Promise.resolve().then(() => {
      if (!cancelled) {
        fetchEstimates()
      }
    })

    return () => {
      cancelled = true
    }
  }, [])

  async function handleSend(estimateId) {
    try {
      setSendingId(estimateId)
      setError('')
      setMessage('')

      await api.post(`/workshop/estimates/${estimateId}/send/`)

      setMessage('Estimate sent successfully.')
      await fetchEstimates()
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Unable to send estimate.'
      )
    } finally {
      setSendingId(null)
    }
  }

  async function handleCopyLink(estimate) {
    try {
      const customerLink =
        `${window.location.origin}/public/estimates/${estimate.public_token}`

      await navigator.clipboard.writeText(customerLink)

      setCopiedId(estimate.id)
      setMessage('Customer link copied successfully.')
      setError('')
    } catch {
      setError('Unable to copy customer link.')
    }
  }

  async function handleDownloadPDF(estimate) {
    try {
      setDownloadingId(estimate.id)
      setError('')
      setMessage('')

      const response = await api.get(
        `/workshop/estimates/${estimate.id}/pdf/`,
        {
          responseType: 'blob',
        }
      )

      const blob = new Blob([response.data], {
        type: 'application/pdf',
      })

      const downloadUrl = window.URL.createObjectURL(blob)
      const link = document.createElement('a')

      link.href = downloadUrl
      link.download = `${estimate.estimate_number}-v${estimate.version}.pdf`

      document.body.appendChild(link)
      link.click()
      link.remove()

      window.URL.revokeObjectURL(downloadUrl)

      setMessage('Estimate PDF downloaded successfully.')
    } catch {
      setError('Unable to download estimate PDF.')
    } finally {
      setDownloadingId(null)
    }
  }

  function formatAmount(amount) {
    return new Intl.NumberFormat('en-IN', {
      style: 'currency',
      currency: 'INR',
    }).format(Number(amount || 0))
  }

  function formatDate(date) {
    if (!date) return '—'

    return new Date(date).toLocaleDateString('en-IN')
  }

  function formatDateTime(date) {
    if (!date) return '—'

    return new Date(date).toLocaleString('en-IN')
  }

  const statusStyles = {
    DRAFT: 'bg-slate-100 text-slate-700',
    SENT: 'bg-blue-100 text-blue-700',
    APPROVED: 'bg-green-100 text-green-700',
    DECLINED: 'bg-red-100 text-red-700',
    SUPERSEDED: 'bg-amber-100 text-amber-700',
  }

  const decisionStyles = {
    APPROVED: 'text-green-700',
    DECLINED: 'text-red-700',
  }

  return (
    <div className="min-h-screen bg-slate-100 p-8">
      <div className="mx-auto max-w-7xl">
        <Link
          to="/advisor"
          className="mb-6 inline-flex items-center gap-2 text-sm text-blue-600 hover:text-blue-800"
        >
          <ArrowLeft size={17} />
          Back to Dashboard
        </Link>

        <div className="mb-8 flex flex-wrap items-center justify-between gap-4">
          <div>
            <h1 className="text-2xl font-bold text-slate-900">
              Estimate Management
            </h1>
            <p className="mt-2 text-slate-600">
              View estimates, send them to customers and track their decisions.
            </p>
          </div>

          <button
            onClick={fetchEstimates}
            disabled={loading}
            className="flex items-center gap-2 rounded-lg bg-white px-4 py-2 text-sm font-medium text-slate-700 shadow-sm hover:bg-slate-50 disabled:opacity-50"
          >
            <RefreshCw size={16} />
            Refresh
          </button>
        </div>

        {message && (
          <div className="mb-5 rounded-lg bg-green-50 p-4 text-sm text-green-700">
            {message}
          </div>
        )}

        {error && (
          <div className="mb-5 rounded-lg bg-red-50 p-4 text-sm text-red-700">
            {error}
          </div>
        )}

        <div className="overflow-hidden rounded-xl bg-white shadow-sm">
          {loading ? (
            <p className="p-8 text-center text-slate-500">
              Loading estimates...
            </p>
          ) : estimates.length === 0 ? (
            <div className="p-12 text-center">
              <FileText
                size={40}
                className="mx-auto mb-3 text-slate-300"
              />
              <h3 className="font-semibold text-slate-800">
                No estimates found
              </h3>
              <p className="mt-2 text-sm text-slate-500">
                Generated estimates will appear here.
              </p>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead className="bg-slate-50 text-slate-600">
                  <tr>
                    <th className="px-6 py-4">Estimate Number</th>
                    <th className="px-6 py-4">Version</th>
                    <th className="px-6 py-4">Job Card</th>
                    <th className="px-6 py-4">Date</th>
                    <th className="px-6 py-4">Total</th>
                    <th className="px-6 py-4">Status</th>
                    <th className="px-6 py-4">Customer Decision</th>
                    <th className="px-6 py-4">Customer Remarks</th>
                    <th className="px-6 py-4">Decision Date</th>
                    <th className="px-6 py-4">Action</th>
                  </tr>
                </thead>

                <tbody className="divide-y divide-slate-100">
                  {estimates.map((estimate) => (
                    <tr key={estimate.id}>
                      <td className="px-6 py-4 font-medium text-slate-900">
                        {estimate.estimate_number}
                      </td>

                      <td className="px-6 py-4 text-slate-600">
                        v{estimate.version}
                      </td>

                      <td className="px-6 py-4 text-slate-600">
                        {estimate.job_card_number}
                      </td>

                      <td className="px-6 py-4 text-slate-600">
                        {formatDate(estimate.created_at)}
                      </td>

                      <td className="px-6 py-4 font-medium text-slate-900">
                        {formatAmount(estimate.grand_total)}
                      </td>

                      <td className="px-6 py-4">
                        <span
                          className={`rounded-full px-3 py-1 text-xs font-semibold ${
                            statusStyles[estimate.status] ||
                            'bg-slate-100 text-slate-700'
                          }`}
                        >
                          {estimate.status}
                        </span>
                      </td>

                      <td className="px-6 py-4">
                        {estimate.customer_decision ? (
                          <span
                            className={`font-semibold ${
                              decisionStyles[estimate.customer_decision] ||
                              'text-slate-700'
                            }`}
                          >
                            {estimate.customer_decision}
                          </span>
                        ) : (
                          <span className="text-slate-400">
                            Pending
                          </span>
                        )}
                      </td>

                      <td className="max-w-xs px-6 py-4 text-slate-600">
                        {estimate.customer_notes || '—'}
                      </td>

                      <td className="px-6 py-4 text-slate-600">
                        {formatDateTime(
                          estimate.customer_decision_recorded_at
                        )}
                      </td>

                      <td className="px-6 py-4">
                        <div className="flex flex-col items-start gap-2">

                          <button
                            onClick={() => handleDownloadPDF(estimate)}
                            disabled={downloadingId === estimate.id}
                            className="inline-flex items-center gap-2 whitespace-nowrap rounded-lg bg-green-600 px-3 py-2 text-xs font-medium text-white hover:bg-green-700 disabled:opacity-50"
                          >
                            <FileDown size={14} />
                            {downloadingId === estimate.id
                              ? 'Downloading...'
                              : 'Download PDF'}
                          </button>

                          {estimate.status === 'DRAFT' ? (
                            <button
                              onClick={() => handleSend(estimate.id)}
                              disabled={sendingId === estimate.id}
                              className="inline-flex items-center gap-2 whitespace-nowrap rounded-lg bg-blue-600 px-3 py-2 text-xs font-medium text-white hover:bg-blue-700 disabled:opacity-50"
                            >
                              <Send size={14} />
                              {sendingId === estimate.id
                                ? 'Sending...'
                                : 'Send to Customer'}
                            </button>
                          ) : estimate.status === 'SUPERSEDED' ? (
                            <span className="text-xs text-slate-400">
                              Previous version
                            </span>
                          ) : (
                            <button
                              onClick={() => handleCopyLink(estimate)}
                              className="inline-flex items-center gap-2 whitespace-nowrap rounded-lg bg-slate-100 px-3 py-2 text-xs font-medium text-slate-700 hover:bg-slate-200"
                            >
                              {copiedId === estimate.id ? (
                                <Check size={14} />
                              ) : (
                                <Copy size={14} />
                              )}
                              {copiedId === estimate.id
                                ? 'Copied'
                                : 'Copy Customer Link'}
                            </button>
                          )}

                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
