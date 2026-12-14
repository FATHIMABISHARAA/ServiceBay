
import { useEffect, useState } from 'react'
import {
  Plus,
  Pencil,
  Trash2,
  RefreshCw,
  Search,
  Save,
  X,
  Car,
} from 'lucide-react'
import api from '../../api/axios'

const initialForm = {
  customer: '',
  vehicle_model: '',
  registration_number: '',
  is_active: true,
}

export default function VehicleManagement() {
  const [vehicles, setVehicles] = useState([])
  const [customers, setCustomers] = useState([])
  const [models, setModels] = useState([])

  const [form, setForm] = useState(initialForm)
  const [editingId, setEditingId] = useState(null)

  const [search, setSearch] = useState('')
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)

  const [error, setError] = useState('')
  const [message, setMessage] = useState('')

  async function loadData() {
    setLoading(true)
    setError('')

    try {
      const [vehicleResponse, customerResponse, modelResponse] =
        await Promise.all([
          api.get('/workshop/vehicles/'),
          api.get('/workshop/customers/'),
          api.get('/workshop/vehicle-models/'),
        ])

      setVehicles(
        Array.isArray(vehicleResponse.data)
          ? vehicleResponse.data
          : vehicleResponse.data.results || []
      )

      setCustomers(
        Array.isArray(customerResponse.data)
          ? customerResponse.data
          : customerResponse.data.results || []
      )

      setModels(
        Array.isArray(modelResponse.data)
          ? modelResponse.data
          : modelResponse.data.results || []
      )
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Unable to load vehicle information.'
      )
    } finally {
      setLoading(false)
    }
  }

    useEffect(() => {
      let cancelled = false

      Promise.resolve().then(() => {
        if (!cancelled) {
          loadData()
        }
      })

      return () => {
        cancelled = true
      }
    }, [])

  function handleChange(event) {
    const { name, value, type, checked } = event.target

    setForm((current) => ({
      ...current,
      [name]: type === 'checkbox' ? checked : value,
    }))

    setError('')
    setMessage('')
  }

  function resetForm() {
    setForm({ ...initialForm })
    setEditingId(null)
  }

  function handleEdit(vehicle) {
    setForm({
      customer: String(vehicle.customer),
      vehicle_model: String(vehicle.vehicle_model),
      registration_number: vehicle.registration_number,
      is_active: vehicle.is_active,
    })

    setEditingId(vehicle.id)
    setError('')
    setMessage('')
  }

  async function handleSubmit(event) {
    event.preventDefault()

    setSaving(true)
    setError('')
    setMessage('')

    const payload = {
      ...form,
      customer: Number(form.customer),
      vehicle_model: Number(form.vehicle_model),
      registration_number: form.registration_number.trim(),
    }

    try {
      if (editingId) {
        await api.patch(
          `/workshop/vehicles/${editingId}/`,
          payload
        )

        setMessage('Vehicle updated successfully.')
      } else {
        await api.post('/workshop/vehicles/', payload)

        setMessage('Vehicle added successfully.')
      }

      resetForm()
      await loadData()
    } catch (err) {
      const data = err.response?.data

      setError(
        data
          ? Object.entries(data)
              .map(([field, messages]) =>
                `${field}: ${
                  Array.isArray(messages)
                    ? messages.join(', ')
                    : messages
                }`
              )
              .join(' | ')
          : 'Unable to save vehicle.'
      )
    } finally {
      setSaving(false)
    }
  }

  async function handleToggle(vehicle) {
    setError('')
    setMessage('')

    try {
      await api.patch(
        `/workshop/vehicles/${vehicle.id}/`,
        { is_active: !vehicle.is_active }
      )

      setMessage('Vehicle status updated successfully.')
      await loadData()
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Unable to update vehicle status.'
      )
    }
  }

  async function handleDelete(vehicle) {
    if (!window.confirm(
      `Are you sure you want to delete ${vehicle.registration_number}?`
    )) return

    setError('')
    setMessage('')

    try {
      await api.delete(
        `/workshop/vehicles/${vehicle.id}/delete/`
      )

      setMessage('Vehicle deleted successfully.')

      if (editingId === vehicle.id) {
        resetForm()
      }

      await loadData()
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Unable to delete vehicle.'
      )
    }
  }

  const filteredVehicles = vehicles.filter((vehicle) => {
    const text = [
      vehicle.registration_number,
      vehicle.customer_name,
      vehicle.customer_phone,
      vehicle.make_name,
      vehicle.vehicle_model_name,
    ]
      .filter(Boolean)
      .join(' ')
      .toLowerCase()

    return text.includes(search.toLowerCase())
  })

  const activeCustomers = customers.filter(
    (customer) => customer.is_active
  )

  const activeModels = models.filter(
    (model) => model.is_active
  )

  const selectedModel = models.find(
    (model) => String(model.id) === String(form.vehicle_model)
  )

  return (
    <div className="space-y-6">

      <div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-center">
        <div>
          <h1 className="text-2xl font-bold text-slate-800">
            Vehicle Management
          </h1>

          <p className="mt-1 text-sm text-slate-500">
            Register and manage customer vehicles.
          </p>
        </div>

        <button
          type="button"
          onClick={loadData}
          disabled={loading}
          className="flex items-center gap-2 rounded-lg border border-slate-300 bg-white px-4 py-2.5 text-sm font-medium text-slate-700 hover:bg-slate-50 disabled:opacity-60"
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

      {message && (
        <div className="rounded-lg bg-green-50 p-3 text-sm text-green-700">
          {message}
        </div>
      )}

      {/* Vehicle Form */}
      <form
        onSubmit={handleSubmit}
        className="space-y-5 rounded-xl border border-slate-200 bg-white p-6 shadow-sm"
      >
        <div className="flex items-center justify-between border-b border-slate-100 pb-3">
          <h2 className="font-semibold text-slate-800">
            {editingId ? 'Edit Vehicle' : 'Add Vehicle'}
          </h2>

          {editingId && (
            <button
              type="button"
              onClick={resetForm}
              className="flex items-center gap-1 text-sm text-slate-500 hover:text-slate-800"
            >
              <X size={16} />
              Cancel
            </button>
          )}
        </div>

        <div className="grid gap-4 md:grid-cols-2">

          <label className="block">
            <span className="mb-1.5 block text-sm font-medium text-slate-700">
              Customer
            </span>

            <select
              name="customer"
              value={form.customer}
              onChange={handleChange}
              required
              className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2.5 text-sm outline-none focus:border-blue-500"
            >
              <option value="">Select customer</option>

              {activeCustomers.map((customer) => (
                <option key={customer.id} value={customer.id}>
                  {customer.name} - {customer.phone}
                </option>
              ))}
            </select>
          </label>

          <label className="block">
            <span className="mb-1.5 block text-sm font-medium text-slate-700">
              Vehicle Model
            </span>

            <select
              name="vehicle_model"
              value={form.vehicle_model}
              onChange={handleChange}
              required
              className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2.5 text-sm outline-none focus:border-blue-500"
            >
              <option value="">Select vehicle model</option>

              {activeModels.map((model) => (
                <option key={model.id} value={model.id}>
                  {model.make_name} - {model.name}
                </option>
              ))}
            </select>
          </label>

          <div>
            <label className="mb-1.5 block text-sm font-medium text-slate-700">
              Registration Number
            </label>

            <input
              name="registration_number"
              value={form.registration_number}
              onChange={handleChange}
              placeholder="Example: KL10AB1234"
              required
              className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm outline-none focus:border-blue-500"
            />
          </div>

          <div>
            <label className="mb-1.5 block text-sm font-medium text-slate-700">
              Vehicle Segment
            </label>

            <input
              value={selectedModel?.vehicle_segment_display || selectedModel?.vehicle_segment || ''}
              readOnly
              placeholder="Select vehicle model first"
              className="w-full rounded-lg border border-slate-300 bg-slate-50 px-3 py-2.5 text-sm text-slate-600"
            />
          </div>

        </div>

        {editingId && (
          <label className="flex items-center gap-2 text-sm font-medium text-slate-700">
            <input
              type="checkbox"
              name="is_active"
              checked={form.is_active}
              onChange={handleChange}
              className="h-4 w-4 rounded border-slate-300"
            />
            Active Vehicle
          </label>
        )}

        <div className="flex justify-end border-t border-slate-100 pt-4">
          <button
            type="submit"
            disabled={
              saving ||
              activeCustomers.length === 0 ||
              activeModels.length === 0
            }
            className="flex items-center gap-2 rounded-lg bg-blue-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-60"
          >
            {editingId ? <Save size={17} /> : <Plus size={17} />}

            {saving
              ? 'Saving...'
              : editingId
                ? 'Update Vehicle'
                : 'Add Vehicle'}
          </button>
        </div>

        {activeCustomers.length === 0 && (
          <p className="text-sm text-amber-700">
            Add and activate a customer before registering a vehicle.
          </p>
        )}

        {activeModels.length === 0 && (
          <p className="text-sm text-amber-700">
            Add and activate a vehicle model before registering a vehicle.
          </p>
        )}
      </form>

      {/* Vehicle List */}
      <div className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">

        <div className="border-b border-slate-100 p-4">
          <div className="relative max-w-sm">
            <Search
              size={18}
              className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400"
            />

            <input
              value={search}
              onChange={(event) => setSearch(event.target.value)}
              placeholder="Search registration, customer or model..."
              className="w-full rounded-lg border border-slate-300 py-2.5 pl-10 pr-3 text-sm outline-none focus:border-blue-500"
            />
          </div>
        </div>

        {loading ? (
          <div className="p-10 text-center text-sm text-slate-500">
            Loading vehicles...
          </div>
        ) : filteredVehicles.length === 0 ? (
          <EmptyState text="No vehicles found." />
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full min-w-[900px] text-left text-sm">
              <thead className="bg-slate-50 text-xs uppercase text-slate-500">
                <tr>
                  <th className="px-6 py-3">Registration</th>
                  <th className="px-6 py-3">Customer</th>
                  <th className="px-6 py-3">Make & Model</th>
                  <th className="px-6 py-3">Segment</th>
                  <th className="px-6 py-3">Status</th>
                  <th className="px-6 py-3 text-right">Actions</th>
                </tr>
              </thead>

              <tbody className="divide-y divide-slate-100">
                {filteredVehicles.map((vehicle) => (
                  <tr key={vehicle.id} className="hover:bg-slate-50">
                    <td className="px-6 py-4 font-semibold text-slate-800">
                      {vehicle.registration_number}
                    </td>

                    <td className="px-6 py-4">
                      <p className="font-medium text-slate-800">
                        {vehicle.customer_name}
                      </p>
                      <p className="text-xs text-slate-500">
                        {vehicle.customer_phone}
                      </p>
                    </td>

                    <td className="px-6 py-4 text-slate-600">
                      {vehicle.make_name} {vehicle.vehicle_model_name}
                    </td>

                    <td className="px-6 py-4 text-slate-600">
                      {vehicle.vehicle_segment}
                    </td>

                    <td className="px-6 py-4">
                      <StatusButton
                        active={vehicle.is_active}
                        onClick={() => handleToggle(vehicle)}
                      />
                    </td>

                    <td className="px-6 py-4">
                      <div className="flex justify-end gap-2">
                        <ActionButton
                          title="Edit vehicle"
                          onClick={() => handleEdit(vehicle)}
                          icon={<Pencil size={17} />}
                        />

                        <ActionButton
                          title="Delete vehicle"
                          onClick={() => handleDelete(vehicle)}
                          danger
                          icon={<Trash2 size={17} />}
                        />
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
  )
}

function StatusButton({ active, onClick }) {
  return (
    <button
      type="button"
      onClick={onClick}
      className={`rounded-full px-3 py-1 text-xs font-semibold ${
        active
          ? 'bg-green-100 text-green-700'
          : 'bg-slate-100 text-slate-600'
      }`}
    >
      {active ? 'Active' : 'Inactive'}
    </button>
  )
}

function EmptyState({ text }) {
  return (
    <div className="p-10 text-center">
      <Car className="mx-auto mb-3 text-slate-400" size={32} />
      <p className="text-sm text-slate-500">{text}</p>
    </div>
  )
}

function ActionButton({ title, onClick, icon, danger = false }) {
  return (
    <button
      type="button"
      onClick={onClick}
      title={title}
      className={`rounded-lg p-2 ${
        danger
          ? 'text-red-600 hover:bg-red-50'
          : 'text-blue-600 hover:bg-blue-50'
      }`}
    >
      {icon}
    </button>
  )
}
