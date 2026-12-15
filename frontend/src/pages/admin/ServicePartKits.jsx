
import { useCallback, useEffect, useState } from 'react'
import { Plus, Pencil, Trash2, RefreshCw, X } from 'lucide-react'
import api from '../../api/axios'

function ServicePartKits() {
  const [kits, setKits] = useState([])
  const [services, setServices] = useState([])
  const [parts, setParts] = useState([])

  const [loading, setLoading] = useState(false)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')

  const [showForm, setShowForm] = useState(false)
  const [editingKit, setEditingKit] = useState(null)

  const [serviceItem, setServiceItem] = useState('')
  const [part, setPart] = useState('')
  const [vehicleSegment, setVehicleSegment] = useState('')
  const [quantity, setQuantity] = useState('1.00')
  const [isOptional, setIsOptional] = useState(false)
  const [isActive, setIsActive] = useState(true)

  const getList = (data) => {
    if (Array.isArray(data)) return data
    return data?.results || []
  }

  const getErrorMessage = (err) => {
    const data = err.response?.data

    if (typeof data === 'string') return data
    if (data && typeof data === 'object') {
      return Object.entries(data)
        .map(([key, value]) => {
          const detail = Array.isArray(value)
            ? value.join(', ')
            : typeof value === 'object'
              ? JSON.stringify(value)
              : value

          return `${key}: ${detail}`
        })
        .join(' | ')
    }

    return 'Something went wrong. Please try again.'
  }

    const fetchData = useCallback(async () => {
      setLoading(true)
      setError('')

      try {
        const [kitsResponse, servicesResponse, partsResponse] =
          await Promise.all([
            api.get('/workshop/service-part-kits/'),
            api.get('/workshop/service-items/'),
            api.get('/workshop/parts/'),
          ])

        setKits(getList(kitsResponse.data))
        setServices(getList(servicesResponse.data))
        setParts(getList(partsResponse.data))
      } catch (err) {
        setError(getErrorMessage(err))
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

  const resetForm = () => {
    setServiceItem('')
    setPart('')
    setVehicleSegment('')
    setQuantity('1.00')
    setIsOptional(false)
    setIsActive(true)
    setEditingKit(null)
    setShowForm(false)
  }

  const handleEdit = (kit) => {
    setEditingKit(kit)
    setServiceItem(String(kit.service_item))
    setPart(String(kit.part))
    setVehicleSegment(kit.vehicle_segment || '')
    setQuantity(String(kit.quantity))
    setIsOptional(kit.is_optional)
    setIsActive(kit.is_active)
    setShowForm(true)
    setError('')
    setMessage('')
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setSaving(true)
    setError('')
    setMessage('')

    const payload = {
      service_item: Number(serviceItem),
      part: Number(part),
      vehicle_segment: vehicleSegment,
      quantity: quantity,
      is_optional: isOptional,
      is_active: isActive,
    }

    try {
      if (editingKit) {
        await api.patch(
          `/workshop/service-part-kits/${editingKit.id}/`,
          payload
        )
        setMessage('Service part kit updated successfully.')
      } else {
        await api.post('/workshop/service-part-kits/', payload)
        setMessage('Service part kit created successfully.')
      }

      resetForm()
      await fetchData()
    } catch (err) {
      setError(getErrorMessage(err))
    } finally {
      setSaving(false)
    }
  }

  const handleToggleStatus = async (kit) => {
    setError('')
    setMessage('')

    try {
      await api.patch(
        `/workshop/service-part-kits/${kit.id}/`,
        { is_active: !kit.is_active }
      )

      setMessage('Status updated successfully.')
      await fetchData()
    } catch (err) {
      setError(getErrorMessage(err))
    }
  }

  const handleDelete = async (kit) => {
    if (!window.confirm(
      `Delete the part "${kit.part_name}" from "${kit.service_item_name}"?`
    )) {
      return
    }

    setError('')
    setMessage('')

    try {
      await api.delete(
        `/workshop/service-part-kits/${kit.id}/delete/`
      )

      setMessage('Service part kit deleted successfully.')
      await fetchData()
    } catch (err) {
      setError(getErrorMessage(err))
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-800">
            Service Part Kits
          </h1>
          <p className="mt-1 text-sm text-slate-500">
            Configure parts required for each service item.
          </p>
        </div>

        <div className="flex gap-2">
          <button
            onClick={fetchData}
            disabled={loading}
            className="flex items-center gap-2 rounded-lg border border-slate-300 px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50"
          >
            <RefreshCw size={16} />
            Refresh
          </button>

          <button
            onClick={() => {
              resetForm()
              setShowForm(true)
              setError('')
              setMessage('')
            }}
            className="flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700"
          >
            <Plus size={16} />
            Add Part Kit
          </button>
        </div>
      </div>

      {error && (
        <div className="rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700">
          {error}
        </div>
      )}

      {message && (
        <div className="rounded-lg border border-green-200 bg-green-50 p-3 text-sm text-green-700">
          {message}
        </div>
      )}

      {showForm && (
        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="mb-5 flex items-center justify-between">
            <h2 className="text-lg font-semibold text-slate-800">
              {editingKit ? 'Edit Part Kit' : 'Add Part Kit'}
            </h2>

            <button
              type="button"
              onClick={resetForm}
              className="rounded-lg p-2 text-slate-500 hover:bg-slate-100"
            >
              <X size={20} />
            </button>
          </div>

          <form onSubmit={handleSubmit} className="space-y-4">
            <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
              <div>
                <label className="mb-1 block text-sm font-medium text-slate-700">
                  Service Item *
                </label>

                <select
                  value={serviceItem}
                  onChange={(e) => setServiceItem(e.target.value)}
                  required
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                >
                  <option value="">Select service item</option>
                  {services.filter((item) => item.is_active).map((item) => (
                    <option key={item.id} value={item.id}>
                      {item.code} - {item.name}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="mb-1 block text-sm font-medium text-slate-700">
                  Part *
                </label>

                <select
                  value={part}
                  onChange={(e) => setPart(e.target.value)}
                  required
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                >
                  <option value="">Select part</option>
                  {parts.filter((item) => item.is_active).map((item) => (
                    <option key={item.id} value={item.id}>
                      {item.code} - {item.name}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="mb-1 block text-sm font-medium text-gray-700">
                  Vehicle Segment
                </label>
                <select
                  value={vehicleSegment}
                  onChange={(e) => setVehicleSegment(e.target.value)}
                  className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm"
                >
                  <option value="">All Vehicle Segments</option>
                  <option value="HATCHBACK">Hatchback</option>
                  <option value="SEDAN">Sedan</option>
                  <option value="SUV">SUV</option>
                  <option value="MUV">MUV</option>
                  <option value="COMMERCIAL">Commercial</option>
                </select>
                <p className="mt-1 text-xs text-gray-500">
                  Choose a specific segment or leave as All Vehicle Segments.
                </p>
              </div>

              <div>
                <label className="mb-1 block text-sm font-medium text-slate-700">
                  Quantity *
                </label>

                <input
                  type="number"
                  min="0.01"
                  step="0.01"
                  value={quantity}
                  onChange={(e) => setQuantity(e.target.value)}
                  required
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                />
              </div>
            </div>

            <div className="flex flex-wrap gap-6">
              <label className="flex items-center gap-2 text-sm text-slate-700">
                <input
                  type="checkbox"
                  checked={isOptional}
                  onChange={(e) => setIsOptional(e.target.checked)}
                  className="h-4 w-4"
                />
                Optional part
              </label>

              <label className="flex items-center gap-2 text-sm text-slate-700">
                <input
                  type="checkbox"
                  checked={isActive}
                  onChange={(e) => setIsActive(e.target.checked)}
                  className="h-4 w-4"
                />
                Active
              </label>
            </div>

            <div className="flex flex-wrap gap-3 pt-2">
              <button
                type="submit"
                disabled={saving}
                className="rounded-lg bg-blue-600 px-5 py-2 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50"
              >
                {saving ? 'Saving...' : editingKit ? 'Update Kit' : 'Save Kit'}
              </button>

              <button
                type="button"
                onClick={resetForm}
                className="rounded-lg border border-slate-300 px-5 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50"
              >
                Cancel
              </button>
            </div>
          </form>
        </div>
      )}

      <div className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">
        <div className="overflow-x-auto">
          <table className="w-full min-w-[750px] text-left text-sm">
            <thead className="bg-slate-50 text-xs uppercase text-slate-600">
              <tr>
                <th className="px-4 py-3">Service Item</th>
                <th className="px-4 py-3">Part</th>
                <th className="px-4 py-3 text-left">Vehicle Segment</th>
                <th className="px-4 py-3">Quantity</th>
                <th className="px-4 py-3">Type</th>
                <th className="px-4 py-3">Status</th>
                <th className="px-4 py-3">Actions</th>
              </tr>
            </thead>

            <tbody className="divide-y divide-slate-100">
              {loading ? (
                <tr>
                  <td colSpan="7" className="px-4 py-8 text-center text-slate-500">
                    Loading part kits...
                  </td>
                </tr>
              ) : kits.length === 0 ? (
                <tr>
                  <td colSpan="7" className="px-4 py-8 text-center text-slate-500">
                    No service part kits found.
                  </td>
                </tr>
              ) : (
                kits.map((kit) => (
                  <tr key={kit.id} className="hover:bg-slate-50">
                    <td className="px-4 py-3 font-medium text-slate-800">
                      {kit.service_item_name}
                    </td>

                    <td className="px-4 py-3 text-slate-700">
                      {kit.part_code} - {kit.part_name}
                    </td>
                    <td className="px-4 py-3 text-sm text-gray-700">
                      {kit.vehicle_segment_display || 'All Segments'}
                    </td>

                    <td className="px-4 py-3 text-slate-700">
                      {kit.quantity}
                    </td>

                    <td className="px-4 py-3">
                      <span className={`rounded-full px-2 py-1 text-xs font-medium ${
                        kit.is_optional
                          ? 'bg-amber-100 text-amber-700'
                          : 'bg-blue-100 text-blue-700'
                      }`}>
                        {kit.is_optional ? 'Optional' : 'Required'}
                      </span>
                    </td>

                    <td className="px-4 py-3">
                      <button
                        onClick={() => handleToggleStatus(kit)}
                        className={`rounded-full px-2 py-1 text-xs font-medium ${
                          kit.is_active
                            ? 'bg-green-100 text-green-700'
                            : 'bg-slate-100 text-slate-600'
                        }`}
                      >
                        {kit.is_active ? 'Active' : 'Inactive'}
                      </button>
                    </td>

                    <td className="px-4 py-3">
                      <div className="flex items-center gap-2">
                        <button
                          onClick={() => handleEdit(kit)}
                          title="Edit"
                          className="rounded-lg p-2 text-blue-600 hover:bg-blue-50"
                        >
                          <Pencil size={16} />
                        </button>

                        <button
                          onClick={() => handleDelete(kit)}
                          title="Delete"
                          className="rounded-lg p-2 text-red-600 hover:bg-red-50"
                        >
                          <Trash2 size={16} />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}

export default ServicePartKits
