
import { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'

function PublicEstimate() {
  const { publicToken } = useParams()

  const [estimate, setEstimate] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [submitting, setSubmitting] = useState(false)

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
        body: JSON.stringify({ decision }),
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
      <div className="p-10 text-center text-red-600">
        {error}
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
                  <td className="p-3">
                    {item.description}
                  </td>
                  <td className="p-3">
                    {item.quantity}
                  </td>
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

        {error && (
          <p className="mt-5 text-sm text-red-600">{error}</p>
        )}

        {estimate.status === 'SENT' && (
          <div className="mt-8 flex flex-wrap gap-3 border-t pt-5">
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
        )}

        {estimate.status === 'APPROVED' && (
          <p className="mt-6 font-semibold text-green-700">
            You have approved this estimate.
          </p>
        )}

        {estimate.status === 'DECLINED' && (
          <p className="mt-6 font-semibold text-red-700">
            You have declined this estimate.
          </p>
        )}

      </div>
    </div>
  )
}

export default PublicEstimate
