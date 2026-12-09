
import { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'

function PublicEstimate() {
  const { publicToken } = useParams()

  const [estimate, setEstimate] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [submitting, setSubmitting] = useState(false)
  const [notes, setNotes] = useState('')

  const API_URL = `/api/workshop/public/estimates/${publicToken}/`

  useEffect(() => {
    const fetchEstimate = async () => {
      try {
        const response = await fetch(API_URL)
        const data = await response.json()

        if (!response.ok) {
          throw new Error(data.detail || 'Unable to load estimate.')
        }

        setEstimate(data)
      } catch (err) {
        setError(err.message || 'Something went wrong.')
      } finally {
        setLoading(false)
      }
    }

    fetchEstimate()
  }, [API_URL])

  const handleDecision = async (decision) => {
    if (decision === 'DECLINED' && !notes.trim()) {
      setError('Please provide a reason for declining the estimate.')
      return
    }

    const message =
      decision === 'APPROVED'
        ? 'Are you sure you want to approve this estimate?'
        : 'Are you sure you want to decline this estimate?'

    if (!window.confirm(message)) return

    setSubmitting(true)
    setError('')

    try {
      const response = await fetch(API_URL, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          decision,
          notes: notes.trim(),
        }),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Unable to submit your decision.')
      }

      setEstimate(data)
    } catch (err) {
      setError(err.message || 'Something went wrong.')
    } finally {
      setSubmitting(false)
    }
  }

  const formatCurrency = (value) =>
    new Intl.NumberFormat('en-IN', {
      style: 'currency',
      currency: 'INR',
    }).format(Number(value || 0))

  if (loading) {
    return <div className="p-10 text-center">Loading estimate...</div>
  }

  if (error && !estimate) {
    return (
      <div className="min-h-screen bg-gray-100 flex items-center justify-center px-4">
        <div className="max-w-md rounded-xl bg-white p-8 text-center shadow">
          <h2 className="text-xl font-bold text-gray-800">
            Estimate Unavailable
          </h2>

          <p className="mt-3 text-gray-600">
            This estimate is no longer available for customer review.
            It may have been replaced by a newer version or its link may be invalid.
          </p>

          <p className="mt-3 text-sm text-gray-500">
            Please contact the workshop for the latest estimate.
          </p>
        </div>
      </div>
    )
  }

  if (!estimate) return null

  return (
    <div className="min-h-screen bg-gray-100 px-4 py-8">
      <div className="mx-auto max-w-3xl rounded-xl bg-white p-6 shadow">

        <div className="mb-6 border-b pb-5">
          <h1 className="text-2xl font-bold text-gray-800">
            Service Estimate
          </h1>

          <p className="mt-2 text-sm text-gray-500">
            Estimate: {estimate.estimate_number}
          </p>

          <p className="text-sm text-gray-500">
            Version: {estimate.version}
          </p>

          <p className="text-sm text-gray-500">
            Job Card: {estimate.job_card_number}
          </p>

          <p className="mt-3 font-semibold">
            Status: {estimate.status}
          </p>
        </div>

        <h2 className="mb-3 text-lg font-semibold">
          Estimate Items
        </h2>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="bg-gray-100">
              <tr>
                <th className="p-3">Description</th>
                <th className="p-3">Qty</th>
                <th className="p-3">Unit Price</th>
                <th className="p-3">Total</th>
              </tr>
            </thead>

            <tbody>
              {estimate.items?.map((item) => (
                <tr key={item.id} className="border-b">
                  <td className="p-3">{item.description}</td>
                  <td className="p-3">{item.quantity}</td>
                  <td className="p-3">
                    {formatCurrency(item.unit_price)}
                  </td>
                  <td className="p-3">
                    {formatCurrency(item.line_total)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <div className="ml-auto mt-6 max-w-xs space-y-2 text-sm">
          <div className="flex justify-between">
            <span>Subtotal</span>
            <span>{formatCurrency(estimate.subtotal)}</span>
          </div>

          <div className="flex justify-between">
            <span>Discount</span>
            <span>{formatCurrency(estimate.discount_total)}</span>
          </div>

          <div className="flex justify-between">
            <span>Tax</span>
            <span>{formatCurrency(estimate.tax_total)}</span>
          </div>

          <div className="flex justify-between border-t pt-3 text-lg font-bold">
            <span>Grand Total</span>
            <span>{formatCurrency(estimate.grand_total)}</span>
          </div>
        </div>

        {estimate.status === 'SENT' && (
          <div className="mt-8 border-t pt-5">
            <label
              htmlFor="customer-notes"
              className="mb-2 block font-semibold text-gray-700"
            >
              Remarks / Reason
            </label>

            <textarea
              id="customer-notes"
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
              rows={4}
              maxLength={1000}
              placeholder="Enter remarks (required when declining)..."
              className="w-full rounded-lg border border-gray-300 p-3 focus:border-blue-500 focus:outline-none"
              disabled={submitting}
            />

            <p className="mt-1 text-xs text-gray-500">
              Required when declining. Optional when approving.
            </p>

            {error && (
              <p className="mt-3 text-sm text-red-600">{error}</p>
            )}

            <div className="mt-4 flex flex-wrap gap-3">
              <button
                onClick={() => handleDecision('APPROVED')}
                disabled={submitting}
                className="rounded-lg bg-green-600 px-5 py-3 font-semibold text-white hover:bg-green-700 disabled:opacity-50"
              >
                {submitting ? 'Submitting...' : 'Approve Estimate'}
              </button>

              <button
                onClick={() => handleDecision('DECLINED')}
                disabled={submitting}
                className="rounded-lg bg-red-600 px-5 py-3 font-semibold text-white hover:bg-red-700 disabled:opacity-50"
              >
                {submitting ? 'Submitting...' : 'Decline Estimate'}
              </button>
            </div>
          </div>
        )}

        

        {estimate.status === 'DECLINED' && (
  <div className="mt-6 rounded-lg border border-red-200 bg-red-50 p-4">
    <h3 className="font-semibold text-red-700">
      Estimate Declined
    </h3>

    <p className="mt-2 text-sm text-gray-700">
      You have declined this estimate.
    </p>

    {estimate.customer_notes && (
      <p className="mt-3 text-sm text-gray-700">
        <strong>Your Remarks:</strong> {estimate.customer_notes}
      </p>
    )}

    {estimate.customer_decision_recorded_at && (
      <p className="mt-2 text-xs text-gray-500">
        Decision Date:{' '}
        {new Date(estimate.customer_decision_recorded_at).toLocaleString('en-IN')}
      </p>
    )}
  </div>
)}

{estimate.status === 'APPROVED' && (
  <div className="mt-6 rounded-lg border border-green-200 bg-green-50 p-4">
    <h3 className="font-semibold text-green-700">
      Estimate Approved
    </h3>

    <p className="mt-2 text-sm text-gray-700">
      You have approved this estimate.
    </p>

    {estimate.customer_notes && (
      <p className="mt-3 text-sm text-gray-700">
        <strong>Your Remarks:</strong> {estimate.customer_notes}
      </p>
    )}

    {estimate.customer_decision_recorded_at && (
      <p className="mt-2 text-xs text-gray-500">
        Decision Date:{' '}
        {new Date(estimate.customer_decision_recorded_at).toLocaleString('en-IN')}
      </p>
    )}
  </div>
)}

      </div>
    </div>
  )
}

export default PublicEstimate
