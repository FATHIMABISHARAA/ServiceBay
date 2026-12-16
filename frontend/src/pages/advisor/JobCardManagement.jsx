
import { Fragment, useCallback, useEffect, useRef, useState } from 'react'
import { useLocation, useNavigate } from 'react-router-dom'
import {
  Plus,
  RefreshCw,
  ClipboardList,
  Search,
  Camera,
  Eye,
  FileText,
} from 'lucide-react'

import api from '../../api/axios'
import SignaturePad from '../../components/SignaturePad'

const requiredPhotoTypes = [
  { key: 'FRONT', label: 'Front View' },
  { key: 'REAR', label: 'Rear View' },
  { key: 'LEFT', label: 'Left Side' },
  { key: 'RIGHT', label: 'Right Side' },
]

const initialForm = {
  customer: '',
  vehicle: '',
  odometer_reading: '',
  fuel_level_percent: 0,
  accessory_checklist: {
    stereo: false,
    speakers: false,
    spare_wheel: false,
    jack: false,
    tool_kit: false,
    floor_mats: false,
    mirrors: false,
    wheel_caps: false,
    documents: false,
    first_aid_kit: false,
  },
    expected_delivery_at: '',
    advisor_notes: '',
    complaint_entries: [],
}


const initialPhotos = {
  FRONT: null,
  REAR: null,
  LEFT: null,
  RIGHT: null,
}
const compressVehiclePhoto = (file) => {
  return new Promise((resolve, reject) => {
    if (!file || !file.type.startsWith('image/')) {
      reject(new Error('Please select a valid image file.'))
      return
    }

    const sourceUrl = URL.createObjectURL(file)
    const image = new Image()

    image.onload = () => {
      try {
        const maxDimension = 1600
        const scale = Math.min(
          1,
          maxDimension / Math.max(image.width, image.height)
        )

        const width = Math.round(image.width * scale)
        const height = Math.round(image.height * scale)

        const canvas = document.createElement('canvas')
        canvas.width = width
        canvas.height = height

        const context = canvas.getContext('2d')

        if (!context) {
          throw new Error('Unable to process this image.')
        }

        context.drawImage(image, 0, 0, width, height)

        canvas.toBlob(
          (blob) => {
            URL.revokeObjectURL(sourceUrl)

            if (!blob) {
              reject(new Error('Image compression failed.'))
              return
            }

            const compressedFile = new File(
              [blob],
              `${file.name.replace(/\.[^.]+$/, '')}.jpg`,
              {
                type: 'image/jpeg',
                lastModified: Date.now(),
              }
            )

            resolve(compressedFile)
          },
          'image/jpeg',
          0.82
        )
      } catch (error) {
        URL.revokeObjectURL(sourceUrl)
        reject(error)
      }
    }

    image.onerror = () => {
      URL.revokeObjectURL(sourceUrl)
      reject(new Error('Unable to read this image. Please select another photo.'))
    }

    image.src = sourceUrl
  })
}

