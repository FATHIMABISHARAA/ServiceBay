
import { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'

function PublicEstimate() {
  const { publicToken } = useParams()

  const [estimate, setEstimate] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [submittingItemId, setSubmittingItemId] = useState(null)
  const [customerName, setCustomerName] = useState('')
  const [notes, setNotes] = useState('')

  const API_URL = `/api/workshop/public/estimates/${publicToken}/`

  useEffect(() => {
    const fetchEstimate = async () => {
      try {
        const response = await fetch(API_URL)
        const data = await response.json()

        if (!response.ok) {
          throw new Error(
            data.detail || 'Unable to load estimate.'
          )
        }

        setEstimate(data)
        setCustomerName(data.customer_name || '')
      } catch (err) {
        setError(err.message || 'Something went wrong.')
      } finally {
        setLoading(false)
      }
    }

    fetchEstimate()
  }, [API_URL])

  const handleDecision = async (item, decision) => {
    if (!customerName.trim()) {
      setError('Customer name is required.')
      return
    }

    const message =
      decision === 'APPROVED'
        ? `Approve "${item.description}"?`
        : `Decline "${item.description}"?`

    if (!window.confirm(message)) return

    setSubmittingItemId(item.id)
    setError('')

    try {
      const response = await fetch(API_URL, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          item_id: item.id,
          decision,
          customer_name: customerName.trim(),
          notes: notes.trim(),
        }),
      })

      const data = await response.json()

      if (!response.ok) {
        const errorMessage =
          data.detail ||
          data.decision?.[0] ||
          data.item_id?.[0] ||
          data.customer_name?.[0] ||
          'Unable to submit your decision.'

        throw new Error(errorMessage)
      }

      setEstimate(data)
      setNotes('')
    } catch (err) {
      setError(err.message || 'Something went wrong.')
    } finally {
      setSubmittingItemId(null)
    }
  }

  const formatCurrency = (value) =>
    new Intl.NumberFormat('en-IN', {
      style: 'currency',
      currency: 'INR',
    }).format(Number(value || 0))

  const formatDate = (value) =>
    new Date(value).toLocaleString('en-IN')

  const getItemDecision = (item) =>
    item.decision_logs?.[0] || null

  const allItemsDecided =
    estimate?.items?.length > 0 &&
    estimate.items.every(
      (item) => item.decision_logs?.length > 0
    )

  const approvedCount =
    estimate?.items?.filter(
      (item) => getItemDecision(item)?.decision === 'APPROVED'
    ).length || 0

  const declinedCount =
    estimate?.items?.filter(
      (item) => getItemDecision(item)?.decision === 'DECLINED'
    ).length || 0

  if (loading) {
    return (
      <div className="p-10 text-center">
        Loading estimate...
      </div>
    )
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

  const canDecide = estimate.status === 'SENT'

  return (
    <div className="min-h-screen bg-gray-100 px-4 py-8">
      <div className="mx-auto max-w-4xl rounded-xl bg-white p-6 shadow">

        {/* Estimate Header */}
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

          <p className="text-sm text-gray-500">
            Vehicle: {estimate.vehicle_make} {estimate.vehicle_model}
          </p>

          <p className="text-sm text-gray-500">
            Registration: {estimate.vehicle_registration}
          </p>

          <p className="mt-3 font-semibold">
            Status: {estimate.status}
          </p>
        </div>

        {/* Customer Decision Summary */}
        <div className="mb-6 rounded-lg border bg-gray-50 p-4">
          <h2 className="font-semibold text-gray-800">
            Customer Decision Summary
          </h2>

          <div className="mt-3 flex flex-wrap gap-4 text-sm">
            <span className="text-green-700">
              Approved: {approvedCount}
            </span>

            <span className="text-red-700">
              Declined: {declinedCount}
            </span>

            <span className="text-gray-600">
              Pending: {Math.max(
                (estimate.items?.length || 0) -
                  approvedCount -
                  declinedCount,
                0
              )}
            </span>
          </div>
        </div>

        {/* Customer Information */}
        {canDecide && (
          <div className="mb-6 border-b pb-5">
            <label
              htmlFor="customer-name"
              className="mb-2 block font-semibold text-gray-700"
            >
              Customer Name
            </label>

            <input
              id="customer-name"
              type="text"
              value={customerName}
              onChange={(e) => setCustomerName(e.target.value)}
              maxLength={150}
              disabled={submittingItemId !== null}
              className="w-full rounded-lg border border-gray-300 p-3 focus:border-blue-500 focus:outline-none"
            />

            <label
              htmlFor="customer-notes"
              className="mb-2 mt-4 block font-semibold text-gray-700"
            >
              Remarks (Optional)
            </label>

            <textarea
              id="customer-notes"
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
              rows={3}
              maxLength={1000}
              placeholder="Enter any remarks about your decisions..."
              disabled={submittingItemId !== null}
              className="w-full rounded-lg border border-gray-300 p-3 focus:border-blue-500 focus:outline-none"
            />

            <p className="mt-1 text-xs text-gray-500">
              Your remarks will be recorded with the next item decision.
            </p>
          </div>
        )}

        {/* Estimate Items */}
        <h2 className="mb-4 text-lg font-semibold">
          Estimate Items
        </h2>

        {estimate.items?.length > 0 ? (
          <div className="space-y-4">
            {estimate.items.map((item) => {
              const decisionLog = getItemDecision(item)
              const isSubmitting = submittingItemId === item.id

              return (
                <div
                  key={item.id}
                  className="rounded-lg border border-gray-200 p-4"
                >
                  <div className="flex flex-wrap items-start justify-between gap-3">
                    <div>
                      <span className="text-xs font-semibold uppercase text-gray-500">
                        {item.item_type}
                      </span>

                      <h3 className="mt-1 font-semibold text-gray-800">
                        {item.description}
                      </h3>
                    </div>

                    {decisionLog ? (
                      <span
                        className={`rounded-full px-3 py-1 text-xs font-semibold ${
                          decisionLog.decision === 'APPROVED'
                            ? 'bg-green-100 text-green-700'
                            : 'bg-red-100 text-red-700'
                        }`}
                      >
                        {decisionLog.decision}
                      </span>
                    ) : (
                      <span className="rounded-full bg-yellow-100 px-3 py-1 text-xs font-semibold text-yellow-700">
                        PENDING
                      </span>
                    )}
                  </div>

                  <div className="mt-4 grid grid-cols-2 gap-3 text-sm sm:grid-cols-4">
                    <div>
                      <p className="text-gray-500">Quantity</p>
                      <p className="font-medium">{item.quantity}</p>
                    </div>

                    <div>
                      <p className="text-gray-500">Unit Price</p>
                      <p className="font-medium">
                        {formatCurrency(item.unit_price)}
                      </p>
                    </div>

                    <div>
                      <p className="text-gray-500">Discount</p>
                      <p className="font-medium">
                        {formatCurrency(item.discount_amount)}
                      </p>
                    </div>

                    <div>
                      <p className="text-gray-500">Line Total</p>
                      <p className="font-semibold">
                        {formatCurrency(item.line_total)}
                      </p>
                    </div>
                  </div>

                  {decisionLog && (
                    <div className="mt-4 rounded-lg bg-gray-50 p-3 text-sm">
                      <p>
                        <strong>Customer:</strong>{' '}
                        {decisionLog.customer_name}
                      </p>

                      {decisionLog.notes && (
                        <p className="mt-1">
                          <strong>Remarks:</strong>{' '}
                          {decisionLog.notes}
                        </p>
                      )}

                      <p className="mt-1 text-xs text-gray-500">
                        Recorded: {formatDate(decisionLog.recorded_at)}
                      </p>
                    </div>
                  )}

                  {canDecide && !decisionLog && (
                    <div className="mt-4 flex flex-wrap gap-3">
                      <button
                        onClick={() => handleDecision(item, 'APPROVED')}
                        disabled={submittingItemId !== null}
                        className="rounded-lg bg-green-600 px-4 py-2 font-semibold text-white hover:bg-green-700 disabled:opacity-50"
                      >
                        {isSubmitting ? 'Submitting...' : 'Approve Item'}
                      </button>

                      <button
                        onClick={() => handleDecision(item, 'DECLINED')}
                        disabled={submittingItemId !== null}
                        className="rounded-lg bg-red-600 px-4 py-2 font-semibold text-white hover:bg-red-700 disabled:opacity-50"
                      >
                        {isSubmitting ? 'Submitting...' : 'Decline Item'}
                      </button>
                    </div>
                  )}
                </div>
              )
            })}
          </div>
        ) : (
          <p className="rounded-lg bg-gray-50 p-4 text-sm text-gray-600">
            No estimate items are available.
          </p>
        )}

        {/* Estimate Totals */}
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

        {/* Error Message */}
        {error && (
          <p className="mt-5 rounded-lg bg-red-50 p-3 text-sm text-red-700">
            {error}
          </p>
        )}

        {/* Completion Message */}
        {allItemsDecided && (
          <div className="mt-8 rounded-lg border border-green-200 bg-green-50 p-4">
            <h3 className="font-semibold text-green-800">
              All Item Decisions Recorded
            </h3>

            <p className="mt-2 text-sm text-gray-700">
              Thank you. Your decisions for all estimate items have been recorded.
            </p>

            <p className="mt-2 text-sm text-gray-700">
              Approved items: {approvedCount} | Declined items: {declinedCount}
            </p>
          </div>
        )}

        {/* Final Estimate Status */}
        {!canDecide && (
          <div className="mt-8 rounded-lg border bg-gray-50 p-4">
            <h3 className="font-semibold text-gray-800">
              Estimate Review Status
            </h3>

            <p className="mt-2 text-sm text-gray-700">
              This estimate is no longer accepting customer decisions.
              Please contact the workshop if you need assistance.
            </p>
          </div>
        )}

      </div>
    </div>
  )
}

export default PublicEstimate
