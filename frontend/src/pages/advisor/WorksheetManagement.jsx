
import { useCallback, useEffect, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { getDuplicatePackageServices } from '../../utils/servicePackageUtils'
import {
  ArrowLeft,
  Plus,
  ClipboardList,
  Package,
  CheckCircle,
  FileText,
  RefreshCw,
} from 'lucide-react'
import api from '../../api/axios'

const WorksheetManagement = () => {
  const { jobCardId } = useParams()
  const navigate = useNavigate()

  const [workItems, setWorkItems] = useState([])
  const [partItems, setPartItems] = useState([])
  const [repairReviewNotes, setRepairReviewNotes] = useState({})
  const [repairReviewSavingKey, setRepairReviewSavingKey] = useState(null)
  const [serviceItems, setServiceItems] = useState([])
  const [parts, setParts] = useState([])
  const [servicePackages, setServicePackages] = useState([])
  const [packageItems, setPackageItems] = useState([])
  const [selectedPackage, setSelectedPackage] = useState('')
  const [duplicatePackageWarning, setDuplicatePackageWarning] = useState(null)
  const [jobCard, setJobCard] = useState(null)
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
  const [consentChannels, setConsentChannels] = useState({})
  const [consentingPeople, setConsentingPeople] = useState({})
  const [consentLink, setConsentLink] = useState('')
  const [generatingConsentLink, setGeneratingConsentLink] = useState(false)
  const [reviewSelections, setReviewSelections] = useState({})

  
  const loadData = useCallback(async (showLoading = true) => {
    if (showLoading) {
      setLoading(true)
    }

    try {
      const [
        workResponse,
        partResponse,
        serviceResponse,
        catalogPartResponse,
        jobCardResponse,
        packageResponse,
        packageItemResponse,
      ] = await Promise.all([
        api.get(`/workshop/job-cards/${jobCardId}/work-items/`),
        api.get(`/workshop/job-cards/${jobCardId}/part-items/`),
        api.get('/workshop/service-items/'),
        api.get('/workshop/parts/'),
        api.get(`/workshop/job-cards/${jobCardId}/`),
        api.get('/workshop/service-packages/'),
        api.get('/workshop/service-package-items/'),
      ])

      setWorkItems(workResponse.data.results || workResponse.data)
      setPartItems(partResponse.data.results || partResponse.data)
      setJobCard(jobCardResponse.data)

      setServiceItems(
        (serviceResponse.data.results || serviceResponse.data)
          .filter((item) => item.is_active)
      )

      setParts(
        (catalogPartResponse.data.results || catalogPartResponse.data)
          .filter((item) => item.is_active)
      )

      setServicePackages(
        (packageResponse.data.results || packageResponse.data)
          .filter((item) => item.is_active)
      )

      setPackageItems(
        (packageItemResponse.data.results || packageItemResponse.data)
          .filter((item) => item.is_active)
      )

      setError('')
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Unable to load worksheet information.'
      )
    } finally {
      setLoading(false)
    }
  }, [jobCardId])

  const markTechnicianWorkReviewed = async () => {
    try {
      setSubmitting(true)
      setError('')
      setSuccess('')

      await api.post(
        `/workshop/job-cards/${jobCardId}/technician-review/`,
        {}
      )

      setSuccess('Technician inspection reviewed successfully.')
      await loadData()
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        JSON.stringify(
          err.response?.data || 'Unable to review technician inspection.'
        )
      )
    } finally {
      setSubmitting(false)
    }
  }

  useEffect(() => {
    let cancelled = false

    Promise.resolve().then(() => {
      if (!cancelled) {
        loadData(false)
      }
    })

    return () => {
      cancelled = true
    }
  }, [loadData]) 

  const findDuplicatePackageServices = () =>
    getDuplicatePackageServices(
      workItems,
      packageItems,
      selectedPackage
    )
  
  const applyServicePackage = async () => {
    const selected = servicePackages.find(
      (item) => String(item.id) === String(selectedPackage)
    )

    if (!selected) {
      setError('Please select a service package.')
      return
    }

    const items = packageItems.filter(
      (item) => String(item.service_package) === String(selected.id)
    )

    if (items.length === 0) {
      setError('This package has no active service items.')
      return
    }

    const duplicates = findDuplicatePackageServices()

    if (duplicates.length > 0) {
      setDuplicatePackageWarning(duplicates)
      setError('')
      return
    }

    setDuplicatePackageWarning(null)

    try {
      setSubmitting(true)
      setError('')
      setSuccess('')

      const response = await api.post(
        `/workshop/job-cards/${jobCardId}/apply-service-package/`,
        {
          service_package: Number(selectedPackage),
        }
      )

      const appliedCount = response.data.applied_count

      setSelectedPackage('')
      setDuplicatePackageWarning(null)

      setSuccess(
        `${selected.name}: ${appliedCount} service items added to the worksheet.`
      )

      await loadData()
    } catch (err) {
      setError(
        JSON.stringify(
          err.response?.data || 'Unable to apply service package.'
        )
      )

      await loadData()
    } finally {
      setSubmitting(false)
    }
  }

  const addSuggestedService = async (serviceItemId, serviceName) => {
    try {
      setSubmitting(true)
      setError('')
      setSuccess('')

      await api.post(
        `/workshop/job-cards/${jobCardId}/work-items/`,
        {
          service_item: Number(serviceItemId),
          quantity: '1',
          discount_amount: '0',
        }
      )

      setSuccess(`${serviceName} added successfully.`)
      await loadData()
    } catch (err) {
      setError(
        JSON.stringify(
          err.response?.data || 'Unable to add suggested service.'
        )
      )
    } finally {
      setSubmitting(false)
    }
  }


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
    const key = `${itemType}-${itemId}`
    const consentChannel = consentChannels[key] || 'PHONE'
    const consentingPerson = (consentingPeople[key] || '').trim()

    if (!consentingPerson) {
      setError('Please enter the name of the person giving consent.')
      return
    }

    try {
      setSubmitting(true)
      setError('')
      setSuccess('')

      await api.post(
        `/workshop/job-cards/${jobCardId}/${itemType}/${itemId}/consent/`,
        {
          decision,
          notes: consentNotes[key] || '',
          consent_channel: consentChannel,
          consenting_person: consentingPerson,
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
  const toggleOptionalKitPart = async (item) => {
    const nextSelection = !item.is_selected

    try {
      setSubmitting(true)
      setError('')
      setSuccess('')

      await api.patch(
        `/workshop/job-cards/${jobCardId}/part-items/${item.id}/selection/`,
        {
          is_selected: nextSelection,
        }
      )

      setSuccess(
        `${item.part_name}: ${
          nextSelection ? 'included' : 'excluded'
        } in the worksheet.`
      )

      await loadData()
    } catch (err) {
      setError(
        JSON.stringify(
          err.response?.data ||
          'Unable to update optional part selection.'
        )
      )
    } finally {
      setSubmitting(false)
    }
  }
  const reviewTechnicianFinding = async (itemId) => {
    const serviceItemId = reviewSelections[itemId]

    if (!serviceItemId) {
      setError('Please select a catalogue service for this finding.')
      return
    }

    try {
      setSubmitting(true)
      setError('')
      setSuccess('')

      await api.post(
        `/workshop/job-cards/${jobCardId}/work-items/${itemId}/review/`,
        {
          service_item_id: Number(serviceItemId),
        }
      )

      setSuccess(
        'Technician finding reviewed and assigned to a catalogue service. Customer consent is still pending.'
      )

      setReviewSelections((previous) => ({
        ...previous,
        [itemId]: '',
      }))

      await loadData()
    } catch (err) {
      setError(
        JSON.stringify(
          err.response?.data || 'Unable to review technician finding.'
        )
      )
    } finally {
      setSubmitting(false)
    }
  }

  const generateConsentLink = async () => {
    const confirmed = window.confirm(
      'Generate the initial estimate using all priced work items and selected parts? The customer will review and approve or decline each item separately.'
    )

    if (!confirmed) return

    try {
      setGeneratingConsentLink(true)
      setError('')
      setSuccess('')
      setConsentLink('')

      const response = await api.post(
        `/workshop/job-cards/${jobCardId}/consent-requests/`
      )

      const backendUrl = response.data.public_url
      const token = new URL(backendUrl).pathname.split('/').filter(Boolean).pop()

      if (!token) {
        throw new Error('Unable to retrieve the customer consent token.')
      }

      const frontendUrl =
        `${window.location.origin}/public/consent/${token}`

      setConsentLink(frontendUrl)
      setSuccess(
        `Customer consent link generated successfully. ${response.data.pending_items_count} pending item(s) included.`
      )
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        JSON.stringify(err.response?.data || err.message || 'Unable to generate consent link.')
      )
    } finally {
      setGeneratingConsentLink(false)
    }
  }

  const reviewRepairItem = async (itemType, itemId, decision) => {
    const key = `${itemType}-${itemId}`
    const reviewNotes = (repairReviewNotes[key] || '').trim()

    if (decision === 'NEEDS_REWORK' && !reviewNotes) {
      setError('Please explain why this repair needs rework.')
      return
    }

    try {
      setRepairReviewSavingKey(key)
      setError('')
      setSuccess('')

      await api.post(
        `/workshop/job-cards/${jobCardId}/repair-items/${itemType}/${itemId}/review/`,
        {
          decision,
          repair_review_notes: reviewNotes,
        }
      )

      setSuccess(
        decision === 'VERIFIED'
          ? 'Repair item verified successfully.'
          : 'Repair item returned to the technician for rework.'
      )

      setRepairReviewNotes((previous) => ({
        ...previous,
        [key]: '',
      }))

      await loadData()
    } catch (err) {
      setError(
        JSON.stringify(
          err.response?.data || 'Unable to review repair item.'
        )
      )
    } finally {
      setRepairReviewSavingKey(null)
    }
  }

  const copyConsentLink = async () => {
    try {
      await navigator.clipboard.writeText(consentLink)
      setSuccess('Customer consent link copied successfully.')
    } catch {
      setError('Unable to copy the link. Please copy it manually.')
    }
  }

  const shareConsentOnWhatsApp = () => {
    let phone = (jobCard?.customer_phone || '').replace(/\D/g, '')

    if (phone.length === 10) {
      phone = `91${phone}`
    }

    if (!consentLink) {
      setError('Please generate the customer consent link first.')
      return
    }

    if (!phone) {
      setError('Customer phone number is not available.')
      return
    }

    const message = [
      `Hello ${jobCard?.customer_name || 'Customer'},`,
      '',
      'Please review the pending work and parts for your vehicle and provide your approval using this secure link:',
      consentLink,
      '',
      'Thank you.',
    ].join('\n')

    const whatsappUrl =
      `https://wa.me/${phone}?text=${encodeURIComponent(message)}`

    window.open(whatsappUrl, '_blank', 'noopener,noreferrer')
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
        <div className="grid gap-3 sm:grid-cols-2">
          <select
            value={consentChannels[`${itemType}-${item.id}`] || 'PHONE'}
            onChange={(e) =>
              setConsentChannels((previous) => ({
                ...previous,
                [`${itemType}-${item.id}`]: e.target.value,
              }))
            }
            className="rounded-lg border border-gray-300 p-2 text-sm"
          >
            <option value="PHONE">Phone</option>
            <option value="WHATSAPP">WhatsApp</option>
            <option value="IN_PERSON">In Person</option>
          </select>

  <input
    type="text"
    required
    maxLength={150}
    value={consentingPeople[`${itemType}-${item.id}`] || ''}
    onChange={(e) =>
      setConsentingPeople((previous) => ({
        ...previous,
        [`${itemType}-${item.id}`]: e.target.value,
      }))
    }
    placeholder="Name of consenting person"
    className="rounded-lg border border-gray-300 p-2 text-sm"
  />
</div>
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

  const renderItem = (item, itemType) => {
    const isUnreviewedFinding =
      itemType === 'work' &&
      item.source === 'ADDITIONAL' &&
      !item.service_item

    const reviewableServiceItems = serviceItems.filter((service) =>
      service.vehicle_prices?.some(
        (price) =>
          String(price.vehicle_segment) ===
          String(jobCard?.vehicle_segment)
      )
    )

    return (
      <div
        key={item.id}
        className={`rounded-xl border p-4 ${
          itemType === 'part' &&
          item.is_optional_kit_part &&
          !item.is_selected
            ? 'border-gray-300 bg-gray-50 opacity-75'
            : 'border-gray-200 bg-white'
        }`}
      >
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div>
            <h4 className="font-semibold text-gray-900">
              {item.service_item_name || item.part_name}
            </h4>

            {itemType === 'part' && item.is_kit_part && (
              <>
                <span className="mt-2 inline-block rounded-full bg-purple-100 px-2 py-1 text-xs font-medium text-purple-800">
                  {item.is_optional_kit_part
                    ? 'Optional Kit Part'
                    : 'Required Kit Part'}
                </span>

                {item.is_optional_kit_part && !item.is_selected && (
                  <span className="mt-2 ml-2 inline-block rounded-full bg-gray-200 px-2 py-1 text-xs font-medium text-gray-700">
                    Not included in totals
                  </span>
                )}
              </>
            )}

            {itemType === 'part' && !item.is_kit_part && (
              <span className="mt-2 inline-block rounded-full bg-gray-100 px-2 py-1 text-xs font-medium text-gray-700">
                Manually Added Part
              </span>
            )}

            <p className="text-sm text-gray-500">
              Code: {item.service_item_code || item.part_code || '-'}
            </p>

            <p className="mt-1 text-sm text-gray-600">
              Quantity: {item.quantity}
            </p>

            <p className="text-sm text-gray-600">
              Discount: {'\u20B9'}{item.discount_amount}
            </p>

            {item.source === 'ADDITIONAL' && (
              <span className="mt-2 inline-block rounded-full bg-blue-100 px-2 py-1 text-xs font-medium text-blue-800">
                Technician Finding
              </span>
            )}

            {item.added_by_name && (
              <p className="mt-1 text-xs text-gray-500">
                Added by: {item.added_by_name}
              </p>
            )}
          </div>

          <span
            className={`rounded-full px-3 py-1 text-xs font-semibold ${getStatusStyle(item.consent_status)}`}
          >
            {item.consent_status}
          </span>
        </div>

        {itemType === 'part' &&
          item.is_optional_kit_part && (
            <div className="mt-4 rounded-lg border border-blue-200 bg-blue-50 p-3">
              <label className="flex items-center gap-2 text-sm font-medium text-gray-800">
                <input
                  type="checkbox"
                  checked={Boolean(item.is_selected)}
                  disabled={
                    submitting ||
                    item.consent_status !== 'PENDING'
                  }
                  onChange={() => toggleOptionalKitPart(item)}
                  className="h-4 w-4 rounded border-gray-300"
                />
                {item.is_selected
                  ? 'Include optional part (selected)'
                  : 'Include optional part (not selected)'}
              </label>

              <p className="mt-1 text-xs text-gray-600">
                {item.consent_status === 'PENDING'
                  ? 'Choose whether this optional part should be included before requesting customer consent.'
                  : 'Selection is locked because the parent service has received a consent decision.'}
              </p>
            </div>
          )}

        {isUnreviewedFinding && (
          <div className="mt-4 rounded-lg border border-amber-200 bg-amber-50 p-3">
            <p className="font-semibold text-amber-900">
              Advisor review required
            </p>

            <p className="mt-1 text-sm text-amber-800">
              Match this technician finding to an active catalogue service
              before recording customer consent.
            </p>

            <div className="mt-3 flex flex-col gap-2 sm:flex-row">
              <select
                value={reviewSelections[item.id] || ''}
                onChange={(e) =>
                  setReviewSelections((previous) => ({
                    ...previous,
                    [item.id]: e.target.value,
                  }))
                }
                disabled={submitting}
                className="min-w-0 flex-1 rounded-lg border border-gray-300 bg-white p-2 text-sm"
              >
                <option value="">Select matching service</option>

                {reviewableServiceItems.map((service) => {
                  const price = service.vehicle_prices?.find(
                    (entry) =>
                      String(entry.vehicle_segment) ===
                      String(jobCard?.vehicle_segment)
                  )

                  return (
                    <option key={service.id} value={service.id}>
                      {service.name} {'\u2014'} {'\u20B9'}{price?.labour_rate}
                    </option>
                  )
                })}
              </select>

              <button
                type="button"
                onClick={() => reviewTechnicianFinding(item.id)}
                disabled={
                  submitting ||
                  !reviewSelections[item.id] ||
                  reviewableServiceItems.length === 0
                }
                className="rounded-lg bg-amber-700 px-4 py-2 text-sm font-medium text-white disabled:opacity-50"
              >
                {submitting ? 'Reviewing...' : 'Assign Service'}
              </button>
            </div>

            {reviewableServiceItems.length === 0 && (
              <p className="mt-2 text-sm text-red-700">
                No active catalogue services have a price for this vehicle
                segment. Configure a service price first.
              </p>
            )}
          </div>
        )}

        {item.repair_status && (
          <div className="mt-4 rounded-lg border border-blue-200 bg-blue-50 p-3">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <p className="text-sm font-semibold text-gray-800">
                Repair Progress
              </p>

              <span className="rounded-full bg-white px-3 py-1 text-xs font-semibold text-blue-800">
                {item.repair_status.replaceAll('_', ' ')}
              </span>
            </div>

            {item.repair_completion_notes && (
              <p className="mt-2 text-sm text-gray-700">
                <strong>Technician notes:</strong> {item.repair_completion_notes}
              </p>
            )}

            {item.repair_status === 'SUBMITTED' && (
              <div className="mt-3 space-y-3">
                <textarea
                  rows={2}
                  maxLength={2000}
                  value={repairReviewNotes[`${itemType}-${item.id}`] || ''}
                  onChange={(e) =>
                    setRepairReviewNotes((previous) => ({
                      ...previous,
                      [`${itemType}-${item.id}`]: e.target.value,
                    }))
                  }
                  placeholder="Review notes (required when returning for rework)"
                  className="w-full rounded-lg border border-gray-300 bg-white p-2 text-sm"
                />

                <div className="flex flex-wrap gap-2">
                  <button
                    type="button"
                    disabled={repairReviewSavingKey === `${itemType}-${item.id}`}
                    onClick={() => reviewRepairItem(itemType, item.id, 'VERIFIED')}
                    className="rounded-lg bg-green-600 px-3 py-2 text-sm font-medium text-white disabled:opacity-50"
                  >
                    {repairReviewSavingKey === `${itemType}-${item.id}` ? 'Saving...' : 'Verify Repair'}
                  </button>

                  <button
                    type="button"
                    disabled={repairReviewSavingKey === `${itemType}-${item.id}`}
                    onClick={() => reviewRepairItem(itemType, item.id, 'NEEDS_REWORK')}
                    className="rounded-lg bg-amber-600 px-3 py-2 text-sm font-medium text-white disabled:opacity-50"
                  >
                    Return for Rework
                  </button>
                </div>
              </div>
            )}

            {item.repair_status === 'VERIFIED' && (
              <p className="mt-2 text-sm font-medium text-green-700">
                Repair verified.
              </p>
            )}

            {item.repair_status === 'NEEDS_REWORK' && (
              <p className="mt-2 text-sm text-amber-800">
                Returned for rework. Technician can restart this repair.
                {item.repair_review_notes && (
                  <> Advisor note: {item.repair_review_notes}</>
                )}
              </p>
            )}
          </div>
        )}

        {!isUnreviewedFinding &&
          renderConsentActions(itemType, item)}
      </div>
    )
  }
  const countablePartItems = partItems.filter(
    (item) => !item.is_kit_part || item.is_selected
  )

  const countableItems = [
    ...workItems,
    ...countablePartItems,
  ]

  const approvedCount = countableItems.filter(
    (item) => item.consent_status === 'APPROVED'
  ).length

  const pendingCount = countableItems.filter(
    (item) => item.consent_status === 'PENDING'
  ).length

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
            Back to Job Card List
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


      <section className="rounded-xl border border-blue-200 bg-blue-50 p-5">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h2 className="text-lg font-semibold text-gray-900">
              Customer Consent Link
            </h2>
            <p className="mt-1 text-sm text-gray-600">
              Generate a secure link so the customer can review and approve
              pending work and parts without logging in.
            </p>
          </div>

          <button
            type="button"
            onClick={generateConsentLink}
            disabled={generatingConsentLink || submitting || pendingCount === 0}
            className="rounded-lg bg-blue-600 px-4 py-2.5 text-sm font-medium text-white hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-50"
          >
            {generatingConsentLink
              ? 'Generating...'
              : 'Generate Consent Link'}
          </button>
        </div>

        {pendingCount === 0 && (
          <p className="mt-3 text-sm text-gray-500">
            No pending items available for customer consent.
          </p>
        )}

        {consentLink && (
          <div className="mt-4 rounded-lg border bg-white p-3">
            <p className="mb-2 text-sm font-medium text-gray-700">
              Customer-facing link
            </p>

            <div className="flex flex-col gap-2 sm:flex-row">
              <input
                type="text"
                readOnly
                value={consentLink}
                className="min-w-0 flex-1 rounded-lg border bg-gray-50 p-2 text-sm"
              />

              <button
                type="button"
                onClick={copyConsentLink}
                className="rounded-lg bg-gray-800 px-4 py-2 text-sm font-medium text-white hover:bg-gray-900"
              >
                Copy Link
              </button>

              <button
                type="button"
                onClick={shareConsentOnWhatsApp}
                disabled={!jobCard?.customer_phone}
                className="rounded-lg bg-green-600 px-4 py-2 text-sm font-medium text-white hover:bg-green-700 disabled:cursor-not-allowed disabled:opacity-50"
              >
                Share via WhatsApp
              </button>
            </div>
          </div>
        )}
      </section>
      
      <section className="rounded-xl border bg-white p-5">
        <h2 className="mb-4 flex items-center gap-2 text-lg font-semibold">
          <Package size={20} />
          Apply Service Package
        </h2>

        {servicePackages.length === 0 ? (
          <p className="text-sm text-gray-500">
            No active service packages available.
          </p>
        ) : (
          <>
            <select
              value={selectedPackage}
              onChange={(e) => {
                setSelectedPackage(e.target.value)
                setDuplicatePackageWarning(null)
              }}
              className="mb-4 w-full rounded-lg border p-3"
            >
              <option value="">Select service package</option>

              {servicePackages.map((item) => (
                <option key={item.id} value={item.id}>
                  {item.name}
                </option>
              ))}
            </select>

            {selectedPackage && (
              <div className="mb-4 rounded-lg bg-gray-50 p-4">
                <h3 className="mb-2 font-medium">
                  Included Services
                </h3>

                {packageItems.filter(
                  (item) =>
                    String(item.service_package) === String(selectedPackage)
                ).length === 0 ? (
                  <p className="text-sm text-gray-500">
                    No active services found in this package.
                  </p>
                ) : (
                  <ul className="space-y-2">
                    {packageItems
                      .filter(
                        (item) =>
                          String(item.service_package) === String(selectedPackage)
                      )
                      .map((item) => (
                        <li
                          key={item.id}
                          className="flex justify-between text-sm"
                        >
                          <span>{item.service_item_name}</span>
                          <span className="font-medium">
                            Qty: {item.quantity}
                          </span>
                        </li>
                      ))}
                  </ul>
                )}
              </div>
            )}

                        
            {duplicatePackageWarning && (
              <div className="mb-4 rounded-lg border border-amber-300 bg-amber-50 p-4">
                <h3 className="font-semibold text-amber-800">
                  Package cannot be applied
                </h3>

                <p className="mt-1 text-sm text-amber-700">
                  These services are already present in the worksheet.
                  Remove the existing services before applying this package.
                </p>

                <ul className="mt-2 list-disc pl-5 text-sm text-amber-800">
                  {duplicatePackageWarning.map((item) => (
                    <li key={item.id}>{item.service_item_name}</li>
                  ))}
                </ul>

                <button
                  type="button"
                  onClick={() => setDuplicatePackageWarning(null)}
                  disabled={submitting}
                  className="mt-3 rounded-lg border border-amber-400 px-4 py-2 text-sm font-medium text-amber-800 hover:bg-amber-100 disabled:opacity-50"
                >
                  Dismiss
                </button>
              </div>
            )}


            <button
              type="button"
              onClick={applyServicePackage}
              disabled={
                submitting ||
                !selectedPackage ||
                !packageItems.some(
                  (item) =>
                    String(item.service_package) === String(selectedPackage)
                )
              }
              className="flex w-full items-center justify-center gap-2 rounded-lg bg-indigo-600 p-3 text-white hover:bg-indigo-700 disabled:cursor-not-allowed disabled:opacity-50"
            >
              <Plus size={18} />
              Apply Package
            </button>
          </>
        )}
      </section>

      {jobCard?.suggested_services?.length > 0 && (
        <section className="rounded-xl border border-amber-200 bg-amber-50 p-5">
          <h2 className="text-lg font-semibold text-gray-900">
            Suggested Services
          </h2>

          <p className="mt-1 text-sm text-gray-600">
            Recommendations based on the customer's selected complaints.
            Choose a service to add it to the worksheet.
          </p>

          <div className="mt-4 space-y-3">
            {jobCard.suggested_services.map((service) => (
              <div
                key={service.service_item_id}
                className="flex flex-col justify-between gap-3 rounded-lg border bg-white p-3 sm:flex-row sm:items-center"
              >
                <div>
                  <p className="font-medium text-gray-900">
                    {service.name}
                  </p>

                  {service.malayalam_name && (
                    <p className="text-sm text-gray-500">
                      {service.malayalam_name}
                    </p>
                  )}

                  <p className="mt-1 text-sm text-gray-600">
                    Suggested for: {service.complaint_name}
                  </p>

                  <p className="text-sm font-medium text-gray-700">
                    Labour rate: ₹{service.labour_rate}
                  </p>
                </div>

                <button
                  type="button"
                  onClick={() =>
                    addSuggestedService(
                      service.service_item_id,
                      service.name
                    )
                  }
                  disabled={submitting}
                  className="flex shrink-0 items-center justify-center gap-2 rounded-lg bg-amber-600 px-4 py-2 text-sm font-medium text-white hover:bg-amber-700 disabled:cursor-not-allowed disabled:opacity-50"
                >
                  <Plus size={16} />
                  Add Service
                </button>
              </div>
            ))}
          </div>
        </section>
      )}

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
        {jobCard?.technician_status && (
          <section className="rounded-xl border border-indigo-200 bg-indigo-50 p-5">
            <div className="flex flex-wrap items-center justify-between gap-4">
              <div>
                <h2 className="font-semibold text-indigo-900">
                  Technician Inspection Review
                </h2>

                <p className="mt-1 text-sm text-indigo-700">
                  Status: {jobCard.technician_status.replace(/_/g, ' ')}
                </p>

                {jobCard.technician_submitted_at && (
                  <p className="mt-1 text-xs text-indigo-600">
                    Submitted: {new Date(jobCard.technician_submitted_at).toLocaleString()}
                  </p>
                )}
              </div>

              {jobCard.technician_status === 'SUBMITTED' && (
                <button
                  type="button"
                  onClick={markTechnicianWorkReviewed}
                  disabled={submitting}
                  className="rounded-lg bg-indigo-600 px-4 py-2 text-sm font-semibold text-white hover:bg-indigo-700 disabled:opacity-50"
                >
                  {submitting ? 'Processing...' : 'Mark Technician Work Reviewed'}
                </button>
              )}
            </div>

            {jobCard.technician_status === 'SUBMITTED' && (
              <p className="mt-3 text-sm text-indigo-700">
                Review all technician findings and assign the appropriate catalogue services before completing this review.
              </p>
            )}

            {jobCard.technician_status === 'REVIEWED' && (
              <p className="mt-3 text-sm font-medium text-green-700">
                Technician inspection has been reviewed.
              </p>
            )}
          </section>
        )}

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
              All priced work items and selected parts are included. The customer will approve or decline each item through the public estimate link.
            </p>
            <p className="mt-1 text-sm text-gray-500">
              Pending items: {pendingCount}
            </p>
          </div>

          <button
            type="button"
            onClick={generateEstimate}
            disabled={submitting || countableItems.length === 0}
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