function JobCardManagement() {
  const navigate = useNavigate()
  const location = useLocation()
  const isReceivingPage =
    location.pathname === '/advisor/vehicle-receiving'
  const [customers, setCustomers] = useState([])
  const [vehicles, setVehicles] = useState([])
  const [vehicleModels, setVehicleModels] = useState([])
  const [jobCards, setJobCards] = useState([])
  const [complaintCategories, setComplaintCategories] = useState([])
  const [complaintItems, setComplaintItems] = useState([])
  const [complaintSearch, setComplaintSearch] = useState('')
  const [customComplaint, setCustomComplaint] = useState('')
  const [form, setForm] = useState(initialForm)
  const [photoFiles, setPhotoFiles] = useState(initialPhotos)
  const [photoPreviews, setPhotoPreviews] = useState({})
  const [jobPhotos, setJobPhotos] = useState({})

  const [expandedJobId, setExpandedJobId] = useState(null)
  const [pendingJobCardId, setPendingJobCardId] = useState(null)

  const [search, setSearch] = useState('')
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [compressingPhotos, setCompressingPhotos] = useState({})
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')
  const [signatureData, setSignatureData] = useState('')
    // Quick-add customer
  const [showCustomerForm, setShowCustomerForm] = useState(false)
  const [customerForm, setCustomerForm] = useState({
    name: '',
    phone: '',
    alternate_phone: '',
    email: '',
    address: '',
  })
  const [savingCustomer, setSavingCustomer] = useState(false)
  const [customerFormError, setCustomerFormError] = useState('')

  // Quick-add vehicle
  const [showVehicleForm, setShowVehicleForm] = useState(false)
  const [vehicleForm, setVehicleForm] = useState({
    vehicle_model: '',
    registration_number: '',
  })
  const [savingVehicle, setSavingVehicle] = useState(false)
  const [vehicleFormError, setVehicleFormError] = useState('')
  // Keep track of generated preview URLs for cleanup.
  const previewUrlsRef = useRef({})

  // --------------------------------------------------
  // FETCH DATA
  // --------------------------------------------------

  const fetchData = useCallback(async () => {
    try {
      const [
        customerRes,
        vehicleRes,
        vehicleModelRes,

        jobCardRes,
        categoryRes,
        complaintRes,
      ] = await Promise.all([
        api.get('/workshop/customers/'),
        api.get('/workshop/vehicles/'),
        api.get('/workshop/vehicle-models/'),
        api.get('/workshop/job-cards/'),
        api.get('/workshop/complaint-categories/'),
        api.get('/workshop/complaint-items/'),
      ])

      const getResults = (response) => {
        const data = response?.data

        if (Array.isArray(data)) return data
        if (Array.isArray(data?.results)) return data.results

        throw new Error('Unexpected API response format.')
      }

      setCustomers(getResults(customerRes))
      setVehicles(getResults(vehicleRes))
      setVehicleModels(
        getResults(vehicleModelRes).filter(
          (model) => model.is_active
        )
      )
      setJobCards(getResults(jobCardRes))

      setComplaintCategories(
        getResults(categoryRes).filter(
          (category) => category.is_active && !category.is_deleted
        )
      )

      setComplaintItems(
        getResults(complaintRes).filter(
          (item) => item.is_active && !item.is_deleted
        )
      )
    } catch (err) {
      console.error(
        'Fetch job card data failed:',
        err.response?.data || err
      )

      setError('Unable to load job card information.')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    let cancelled = false

    Promise.resolve().then(() => {
      if (!cancelled) {
        fetchData()
      }
    })

    return () => {
      cancelled = true
    }
  }, [fetchData])

  // Clean up preview URLs when this component unmounts.
  useEffect(() => {
    return () => {
      Object.values(previewUrlsRef.current).forEach((url) => {
        URL.revokeObjectURL(url)
      })

      previewUrlsRef.current = {}
    }
  }, [])

  // --------------------------------------------------
  // DERIVED DATA
  // --------------------------------------------------

  const customerVehicles = vehicles.filter(
    (vehicle) => String(vehicle.customer) === String(form.customer)
  )

  const filteredJobCards = jobCards.filter((job) => {
    const query = search.toLowerCase()

    return (
      job.job_card_number?.toLowerCase().includes(query) ||
      job.customer_name?.toLowerCase().includes(query) ||
      job.vehicle_registration?.toLowerCase().includes(query)
    )
  })

  const statusStyle = {
    RECEIVED: 'bg-blue-100 text-blue-700',
    WORKSHEET: 'bg-yellow-100 text-yellow-700',
    ESTIMATE: 'bg-purple-100 text-purple-700',
    COMPLETED: 'bg-green-100 text-green-700',
    CANCELLED: 'bg-red-100 text-red-700',
  }

  // --------------------------------------------------
  // FORM HANDLERS
  // --------------------------------------------------

  const handleChange = (e) => {
    const { name, value } = e.target

    setForm((previous) => ({
      ...previous,
      [name]: value,
      ...(name === 'customer' ? { vehicle: '' } : {}),
    }))
  }

  const handleCustomerFormChange = (e) => {
    const { name, value } = e.target

    setCustomerForm((previous) => ({
      ...previous,
      [name]: value,
    }))
  }

  const handleCreateCustomer = async (e) => {
    e?.preventDefault?.()
    setCustomerFormError('')

    if (!customerForm.name.trim() || !customerForm.phone.trim()) {
      setCustomerFormError('Customer name and phone are required.')
      return
    }

    setSavingCustomer(true)

    try {
      const payload = {
        ...customerForm,
        name: customerForm.name.trim(),
        phone: customerForm.phone.trim(),
        alternate_phone: customerForm.alternate_phone.trim(),
        email: customerForm.email.trim(),
        address: customerForm.address.trim(),
        is_active: true,
      }

      const response = await api.post('/workshop/customers/', payload)
      const newCustomer = response.data

      setCustomers((previous) => [newCustomer, ...previous])

      setForm((previous) => ({
        ...previous,
        customer: String(newCustomer.id),
        vehicle: '',
      }))

      setCustomerForm({
        name: '',
        phone: '',
        alternate_phone: '',
        email: '',
        address: '',
      })

      setShowCustomerForm(false)
      setSuccess(`Customer "${newCustomer.name}" created successfully.`)
    } catch (err) {
      const data = err.response?.data
      const message =
        typeof data === 'string'
          ? data
          : data && typeof data === 'object'
            ? Object.entries(data)
                .map(([field, messages]) =>
                  `${field}: ${Array.isArray(messages) ? messages.join(', ') : messages}`
                )
                .join(' | ')
            : err.message || 'Unable to create customer.'

      setCustomerFormError(message)
    } finally {
      setSavingCustomer(false)
    }
  }

  const handleVehicleFormChange = (e) => {
    const { name, value } = e.target

    setVehicleForm((previous) => ({
      ...previous,
      [name]: value,
    }))
  }

  const handleCreateVehicle = async (e) => {
    e?.preventDefault?.()
    setVehicleFormError('')

    if (!form.customer) {
      setVehicleFormError('Please select a customer first.')
      return
    }

    if (!vehicleForm.vehicle_model || !vehicleForm.registration_number.trim()) {
      setVehicleFormError('Vehicle model and registration number are required.')
      return
    }

    setSavingVehicle(true)

    try {
      const payload = {
        customer: Number(form.customer),
        vehicle_model: Number(vehicleForm.vehicle_model),
        registration_number: vehicleForm.registration_number.trim(),
        is_active: true,
      }

      const response = await api.post('/workshop/vehicles/', payload)
      const newVehicle = response.data

      setVehicles((previous) => [newVehicle, ...previous])

      setForm((previous) => ({
        ...previous,
        vehicle: String(newVehicle.id),
      }))

      setVehicleForm({
        vehicle_model: '',
        registration_number: '',
      })

      setShowVehicleForm(false)
      setSuccess(
        `Vehicle "${newVehicle.registration_number}" created successfully.`
      )
    } catch (err) {
      const data = err.response?.data
      const message =
        typeof data === 'string'
          ? data
          : data && typeof data === 'object'
            ? Object.entries(data)
                .map(([field, messages]) =>
                  `${field}: ${Array.isArray(messages) ? messages.join(', ') : messages}`
                )
                .join(' | ')
            : err.message || 'Unable to create vehicle.'

      setVehicleFormError(message)
    } finally {
      setSavingVehicle(false)
    }
  }

  const toggleComplaint = (complaint) => {
    setForm((previous) => {
      const selected = previous.complaint_entries || []

      const alreadySelected = selected.some(
        (entry) => Number(entry.complaint_item) === Number(complaint.id)
      )

      return {
        ...previous,
        complaint_entries: alreadySelected
          ? selected.filter(
              (entry) =>
                Number(entry.complaint_item) !== Number(complaint.id)
            )
          : [
              ...selected,
              { complaint_item: complaint.id },
            ],
      }
    })
  }

  const addCustomComplaint = () => {
    const value = customComplaint.trim()

    if (!value) return

    if (value.length > 200) {
      setError('Custom complaint cannot exceed 200 characters.')
      return
    }

    const alreadyExists = form.complaint_entries.some(
      (entry) =>
        entry.custom_text?.trim().toLowerCase() === value.toLowerCase()
    )

    if (alreadyExists) {
      setError('This custom complaint has already been added.')
      return
    }

    setForm((previous) => ({
      ...previous,
      complaint_entries: [
        ...(previous.complaint_entries || []),
        { custom_text: value },
      ],
    }))

    setCustomComplaint('')
    setError('')
  }

  const removeComplaint = (index) => {
    setForm((previous) => ({
      ...previous,
      complaint_entries: (previous.complaint_entries || []).filter(
        (_, itemIndex) => itemIndex !== index
      ),
    }))
  }
  const handlePhotoChange = async (type, file) => {
    if (!file) return

    setCompressingPhotos((previous) => ({
      ...previous,
      [type]: true,
    }))

    try {
      setError('Preparing vehicle photo...')

      const compressedFile = await compressVehiclePhoto(file)

      const previousUrl = previewUrlsRef.current[type]

      if (previousUrl) {
        URL.revokeObjectURL(previousUrl)
      }

      const previewUrl = URL.createObjectURL(compressedFile)

      previewUrlsRef.current[type] = previewUrl

      setPhotoFiles((previous) => ({
        ...previous,
        [type]: compressedFile,
      }))

      setPhotoPreviews((previous) => ({
        ...previous,
        [type]: previewUrl,
      }))

    setError('')
  } catch (err) {
    setError(err.message || 'Unable to process vehicle photo.')
  } finally {
    setCompressingPhotos((previous) => ({
      ...previous,
      [type]: false,
    }))
  }
}
  // --------------------------------------------------
  // PHOTO UPLOAD
  // --------------------------------------------------


  const uploadJobPhotos = async (jobCardId) => {
    // Fetch photos already saved for this job card.
    const response = await api.get(
      `/workshop/job-cards/${jobCardId}/photos/`
    )

    const responseData = response.data

    const existingPhotos = Array.isArray(responseData)
      ? responseData
      : responseData?.results || responseData?.data || []

    if (!Array.isArray(existingPhotos)) {
      throw new Error('Unable to verify existing vehicle photos. Please retry.')
    }

    const uploadedTypes = new Set(
      existingPhotos.map((photo) => photo.photo_type)
    )

    setJobPhotos((previous) => ({
      ...previous,
      [jobCardId]: existingPhotos,
    }))

    // Upload only missing required angles.
    for (const photoType of requiredPhotoTypes) {
      if (uploadedTypes.has(photoType.key)) {
        continue
      }

      const file = photoFiles[photoType.key]

      if (!(file instanceof File)) {
        throw new Error(
          `Please select the missing ${photoType.label} photo.`
        )
      }

      const data = new FormData()
      data.append('photo', file)
      data.append('photo_type', photoType.key)

      await api.post(
        `/workshop/job-cards/${jobCardId}/photos/`,
        data
      )

      uploadedTypes.add(photoType.key)
    }

    // Refresh the displayed photos after uploading.
    const updatedResponse = await api.get(
      `/workshop/job-cards/${jobCardId}/photos/`
    )

    const updatedData = updatedResponse.data

    const updatedPhotos = Array.isArray(updatedData)
      ? updatedData
      : updatedData?.results || updatedData?.data || []

    if (!Array.isArray(updatedPhotos)) {
      throw new Error('Unable to refresh vehicle photos. Please retry.')
    }

    setJobPhotos((previous) => ({
      ...previous,
      [jobCardId]: updatedPhotos,
    }))
  }


  // --------------------------------------------------
  // SIGNATURE UPLOAD
  // --------------------------------------------------

  const uploadJobCardSignature = async (jobCardId) => {
    // Check whether a signature was already uploaded.
    const response = await api.get(
      `/workshop/job-cards/${jobCardId}/`
    )

    if (response.data?.signature) {
      return
    }

    if (!signatureData) {
      throw new Error('Customer signature is required.')
    }

    const imageResponse = await fetch(signatureData)
    const blob = await imageResponse.blob()

    const data = new FormData()

    data.append(
      'signature',
      blob,
      'customer-signature.png'
    )

    await api.patch(
      `/workshop/job-cards/${jobCardId}/`,
      data
    )
  }

  // --------------------------------------------------
  // RESET FORM
  // --------------------------------------------------

  const resetForm = () => {
    Object.values(previewUrlsRef.current).forEach((url) => {
      URL.revokeObjectURL(url)
    })

    previewUrlsRef.current = {}

    setForm(initialForm)
    setPhotoFiles(initialPhotos)
    setCompressingPhotos({})
    setPhotoPreviews({})
    setSignatureData('')
    setPendingJobCardId(null)
  }

  // --------------------------------------------------
  // CREATE JOB CARD AND UPLOAD FILES
  // --------------------------------------------------

  const handleSubmit = async (e) => {
    e.preventDefault()

    // Keep the ID in a local variable so catch can access it
    // even before React updates pendingJobCardId.
    let jobCardId = pendingJobCardId

    setSaving(true)
    setError('')
    setSuccess('')

    try {
       // Validate essential receiving information for new job cards.
      if (!jobCardId) {
        if (!form.customer) {
          throw new Error('Please select a customer.')
        }

        if (!form.vehicle) {
          throw new Error('Please select a vehicle.')
        }

        const odometer = Number(form.odometer_reading)

        if (
          form.odometer_reading === '' ||
          !Number.isInteger(odometer) ||
          odometer < 0
        ) {
          throw new Error('Please enter a valid non-negative odometer reading.')
        }
      }

      // At least one complaint is required for a new job card.
      if (
        !jobCardId &&
        (!form.complaint_entries || form.complaint_entries.length === 0)
      ) {
        throw new Error('Please select or add at least one customer complaint.')
      }
      // Validate photos before creating a new job card.
      if (!jobCardId) {
        const missingPhoto = requiredPhotoTypes.find(
          (item) => !(photoFiles[item.key] instanceof File)
        )

        if (missingPhoto) {
          throw new Error(
            `Please select the ${missingPhoto.label} photo.`
          )
        }
      }

      // Require a signature for new job cards.
      // For retries, uploadJobCardSignature checks whether
      // the signature is already saved on the server.
      if (!jobCardId && !signatureData) {
        throw new Error('Please capture the customer signature.')
      }

      if (jobCardId && !signatureData) {
        const existingJobCard = await api.get(
          `/workshop/job-cards/${jobCardId}/`
        )

        if (!existingJobCard.data?.signature) {
          throw new Error('Please capture the customer signature before retrying.')
        }
      }

      // Create the job card only if it does not already exist.
      if (!jobCardId) {
        const payload = {
          ...form,
          odometer_reading: Number(form.odometer_reading),
          fuel_level_percent: Number(form.fuel_level_percent),
          expected_delivery_at: form.expected_delivery_at
            ? new Date(form.expected_delivery_at).toISOString()
            : null,
        }

        const response = await api.post(
          '/workshop/job-cards/',
          payload
        )

        jobCardId = response.data.id
        setPendingJobCardId(jobCardId)
      }

      // Upload any missing vehicle photos.
      await uploadJobPhotos(jobCardId)

      // Upload the customer signature.
      await uploadJobCardSignature(jobCardId)

      // Mark receiving complete only after all required uploads succeed.
      await api.post(
        `/workshop/job-cards/${jobCardId}/complete-receiving/`
      )

      setSuccess(
        `Job card ${jobCardId} saved with all four vehicle photos and customer signature.`
      )

      resetForm()
      await fetchData()
    } catch (err) {
      console.error('Job card submission failed:', err)

      const message = err.message || 'Unable to create job card.'

      if (jobCardId) {
        setPendingJobCardId(jobCardId)

        setError(
          `Job card ID ${jobCardId} has already been created. Upload failed: ${message}. Submit again to retry.`
        )
      } else {
        setError(message)
      }
    } finally {
      setSaving(false)
    }
  }

  // --------------------------------------------------
  // VIEW JOB CARD PHOTOS
  // --------------------------------------------------

  const handleViewPhotos = async (jobId) => {
    if (expandedJobId === jobId) {
      setExpandedJobId(null)
      return
    }

    setExpandedJobId(jobId)

    if (jobPhotos[jobId]) {
      return
    }

    try {
      const response = await api.get(
        `/workshop/job-cards/${jobId}/photos/`
      )

      setJobPhotos((previous) => ({
        ...previous,
        [jobId]: response.data.results || response.data,
      }))
    } catch (err) {
      console.error('Unable to load job photos:', err.response?.data || err)

      setError(
        `Unable to load photos for job card ${jobId}.`
      )
    }
  }

  const getPhotoUrl = (url) => {
    if (!url) return ''

    if (url.startsWith('http')) {
      return url
    }

    return `${window.location.origin}${url}`
  }

  // --------------------------------------------------
  // REFRESH
  // --------------------------------------------------

  const handleRefresh = () => {
    setLoading(true)
    fetchData()
  }

  // --------------------------------------------------
  // UI
  // --------------------------------------------------

  return (
    <div className="space-y-6 p-4 md:p-6">

      {/* PAGE HEADER */}

      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-gray-800">
            {isReceivingPage ? 'Vehicle Receiving' : 'Job Card List'}
          </h1>

          <p className="mt-1 text-sm text-gray-500">
            {isReceivingPage
              ? 'Register incoming vehicles and create job cards.'
              : 'Search, review and manage existing job cards.'}
          </p>
        </div>

        <button
          type="button"
          onClick={handleRefresh}
          disabled={loading}
          className="flex items-center gap-2 rounded-lg border px-4 py-2 text-sm hover:bg-gray-50 disabled:opacity-50"
        >
          <RefreshCw size={16} />
          Refresh
        </button>
      </div>

      {/* ERROR MESSAGE */}

      {error && (
        <div className="rounded-lg bg-red-50 p-3 text-sm text-red-700">
          {error}
        </div>
      )}

      {/* SUCCESS MESSAGE */}

      {success && (
        <div className="rounded-lg bg-green-50 p-3 text-sm text-green-700">
          {success}
        </div>
      )}

      {isReceivingPage && (
        <>
          {/* CREATE JOB CARD */}

          <div className="rounded-xl border bg-white p-5 shadow-sm">


            <div className="mb-5 flex items-center gap-2">
              <Plus size={20} className="text-blue-600" />

              <h2 className="text-lg font-semibold text-gray-800">
                Create Job Card
              </h2>
            </div>

            {/* PENDING JOB CARD MESSAGE */}

            {pendingJobCardId && (
              <div className="mb-4 rounded-lg bg-amber-50 p-3 text-sm text-amber-800">
                Job card ID {pendingJobCardId} has already been created.
                Submit again to retry uploading missing photos and the
                signature. A duplicate job card will not be created.
              </div>
            )}

            <form
              onSubmit={handleSubmit}
              className="space-y-5"
            >

              {/* CUSTOMER AND VEHICLE */}

              <div className="grid grid-cols-1 gap-4 md:grid-cols-2">

                <div>
                  <div className="mb-1 flex items-center justify-between gap-2">
                    <label className="text-sm font-medium text-gray-700">
                      Customer *
                    </label>

                    <button
                      type="button"
                      onClick={() => {
                        setShowCustomerForm((previous) => !previous)
                        setCustomerFormError('')
                      }}
                      disabled={Boolean(pendingJobCardId)}
                      className="flex items-center gap-1 text-sm font-medium text-blue-600 hover:text-blue-800 disabled:opacity-50"
                    >
                      <Plus size={14} />
                      {showCustomerForm ? 'Cancel' : 'Add Customer'}
                    </button>
                  </div>

                  <select
                    name="customer"
                    value={form.customer}
                    onChange={handleChange}
                    required
                    disabled={Boolean(pendingJobCardId)}
                    className="w-full rounded-lg border px-3 py-2"
                  >
                    <option value="">Select customer</option>

                    {customers
                      .filter((customer) => customer.is_active)
                      .map((customer) => (
                        <option
                          key={customer.id}
                          value={customer.id}
                        >
                          {customer.name} - {customer.phone}
                        </option>
                      ))}
                  </select>

                  {showCustomerForm && (
                    <div className="mt-3 space-y-3 rounded-lg border border-blue-200 bg-blue-50 p-3">
                      <h4 className="text-sm font-semibold text-gray-800">
                        New Customer
                      </h4>

                      {customerFormError && (
                        <p className="text-xs text-red-600">{customerFormError}</p>
                      )}

                      <input
                        name="name"
                        value={customerForm.name}
                        onChange={handleCustomerFormChange}
                        required
                        maxLength={150}
                        placeholder="Customer name *"
                        className="w-full rounded-lg border px-3 py-2 text-sm"
                      />

                      <input
                        name="phone"
                        value={customerForm.phone}
                        onChange={handleCustomerFormChange}
                        required
                        placeholder="Phone number *"
                        className="w-full rounded-lg border px-3 py-2 text-sm"
                      />

                      <input
                        name="alternate_phone"
                        value={customerForm.alternate_phone}
                        onChange={handleCustomerFormChange}
                        placeholder="Alternate phone (optional)"
                        className="w-full rounded-lg border px-3 py-2 text-sm"
                      />

                      <input
                        type="email"
                        name="email"
                        value={customerForm.email}
                        onChange={handleCustomerFormChange}
                        placeholder="Email (optional)"
                        className="w-full rounded-lg border px-3 py-2 text-sm"
                      />

                      <textarea
                        name="address"
                        value={customerForm.address}
                        onChange={handleCustomerFormChange}
                        rows={2}
                        placeholder="Address (optional)"
                        className="w-full rounded-lg border px-3 py-2 text-sm"
                      />

                      <button
                        type="button"
                        onClick={() => handleCreateCustomer()}
                        disabled={savingCustomer}
                        className="rounded-lg bg-blue-600 px-3 py-2 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50"
                      >
                        {savingCustomer ? 'Creating...' : 'Save Customer'}
                      </button>
                    </div>
                  )}



                </div>

                <div>
                  <div className="mb-1 flex items-center justify-between gap-2">
                    <label className="text-sm font-medium text-gray-700">
                      Vehicle *
                    </label>

                    <button
                      type="button"
                      onClick={() => {
                        setShowVehicleForm((previous) => !previous)
                        setVehicleFormError('')
                      }}
                      disabled={!form.customer || Boolean(pendingJobCardId)}
                      className="flex items-center gap-1 text-sm font-medium text-blue-600 hover:text-blue-800 disabled:opacity-50"
                    >
                      <Plus size={14} />
                      {showVehicleForm ? 'Cancel' : 'Add Vehicle'}
                    </button>
                  </div>

                  <select
                    name="vehicle"
                    value={form.vehicle}
                    onChange={handleChange}
                    required
                    disabled={
                      !form.customer || Boolean(pendingJobCardId)
                    }
                    className="w-full rounded-lg border px-3 py-2 disabled:bg-gray-100"
                  >
                    <option value="">Select vehicle</option>

                    {customerVehicles
                      .filter((vehicle) => vehicle.is_active)
                      .map((vehicle) => (
                        <option
                          key={vehicle.id}
                          value={vehicle.id}
                        >
                          {vehicle.registration_number} - {vehicle.vehicle_model_name}
                        </option>
                      ))}
                  </select>

                  
                  {showVehicleForm && (
                    <div className="mt-3 space-y-3 rounded-lg border border-blue-200 bg-blue-50 p-3">
                      <h4 className="text-sm font-semibold text-gray-800">
                        New Vehicle
                      </h4>

                      {vehicleFormError && (
                        <p className="text-xs text-red-600">{vehicleFormError}</p>
                      )}

                      <select
                        name="vehicle_model"
                        value={vehicleForm.vehicle_model}
                        onChange={handleVehicleFormChange}
                        required
                        className="w-full rounded-lg border px-3 py-2 text-sm"
                      >
                        <option value="">Select make and model *</option>

                        {vehicleModels.map((model) => (
                          <option key={model.id} value={model.id}>
                            {model.make_name} - {model.name}
                          </option>
                        ))}
                      </select>

                      <input
                        name="registration_number"
                        value={vehicleForm.registration_number}
                        onChange={handleVehicleFormChange}
                        required
                        maxLength={20}
                        placeholder="Registration number * (e.g. KL10AB1234)"
                        className="w-full rounded-lg border px-3 py-2 text-sm uppercase"
                      />

                      <button
                        type="button"
                        onClick={() => handleCreateVehicle()}
                        disabled={savingVehicle || vehicleModels.length === 0}
                        className="rounded-lg bg-blue-600 px-3 py-2 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50"
                      >
                        {savingVehicle ? 'Creating...' : 'Save Vehicle'}
                      </button>

                      {vehicleModels.length === 0 && (
                        <p className="text-xs text-amber-700">
                          No active vehicle models are available. Add a vehicle model in Master Data first.
                        </p>
                      )}
                    </div>
                  )}


                  {form.customer && customerVehicles.length === 0 && (
                    <p className="mt-1 text-xs text-amber-600">
                      No vehicles found for this customer.
                    </p>
                  )}
                </div>

                {/* ODOMETER */}

                <div>
                  <label className="mb-1 block text-sm font-medium text-gray-700">
                    Odometer Reading (km) *
                  </label>

                  <input
                    type="number"
                    name="odometer_reading"
                    min="0"
                    value={form.odometer_reading}
                    onChange={handleChange}
                    required
                    disabled={Boolean(pendingJobCardId)}
                    className="w-full rounded-lg border px-3 py-2"
                    placeholder="Enter current kilometer reading"
                  />
                </div>

                {/* FUEL LEVEL */}

                <div>
                  <div className="mb-2 flex items-center justify-between">
                    <label className="text-sm font-medium text-gray-700">
                      Fuel Level
                    </label>

                    <span className="rounded-lg bg-blue-50 px-3 py-1 text-sm font-semibold text-blue-700">
                      {form.fuel_level_percent}%
                    </span>
                  </div>

                  <input
                    type="range"
                    name="fuel_level_percent"
                    min="0"
                    max="100"
                    step="10"
                    value={form.fuel_level_percent}
                    onChange={handleChange}
                    disabled={Boolean(pendingJobCardId)}
                    className="w-full cursor-pointer accent-blue-600"
                  />

                  <div className="flex justify-between text-xs text-gray-500">
                    <span>0% (Empty)</span>
                    <span>50%</span>
                    <span>100% (Full)</span>
                  </div>
                </div>

              </div>

              {/* VEHICLE ACCESSORIES */}

              <div>
                <label className="mb-3 block text-sm font-medium text-gray-700">
                  Vehicle Accessories
                </label>
                <p className="mb-2 text-xs text-gray-500">
                  Tick an item if it is present in the vehicle at the time of receiving.
                  Unchecked items are recorded as absent.
                </p>
                <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-5">
                {[

                  { key: 'stereo', label: 'Stereo' },
                  { key: 'speakers', label: 'Speakers' },
                  { key: 'spare_wheel', label: 'Spare Tyre / Wheel' },
                  { key: 'jack', label: 'Jack' },
                  { key: 'tool_kit', label: 'Tool Kit' },
                  { key: 'floor_mats', label: 'Floor Mats' },
                  { key: 'mirrors', label: 'Mirrors' },
                  { key: 'wheel_caps', label: 'Wheel Caps' },
                  { key: 'documents', label: 'Vehicle Documents' },
                  { key: 'first_aid_kit', label: 'First Aid Kit' },
                ].map((item) => (
                    <label
                      key={item.key}
                      className="flex items-center gap-3 rounded-lg border p-3 text-sm text-gray-700"
                    >
                      <input
                        type="checkbox"
                        checked={Boolean(
                          form.accessory_checklist[item.key]
                        )}
                        disabled={Boolean(pendingJobCardId)}
                        onChange={(e) =>
                          setForm((previous) => ({
                            ...previous,
                            accessory_checklist: {
                              ...previous.accessory_checklist,
                              [item.key]: e.target.checked,
                            },
                          }))
                        }
                        className="h-4 w-4 accent-blue-600"
                      />

                      {item.label}
                    </label>
                  ))}
                </div>

              </div>

              {/* EXPECTED DELIVERY */}

              <div>
                <label className="mb-1 block text-sm font-medium text-gray-700">
                  Expected Delivery
                </label>

                <input
                  type="datetime-local"
                  name="expected_delivery_at"
                  value={form.expected_delivery_at}
                  onChange={handleChange}
                  disabled={Boolean(pendingJobCardId)}
                  className="w-full rounded-lg border px-3 py-2"
                />
              </div>

              {/* VEHICLE PHOTOS */}

              <div>
                <div className="mb-3 flex items-center gap-2">
                  <Camera size={18} className="text-blue-600" />

                  <h3 className="font-semibold text-gray-800">
                    Vehicle Photos *
                  </h3>
                </div>

                <p className="mb-3 text-xs text-gray-500">
                  Select all four vehicle angles. Each photo is required.
                </p>

                <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">

                  {requiredPhotoTypes.map((item) => (
                    <div
                      key={item.key}
                      className="rounded-lg border p-3"
                    >
                      <label className="mb-2 block text-sm font-medium text-gray-700">
                        {item.label} *
                      </label>

                      {compressingPhotos[item.key] ? (
                        <div className="mb-3 flex h-40 flex-col items-center justify-center rounded-lg bg-blue-50 text-blue-600">
                          <RefreshCw size={28} className="animate-spin" />
                          <span className="mt-2 text-sm font-medium">
                            Processing photo...
                          </span>
                        </div>
                      ) : photoPreviews[item.key] ? (
                        <div className="relative mb-3">
                          <img
                            src={photoPreviews[item.key]}
                            alt={item.label}
                            className="h-40 w-full rounded-lg bg-gray-50 object-contain"
                          />
                          <span className="absolute bottom-2 right-2 rounded-full bg-green-600 px-2 py-1 text-xs text-white">
                            Ready
                          </span>
                        </div>
                      ) : (
                        <div className="mb-3 flex h-40 flex-col items-center justify-center rounded-lg bg-gray-50 text-gray-400">
                          <Camera size={32} />
                          <span className="mt-2 text-sm">
                            Capture or select photo
                          </span>
                        </div>
                      )}

                      <input
                        type="file"
                        accept="image/*"
                        capture="environment"
                        disabled={
                          saving ||
                          Boolean(pendingJobCardId) ||
                          Object.values(compressingPhotos).some(Boolean)
                        }
                        onChange={(e) =>
                          handlePhotoChange(
                            item.key,
                            e.target.files?.[0] || null
                          )
                        }
                        className="w-full text-sm"
                      />

                      <p className="mt-2 text-xs text-gray-500">
                        {photoFiles[item.key]?.name || 'No photo selected'}
                      </p>
                    </div>
                  ))}

                </div>

                <p className="mt-3 text-sm text-gray-600">
                  Photos selected:{' '}
                  {
                    requiredPhotoTypes.filter(
                      (item) => photoFiles[item.key] instanceof File
                    ).length
                  } / 4
                </p>
              </div>

              {/* CUSTOMER SIGNATURE */}

              <div>
                <div className="mb-3 flex items-center gap-2">
                  <ClipboardList size={18} className="text-blue-600" />

                  <h3 className="font-semibold text-gray-800">
                    Customer Signature *
                  </h3>
                </div>

                <p className="mb-3 text-xs text-gray-500">
                  Customer signature confirms vehicle handover and the receiving details.
                  It does not approve repair work or the estimate.
                </p>

                <SignaturePad
                  onChange={setSignatureData}
                  disabled={saving}
                />
              </div>

              {/* CUSTOMER COMPLAINTS */}

              <div className="space-y-4 rounded-xl border p-4">
                <div>
                  <h3 className="font-semibold text-gray-800">
                    Customer Complaints *
                  </h3>
                  <p className="mt-1 text-xs text-gray-500">
                    Select all complaints reported by the customer.
                  </p>
                </div>

                {/* SEARCH COMPLAINTS */}

                <input
                  type="text"
                  value={complaintSearch}
                  onChange={(e) => setComplaintSearch(e.target.value)}
                  disabled={Boolean(pendingJobCardId)}
                  placeholder="Search in English or Malayalam..."
                  className="w-full rounded-lg border px-3 py-2 text-sm"
                />

                {/* COMPLAINTS GROUPED BY CATEGORY */}

                <div className="max-h-72 space-y-4 overflow-y-auto rounded-lg bg-gray-50 p-3">
                  {complaintCategories.map((category) => {
                    const categoryItems = complaintItems.filter((item) => {
                      const matchesCategory =
                        String(item.category) === String(category.id)

                      const query = complaintSearch.trim().toLowerCase()

                      const matchesSearch =
                        !query ||
                        item.name?.toLowerCase().includes(query) ||
                        item.malayalam_name?.toLowerCase().includes(query) ||
                        category.name?.toLowerCase().includes(query)

                      return matchesCategory && matchesSearch
                    })

                    if (categoryItems.length === 0) return null

                    return (
                      <div key={category.id}>
                        <h4 className="mb-2 text-sm font-semibold text-gray-700">
                          {category.name}
                        </h4>

                        <div className="space-y-2">
                          {categoryItems.map((item) => {
                            const checked = form.complaint_entries.some(
                              (entry) =>
                                Number(entry.complaint_item) === Number(item.id)
                            )

                            return (
                              <label
                                key={item.id}
                                className="flex cursor-pointer items-start gap-3 rounded-lg border bg-white p-3"
                              >
                                <input
                                  type="checkbox"
                                  checked={checked}
                                  disabled={Boolean(pendingJobCardId)}
                                  onChange={() => toggleComplaint(item)}
                                  className="mt-1 h-4 w-4 accent-blue-600"
                                />

                                <span className="text-sm text-gray-700">
                                  <span className="block font-medium">
                                    {item.name}
                                  </span>

                                  {item.malayalam_name && (
                                    <span className="mt-1 block text-gray-500">
                                      {item.malayalam_name}
                                    </span>
                                  )}
                                </span>
                              </label>
                            )
                          })}
                        </div>
                      </div>
                    )
                  })}

                  {complaintItems.filter((item) => {
                    const query = complaintSearch.trim().toLowerCase()
                    const category = complaintCategories.find(
                      (categoryItem) =>
                        String(categoryItem.id) === String(item.category)
                    )

                    return (
                      !query ||
                      item.name?.toLowerCase().includes(query) ||
                      item.malayalam_name?.toLowerCase().includes(query) ||
                      category?.name?.toLowerCase().includes(query)
                    )
                  }).length === 0 && (
                    <p className="py-3 text-center text-sm text-gray-500">
                      No matching complaints found.
                    </p>
                  )}
                </div>

                {/* CUSTOM COMPLAINT */}

                <div>
                  <label className="mb-2 block text-sm font-medium text-gray-700">
                    Other Complaint
                  </label>

                  <div className="flex flex-col gap-2 sm:flex-row">
                    <input
                      type="text"
                      value={customComplaint}
                      onChange={(e) => setCustomComplaint(e.target.value)}
                      disabled={Boolean(pendingJobCardId)}
                      maxLength={200}
                      placeholder="Enter another complaint..."
                      className="min-w-0 flex-1 rounded-lg border px-3 py-2 text-sm"
                      onKeyDown={(e) => {
                        if (e.key === 'Enter') {
                          e?.preventDefault?.()
                          addCustomComplaint()
                        }
                      }}
                    />

                    <button
                      type="button"
                      onClick={addCustomComplaint}
                      disabled={
                        Boolean(pendingJobCardId) || !customComplaint.trim()
                      }
                      className="rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50"
                    >
                      Add Complaint
                    </button>
                  </div>
                </div>

                {/* SELECTED COMPLAINTS */}

                <div>
                  <h4 className="mb-2 text-sm font-semibold text-gray-700">
                    Selected Complaints (
                    {form.complaint_entries.length})
                  </h4>

                  {form.complaint_entries.length === 0 ? (
                    <p className="text-sm text-gray-500">
                      No complaints selected yet.
                    </p>
                  ) : (
                    <div className="space-y-2">
                      {form.complaint_entries.map((entry, index) => {
                        const selectedItem = entry.complaint_item
                          ? complaintItems.find(
                              (item) =>
                                Number(item.id) === Number(entry.complaint_item)
                            )
                          : null

                        const label = selectedItem
                          ? `${selectedItem.name}${
                              selectedItem.malayalam_name
                                ? ` (${selectedItem.malayalam_name})`
                                : ''
                            }`
                          : entry.custom_text
                        return (
                          <div
                            key={`${entry.complaint_item || 'custom'}-${index}`}
                            className="flex items-center justify-between gap-3 rounded-lg border bg-blue-50 px-3 py-2"
                          >
                            <span className="text-sm text-gray-700">
                              {label}
                            </span>

                            {!pendingJobCardId && (
                              <button
                                type="button"
                                onClick={() => removeComplaint(index)}
                                className="text-sm font-medium text-red-600 hover:text-red-700"
                              >
                                Remove
                              </button>
                            )}
                          </div>
                        )
                      })}
                    </div>
                  )}
                </div>
              </div>


              {/* ADVISOR NOTES */}

              <div>
                <label className="mb-1 block text-sm font-medium text-gray-700">
                  Advisor Notes
                </label>

                <textarea
                  name="advisor_notes"
                  value={form.advisor_notes}
                  onChange={handleChange}
                  rows="3"
                  disabled={Boolean(pendingJobCardId)}
                  className="w-full rounded-lg border px-3 py-2"
                  placeholder="Enter initial customer complaints or receiving notes"
                />
              </div>

              {/* SUBMIT */}

              <button
                type="submit"
                disabled={saving}
                className="rounded-lg bg-blue-600 px-5 py-2.5 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50"
              >
                {saving
                  ? 'Saving...'
                  : Object.values(compressingPhotos).some(Boolean)
                    ? 'Preparing Photos...'
                    : pendingJobCardId
                      ? 'Retry Upload'
                      : 'Create Job Card & Upload Photos'}
              </button>

            </form>
          </div>
        </>
      )}

      {!isReceivingPage && (
        <>
          {/* JOB CARD LIST */}

          <div className="rounded-xl border bg-white p-5 shadow-sm">

        <div className="mb-4 flex flex-wrap items-center justify-between gap-3">

          <div className="flex items-center gap-2">
            <ClipboardList size={20} className="text-blue-600" />

            <h2 className="text-lg font-semibold text-gray-800">
              Job Cards
            </h2>

            <span className="rounded-full bg-gray-100 px-2 py-1 text-xs text-gray-600">
              {filteredJobCards.length}
            </span>
          </div>

          <div className="relative w-full md:w-72">
            <Search
              size={16}
              className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400"
            />

            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search job cards..."
              className="w-full rounded-lg border py-2 pl-9 pr-3 text-sm"
            />
          </div>

        </div>

        {loading ? (
          <p className="py-8 text-center text-sm text-gray-500">
            Loading job cards...
          </p>
        ) : filteredJobCards.length === 0 ? (
          <p className="py-8 text-center text-sm text-gray-500">
            No job cards found.
          </p>
        ) : (

          <div className="overflow-x-auto">

            <table className="w-full min-w-[850px] text-left text-sm">

              <thead className="bg-gray-50 text-gray-600">
                <tr>
                  <th className="px-4 py-3">Job Card</th>
                  <th className="px-4 py-3">Customer</th>
                  <th className="px-4 py-3">Vehicle</th>
                  <th className="px-4 py-3">Odometer</th>
                  <th className="px-4 py-3">Received</th>
                  <th className="px-4 py-3">Status</th>
                  <th className="px-4 py-3">Photos</th>
                  <th className="px-4 py-3">Worksheet</th>
                </tr>
              </thead>

              <tbody className="divide-y">

                {filteredJobCards.map((job) => (
                  <Fragment key={job.id}>

                    <tr className="hover:bg-gray-50">

                      <td className="px-4 py-3 font-medium text-blue-700">
                        {job.job_card_number}
                      </td>

                      <td className="px-4 py-3">
                        {job.customer_name}
                      </td>

                      <td className="px-4 py-3">
                        <div>{job.vehicle_registration}</div>

                        <div className="text-xs text-gray-500">
                          {job.vehicle_model_name}
                        </div>
                      </td>

                      <td className="px-4 py-3">
                        {Number(
                          job.odometer_reading
                        ).toLocaleString()} km
                      </td>

                      <td className="px-4 py-3">
                        {job.received_at
                          ? new Date(
                              job.received_at
                            ).toLocaleDateString()
                          : '—'}
                      </td>

                      <td className="px-4 py-3">
                        <span
                          className={`rounded-full px-2.5 py-1 text-xs font-medium ${
                            statusStyle[job.status] ||
                            'bg-gray-100 text-gray-700'
                          }`}
                        >
                          {job.status}
                        </span>
                      </td>

                      <td className="px-4 py-3">
                        <button
                          type="button"
                          onClick={() => handleViewPhotos(job.id)}
                          className="flex items-center gap-1 text-blue-600 hover:text-blue-800"
                        >
                          <Eye size={16} />

                          {expandedJobId === job.id
                            ? 'Hide'
                            : 'View'}
                        </button>
                      </td>
                      <td className="px-4 py-3">
                        <button
                          type="button"
                          onClick={() =>
                            navigate(`/advisor/job-cards/${job.id}/worksheet`)
                          }
                          className="flex items-center gap-1 rounded-lg bg-blue-600 px-3 py-2 text-xs font-medium text-white hover:bg-blue-700"
                        >
                          <FileText size={15} />
                          Worksheet
                        </button>
                      </td>

                    </tr>

                    {expandedJobId === job.id && (
                      <tr>
                        <td
                          colSpan="8"
                          className="bg-gray-50 px-4 py-4"
                        >
                          {!jobPhotos[job.id] ? (
                            <p className="text-sm text-gray-500">
                              Loading photos...
                            </p>
                          ) : jobPhotos[job.id].length === 0 ? (
                            <p className="text-sm text-gray-500">
                              No photos uploaded for this job card.
                            </p>
                          ) : (
                            <div className="grid grid-cols-2 gap-4 md:grid-cols-4">

                              {jobPhotos[job.id].map((photo) => (
                                <div key={photo.id}>
                                  <img
                                    src={getPhotoUrl(photo.photo)}
                                    alt={
                                      photo.caption ||
                                      photo.photo_type
                                    }
                                    className="h-36 w-full rounded-lg object-cover"
                                  />

                                  <p className="mt-1 text-xs font-medium text-gray-700">
                                    {photo.photo_type}
                                  </p>
                                </div>
                              ))}

                            </div>
                          )}
                        </td>
                      </tr>
                    )}

                  </Fragment>
                ))}

              </tbody>
            </table>

          </div>
        )}

          </div>
        </>
      )}
    </div>
  )
}

export default JobCardManagement
