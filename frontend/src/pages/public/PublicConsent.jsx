
import { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'

const API_URL = '/api/workshop/public/consent/'

const formatCurrency = (value) =>
  new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR',
    maximumFractionDigits: 2,
  }).format(Number(value || 0))

const formatDate = (value) => {
  if (!value) return 'Not available'

  return new Date(value).toLocaleString('en-IN', {
    dateStyle: 'medium',
    timeStyle: 'short',
  })
}

export default function PublicConsent() {
  const { token } = useParams()

  const [data, setData] = useState(null)
  const [customerName, setCustomerName] = useState('')
  const [selectedIds, setSelectedIds] = useState([])
  const [loading, setLoading] = useState(true)
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    const fetchConsentRequest = async () => {
      try {
        setLoading(true)
        setError('')

        const response = await fetch(`${API_URL}${token}/`)
        const result = await response.json().catch(() => ({}))

        if (!response.ok) {
          throw new Error(
            result.detail || 'Unable to load this consent request.'
          )
        }

        setData(result)
        setCustomerName(result.customer?.name || '')
      } catch (err) {
        setError(err.message || 'Something went wrong.')
      } finally {
        setLoading(false)
      }
    }

    fetchConsentRequest()
  }, [token])

  const items = data?.items || []

  const pendingItems = items.filter(
    (item) => item.consent_status === 'PENDING'
  )

  const isCompleted =
    data?.consent_request?.status === 'COMPLETED'

  const toggleItem = (itemId) => {
    setSelectedIds((previous) =>
      previous.includes(itemId)
        ? previous.filter((id) => id !== itemId)
        : [...previous, itemId]
    )
  }

  const selectedTotal = pendingItems
    .filter((item) => selectedIds.includes(item.id))
    .reduce(
      (total, item) => total + Number(item.line_total || 0),
      0
    )

  const revisedTotal =
    Number(data?.totals?.current_approved_total || 0) +
    selectedTotal

  const handleSubmit = async (event) => {
    event.preventDefault()

    if (!customerName.trim()) {
      setError('Please enter your name before submitting.')
      return
    }

    if (
      !window.confirm(
        'Are you sure you want to submit your consent decisions? Selected items will be approved and unselected items will be declined.'
      )
    ) {
      return
    }

    try {
      setSubmitting(true)
      setError('')

      const response = await fetch(`${API_URL}${token}/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          customer_name: customerName.trim(),
          approved_item_ids: selectedIds,
        }),
      })

      const result = await response.json().catch(() => ({}))

      if (!response.ok) {
        throw new Error(
          result.consent ||
          result.detail ||
          result.approved_item_ids ||
          'Unable to submit your consent.'
        )
      }

      // Reload the same link to display saved decisions.
      const refreshResponse = await fetch(`${API_URL}${token}/`)
      const refreshedData = await refreshResponse.json().catch(() => ({}))

      if (!refreshResponse.ok) {
        throw new Error(
          refreshedData.detail ||
          'Consent was submitted, but the page could not refresh.'
        )
      }

      setData(refreshedData)
      setSelectedIds([])
    } catch (err) {
      setError(err.message || 'Something went wrong.')
    } finally {
      setSubmitting(false)
    }
  }

  if (loading) {
    return (
      <main className="min-h-screen bg-gray-50 flex items-center justify-center p-6">
        <p className="text-gray-600">
          Loading consent request...
        </p>
      </main>
    )
  }

  if (error && !data) {
    return (
      <main className="min-h-screen bg-gray-50 flex items-center justify-center p-6">
        <div className="w-full max-w-lg rounded-xl border bg-white p-6 text-center shadow-sm">
          <h1 className="text-xl font-semibold text-gray-900">
            Consent Link Unavailable
          </h1>
          <p className="mt-3 text-sm text-red-600">
            {error}
          </p>
        </div>
      </main>
    )
  }

  return (
    <main className="min-h-screen bg-gray-50 px-4 py-8">
      <div className="mx-auto max-w-3xl space-y-6">

        {/* Job and customer information */}
        <header className="rounded-xl border bg-white p-6 shadow-sm">
          <h1 className="text-2xl font-bold text-gray-900">
            Customer Consent
          </h1>

          <p className="mt-2 text-sm text-gray-600">
            Please review the additional work and parts listed below.
            {isCompleted
              ? ' Your submitted decisions are displayed below.'
              : ' Select the items you approve.'}
          </p>

          <div className="mt-5 grid gap-4 sm:grid-cols-2">
            <div>
              <p className="text-xs text-gray-500">Job Card</p>
              <p className="font-semibold text-gray-900">
                {data?.job_card?.job_card_number}
              </p>
            </div>

            <div>
              <p className="text-xs text-gray-500">Consent Round</p>
              <p className="font-semibold text-gray-900">
                {data?.consent_request?.round}
              </p>
            </div>

            <div>
              <p className="text-xs text-gray-500">Customer</p>
              <p className="font-semibold text-gray-900">
                {data?.customer?.name}
              </p>
            </div>

            <div>
              <p className="text-xs text-gray-500">Vehicle</p>
              <p className="font-semibold text-gray-900">
                {data?.vehicle?.registration_number}
              </p>
              <p className="text-sm text-gray-600">
                {data?.vehicle?.make} {data?.vehicle?.model}
                {' '}({data?.vehicle?.segment})
              </p>
            </div>
          </div>

          <p className="mt-4 text-xs text-gray-500">
            Link expires: {formatDate(data?.consent_request?.expires_at)}
          </p>
        </header>

        {/* Vehicle photos */}
        {data?.photos?.length > 0 && (
          <section className="rounded-xl border bg-white p-6 shadow-sm">
            <h2 className="text-lg font-semibold text-gray-900">
              Vehicle Photos
            </h2>

            <div className="mt-4 grid grid-cols-2 gap-3 sm:grid-cols-4">
              {data.photos.map((photo) => (
                <div key={photo.id}>
                  {photo.image && (
                    <img
                      src={photo.image}
                      alt={photo.photo_type || 'Vehicle photo'}
                      className="h-32 w-full rounded-lg border object-cover"
                    />
                  )}
                  <p className="mt-1 text-xs text-gray-500">
                    {photo.photo_type}
                  </p>
                </div>
              ))}
            </div>
          </section>
        )}

        {/* All work and parts with saved decisions */}
        <section className="rounded-xl border bg-white p-6 shadow-sm">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h2 className="text-lg font-semibold text-gray-900">
              Work & Parts
            </h2>

            <span className="rounded-full bg-yellow-100 px-3 py-1 text-xs font-medium text-yellow-800">
              {pendingItems.length} Pending
            </span>
          </div>

          <p className="mt-2 text-sm text-gray-500">
            {isCompleted
              ? 'Your decisions have been saved. This page is read-only.'
              : 'Select the items you approve. Unticked pending items will be declined.'}
          </p>

          <div className="mt-5 space-y-3">
            {items.map((item) => {
              const isPending = item.consent_status === 'PENDING'
              const isApproved = item.consent_status === 'APPROVED'

              return (
                <div
                  key={item.id}
                  className={`flex gap-3 rounded-lg border p-4 ${
                    isApproved
                      ? 'border-green-200 bg-green-50'
                      : isPending
                        ? 'border-gray-200'
                        : 'border-red-200 bg-red-50'
                  }`}
                >
                  {isPending && (
                    <input
                      type="checkbox"
                      checked={selectedIds.includes(item.id)}
                      onChange={() => toggleItem(item.id)}
                      className="mt-1 h-4 w-4"
                    />
                  )}

                  <div className="min-w-0 flex-1">
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="font-medium text-gray-900">
                        {item.description}
                      </span>

                      <span className="rounded bg-gray-100 px-2 py-0.5 text-xs text-gray-600">
                        {item.item_type === 'WORK' ? 'Work' : 'Part'}
                      </span>

                      <span
                        className={`rounded-full px-2 py-0.5 text-xs font-semibold ${
                          isApproved
                            ? 'bg-green-100 text-green-800'
                            : isPending
                              ? 'bg-yellow-100 text-yellow-800'
                              : 'bg-red-100 text-red-800'
                        }`}
                      >
                        {isApproved
                          ? 'ACCEPTED'
                          : isPending
                            ? 'PENDING'
                            : 'DECLINED'}
                      </span>
                    </div>

                    <div className="mt-2 grid grid-cols-2 gap-2 text-xs text-gray-500 sm:grid-cols-3">
                      <p>Quantity: {item.quantity}</p>
                      <p>
                        Unit price: {formatCurrency(item.unit_price)}
                      </p>
                      <p>
                        Discount: {formatCurrency(item.discount_amount)}
                      </p>
                    </div>

                    <p className="mt-2 font-semibold text-gray-900">
                      {formatCurrency(item.line_total)}
                    </p>
                  </div>
                </div>
              )
            })}
          </div>

          {items.length === 0 && (
            <p className="mt-4 text-sm text-gray-500">
              No items are available in this request.
            </p>
          )}
        </section>

        {/* Estimate summary */}
        <section className="rounded-xl border bg-white p-6 shadow-sm">
          <h2 className="text-lg font-semibold text-gray-900">
            Estimate Summary
          </h2>

          <div className="mt-4 space-y-3 text-sm">
            <div className="flex justify-between gap-4">
              <span className="text-gray-600">
                Current approved total
              </span>
              <span className="font-medium">
                {formatCurrency(data?.totals?.current_approved_total)}
              </span>
            </div>

            <div className="flex justify-between gap-4">
              <span className="text-gray-600">
                All pending items total
              </span>
              <span className="font-medium">
                {formatCurrency(data?.totals?.pending_total)}
              </span>
            </div>

            <div className="flex justify-between gap-4">
              <span className="text-gray-600">
                Revised total if all approved
              </span>
              <span className="font-medium">
                {formatCurrency(data?.totals?.revised_total_if_all_approved)}
              </span>
            </div>

            {!isCompleted && (
              <div className="border-t pt-3">
                <div className="flex justify-between gap-4">
                  <span className="font-semibold text-gray-900">
                    Total based on your selections
                  </span>
                  <span className="text-lg font-bold text-blue-700">
                    {formatCurrency(revisedTotal)}
                  </span>
                </div>
              </div>
            )}
          </div>
        </section>

        {/* Submit form: only pending requests */}
        {!isCompleted && pendingItems.length > 0 && (
          <form
            onSubmit={handleSubmit}
            className="rounded-xl border bg-white p-6 shadow-sm"
          >
            <h2 className="text-lg font-semibold text-gray-900">
              Submit Your Decision
            </h2>

            <div className="mt-4">
              <label
                htmlFor="customerName"
                className="mb-2 block text-sm font-medium text-gray-700"
              >
                Your name
              </label>

              <input
                id="customerName"
                type="text"
                maxLength={150}
                required
                value={customerName}
                onChange={(event) => setCustomerName(event.target.value)}
                className="w-full rounded-lg border border-gray-300 px-3 py-2 outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
                placeholder="Enter your name"
              />
            </div>

            <p className="mt-4 text-sm text-gray-500">
              Approved: {selectedIds.length} item(s).
              {' '}Declined: {pendingItems.length - selectedIds.length} item(s).
            </p>

            {error && (
              <p className="mt-4 rounded-lg bg-red-50 p-3 text-sm text-red-700">
                {error}
              </p>
            )}

            <button
              type="submit"
              disabled={submitting || pendingItems.length === 0}
              className="mt-5 w-full rounded-lg bg-blue-600 px-4 py-3 font-semibold text-white hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-50"
            >
              {submitting ? 'Submitting...' : 'Submit Consent'}
            </button>

            <p className="mt-3 text-center text-xs text-gray-500">
              Please review your selections carefully before submitting.
            </p>
          </form>
        )}

        {/* Completed request: read-only confirmation */}
        {isCompleted && (
          <section className="rounded-xl border bg-white p-6 text-center shadow-sm">
            <div className="text-lg font-semibold text-green-700">
              Consent Submitted Successfully
            </div>

            <p className="mt-2 text-sm text-gray-600">
              Your decisions are saved. You can reopen this link anytime to review them.
            </p>

            <p className="mt-2 text-xs text-gray-500">
              Submitted: {formatDate(data?.consent_request?.completed_at)}
            </p>
          </section>
        )}

      </div>
    </main>
  )
}
