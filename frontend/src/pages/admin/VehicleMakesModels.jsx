
import { useEffect, useState } from 'react'
import {
  Plus,
  Pencil,
  Trash2,
  RefreshCw,
  Save,
  X,
  Car,
} from 'lucide-react'
import api from '../../api/axios'

const initialMakeForm = {
  name: '',
  is_active: true,
}

const initialModelForm = {
  make: '',
  name: '',
  vehicle_segment: 'HATCHBACK',
  is_active: true,
}

const segments = [
  { value: 'HATCHBACK', label: 'Hatchback' },
  { value: 'SEDAN', label: 'Sedan' },
  { value: 'SUV', label: 'SUV' },
  { value: 'MUV', label: 'MUV' },
  { value: 'COMMERCIAL', label: 'Commercial' },
]

export default function VehicleMakesModels() {
  const [makes, setMakes] = useState([])
  const [models, setModels] = useState([])

  const [makeForm, setMakeForm] = useState(initialMakeForm)
  const [modelForm, setModelForm] = useState(initialModelForm)

  const [editingMakeId, setEditingMakeId] = useState(null)
  const [editingModelId, setEditingModelId] = useState(null)

  const [loading, setLoading] = useState(true)
  const [savingMake, setSavingMake] = useState(false)
  const [savingModel, setSavingModel] = useState(false)

  const [error, setError] = useState('')
  const [message, setMessage] = useState('')

  async function loadData() {
    setLoading(true)
    setError('')

    try {
      const [makeResponse, modelResponse] = await Promise.all([
        api.get('/workshop/vehicle-makes/'),
        api.get('/workshop/vehicle-models/'),
      ])

      setMakes(makeResponse.data)
      setModels(modelResponse.data)
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Unable to load vehicle makes and models.'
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

  function handleMakeChange(event) {
    const { name, value, type, checked } = event.target

    setMakeForm((current) => ({
      ...current,
      [name]: type === 'checkbox' ? checked : value,
    }))

    setError('')
    setMessage('')
  }

  function handleModelChange(event) {
    const { name, value, type, checked } = event.target

    setModelForm((current) => ({
      ...current,
      [name]: type === 'checkbox' ? checked : value,
    }))

    setError('')
    setMessage('')
  }

  function resetMakeForm() {
    setMakeForm({ ...initialMakeForm })
    setEditingMakeId(null)
  }

  function resetModelForm() {
    setModelForm({ ...initialModelForm })
    setEditingModelId(null)
  }

  function handleEditMake(make) {
    setMakeForm({
      name: make.name,
      is_active: make.is_active,
    })

    setEditingMakeId(make.id)
    setError('')
    setMessage('')
  }

  function handleEditModel(model) {
    setModelForm({
      make: String(model.make),
      name: model.name,
      vehicle_segment: model.vehicle_segment,
      is_active: model.is_active,
    })

    setEditingModelId(model.id)
    setError('')
    setMessage('')
  }

  async function handleMakeSubmit(event) {
    event.preventDefault()

    setSavingMake(true)
    setError('')
    setMessage('')

    try {
      if (editingMakeId) {
        await api.patch(
          `/workshop/vehicle-makes/${editingMakeId}/`,
          makeForm
        )
        setMessage('Vehicle make updated successfully.')
      } else {
        await api.post('/workshop/vehicle-makes/', makeForm)
        setMessage('Vehicle make created successfully.')
      }

      resetMakeForm()
      await loadData()
    } catch (err) {
      const data = err.response?.data

      const detail = data
        ? Object.entries(data)
            .map(([field, messages]) =>
              `${field}: ${
                Array.isArray(messages)
                  ? messages.join(', ')
                  : messages
              }`
            )
            .join(' | ')
        : 'Unable to save vehicle make.'

      setError(detail)
    } finally {
      setSavingMake(false)
    }
  }

  async function handleModelSubmit(event) {
    event.preventDefault()

    setSavingModel(true)
    setError('')
    setMessage('')

    const payload = {
      ...modelForm,
      make: Number(modelForm.make),
    }

    try {
      if (editingModelId) {
        await api.patch(
          `/workshop/vehicle-models/${editingModelId}/`,
          payload
        )
        setMessage('Vehicle model updated successfully.')
      } else {
        await api.post('/workshop/vehicle-models/', payload)
        setMessage('Vehicle model created successfully.')
      }

      resetModelForm()
      await loadData()
    } catch (err) {
      const data = err.response?.data

      const detail = data
        ? Object.entries(data)
            .map(([field, messages]) =>
              `${field}: ${
                Array.isArray(messages)
                  ? messages.join(', ')
                  : messages
              }`
            )
            .join(' | ')
        : 'Unable to save vehicle model.'

      setError(detail)
    } finally {
      setSavingModel(false)
    }
  }

  async function handleMakeToggle(make) {
    setError('')
    setMessage('')

    try {
      await api.patch(
        `/workshop/vehicle-makes/${make.id}/`,
        { is_active: !make.is_active }
      )

      setMessage('Vehicle make status updated successfully.')
      await loadData()
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Unable to update vehicle make status.'
      )
    }
  }

  async function handleModelToggle(model) {
    setError('')
    setMessage('')

    try {
      await api.patch(
        `/workshop/vehicle-models/${model.id}/`,
        { is_active: !model.is_active }
      )

      setMessage('Vehicle model status updated successfully.')
      await loadData()
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Unable to update vehicle model status.'
      )
    }
  }

  async function handleMakeDelete(make) {
    const hasModels = models.some(
      (model) => model.make === make.id
    )

    const warning = hasModels
      ? ` "${make.name}" has vehicle models. Deleting it will not delete those models. Continue?`
      : `Are you sure you want to delete "${make.name}"?`

    if (!window.confirm(warning)) return

    setError('')
    setMessage('')

    try {
      await api.delete(
        `/workshop/vehicle-makes/${make.id}/delete/`
      )

      setMessage('Vehicle make deleted successfully.')

      if (editingMakeId === make.id) {
        resetMakeForm()
      }

      await loadData()
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Unable to delete vehicle make.'
      )
    }
  }

  async function handleModelDelete(model) {
    if (!window.confirm(
      `Are you sure you want to delete "${model.name}"?`
    )) return

    setError('')
    setMessage('')

    try {
      await api.delete(
        `/workshop/vehicle-models/${model.id}/delete/`
      )

      setMessage('Vehicle model deleted successfully.')

      if (editingModelId === model.id) {
        resetModelForm()
      }

      await loadData()
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Unable to delete vehicle model.'
      )
    }
  }

  return (
    <div className="space-y-6">

      <div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-center">
        <div>
          <h1 className="text-2xl font-bold text-slate-800">
            Vehicle Makes & Models
          </h1>

          <p className="mt-1 text-sm text-slate-500">
            Manage vehicle manufacturers, models and segments.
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

      {/* Vehicle Make Form */}
      <form
        onSubmit={handleMakeSubmit}
        className="space-y-5 rounded-xl border border-slate-200 bg-white p-6 shadow-sm"
      >
        <div className="flex items-center justify-between border-b border-slate-100 pb-3">
          <h2 className="font-semibold text-slate-800">
            {editingMakeId ? 'Edit Vehicle Make' : 'Add Vehicle Make'}
          </h2>

          {editingMakeId && (
            <button
              type="button"
              onClick={resetMakeForm}
              className="flex items-center gap-1 text-sm text-slate-500 hover:text-slate-800"
            >
              <X size={16} />
              Cancel
            </button>
          )}
        </div>

        <div className="grid gap-4 md:grid-cols-2">
          <FormField
            label="Make Name"
            name="name"
            value={makeForm.name}
            onChange={handleMakeChange}
            placeholder="Example: Hyundai"
            required
          />
        </div>

        <CheckboxField
          name="is_active"
          checked={makeForm.is_active}
          onChange={handleMakeChange}
          label="Active Make"
        />

        <div className="flex justify-end border-t border-slate-100 pt-4">
          <button
            type="submit"
            disabled={savingMake}
            className="flex items-center gap-2 rounded-lg bg-blue-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-blue-700 disabled:opacity-60"
          >
            {editingMakeId ? <Save size={17} /> : <Plus size={17} />}
            {savingMake
              ? 'Saving...'
              : editingMakeId
                ? 'Update Make'
                : 'Add Make'}
          </button>
        </div>
      </form>

      {/* Vehicle Makes List */}
      <div className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">
        <div className="border-b border-slate-100 px-6 py-4">
          <h2 className="font-semibold text-slate-800">
            All Vehicle Makes
          </h2>
          <p className="mt-1 text-sm text-slate-500">
            {makes.length} makes found
          </p>
        </div>

        {loading ? (
          <div className="p-10 text-center text-sm text-slate-500">
            Loading vehicle makes...
          </div>
        ) : makes.length === 0 ? (
          <EmptyState text="No vehicle makes found. Add your first make above." />
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="bg-slate-50 text-xs uppercase text-slate-500">
                <tr>
                  <th className="px-6 py-3">Make</th>
                  <th className="px-6 py-3">Status</th>
                  <th className="px-6 py-3 text-right">Actions</th>
                </tr>
              </thead>

              <tbody className="divide-y divide-slate-100">
                {makes.map((make) => (
                  <tr key={make.id} className="hover:bg-slate-50">
                    <td className="px-6 py-4 font-medium text-slate-800">
                      {make.name}
                    </td>

                    <td className="px-6 py-4">
                      <StatusButton
                        active={make.is_active}
                        onClick={() => handleMakeToggle(make)}
                      />
                    </td>

                    <td className="px-6 py-4">
                      <div className="flex justify-end gap-2">
                        <ActionButton
                          title="Edit make"
                          onClick={() => handleEditMake(make)}
                          icon={<Pencil size={17} />}
                        />
                        <ActionButton
                          title="Delete make"
                          onClick={() => handleMakeDelete(make)}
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

      {/* Vehicle Model Form */}
      <form
        onSubmit={handleModelSubmit}
        className="space-y-5 rounded-xl border border-slate-200 bg-white p-6 shadow-sm"
      >
        <div className="flex items-center justify-between border-b border-slate-100 pb-3">
          <h2 className="font-semibold text-slate-800">
            {editingModelId ? 'Edit Vehicle Model' : 'Add Vehicle Model'}
          </h2>

          {editingModelId && (
            <button
              type="button"
              onClick={resetModelForm}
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
              Vehicle Make
            </span>

            <select
              name="make"
              value={modelForm.make}
              onChange={handleModelChange}
              required
              className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2.5 text-sm outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
            >
              <option value="">Select make</option>
              {makes.filter((make) => make.is_active).map((make) => (
                <option key={make.id} value={make.id}>
                  {make.name}
                </option>
              ))}
            </select>
          </label>

          <FormField
            label="Model Name"
            name="name"
            value={modelForm.name}
            onChange={handleModelChange}
            placeholder="Example: Creta"
            required
          />

          <label className="block">
            <span className="mb-1.5 block text-sm font-medium text-slate-700">
              Vehicle Segment
            </span>

            <select
              name="vehicle_segment"
              value={modelForm.vehicle_segment}
              onChange={handleModelChange}
              required
              className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2.5 text-sm outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
            >
              {segments.map((segment) => (
                <option key={segment.value} value={segment.value}>
                  {segment.label}
                </option>
              ))}
            </select>
          </label>
        </div>

        <CheckboxField
          name="is_active"
          checked={modelForm.is_active}
          onChange={handleModelChange}
          label="Active Model"
        />

        <div className="flex justify-end border-t border-slate-100 pt-4">
          <button
            type="submit"
            disabled={savingModel || makes.filter((make) => make.is_active).length === 0}
            className="flex items-center gap-2 rounded-lg bg-blue-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-60"
          >
            {editingModelId ? <Save size={17} /> : <Plus size={17} />}
            {savingModel
              ? 'Saving...'
              : editingModelId
                ? 'Update Model'
                : 'Add Model'}
          </button>
        </div>

        {makes.filter((make) => make.is_active).length === 0 && (
          <p className="text-sm text-amber-700">
            Add and activate a vehicle make before adding models.
          </p>
        )}
      </form>

      {/* Vehicle Models List */}
      <div className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">
        <div className="border-b border-slate-100 px-6 py-4">
          <h2 className="font-semibold text-slate-800">
            All Vehicle Models
          </h2>
          <p className="mt-1 text-sm text-slate-500">
            {models.length} models found
          </p>
        </div>

        {loading ? (
          <div className="p-10 text-center text-sm text-slate-500">
            Loading vehicle models...
          </div>
        ) : models.length === 0 ? (
          <EmptyState text="No vehicle models found. Add your first model above." />
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="bg-slate-50 text-xs uppercase text-slate-500">
                <tr>
                  <th className="px-6 py-3">Make</th>
                  <th className="px-6 py-3">Model</th>
                  <th className="px-6 py-3">Segment</th>
                  <th className="px-6 py-3">Status</th>
                  <th className="px-6 py-3 text-right">Actions</th>
                </tr>
              </thead>

              <tbody className="divide-y divide-slate-100">
                {models.map((model) => (
                  <tr key={model.id} className="hover:bg-slate-50">
                    <td className="px-6 py-4 text-slate-600">
                      {model.make_name}
                    </td>

                    <td className="px-6 py-4 font-medium text-slate-800">
                      {model.name}
                    </td>

                    <td className="px-6 py-4 text-slate-600">
                      {model.vehicle_segment_display}
                    </td>

                    <td className="px-6 py-4">
                      <StatusButton
                        active={model.is_active}
                        onClick={() => handleModelToggle(model)}
                      />
                    </td>

                    <td className="px-6 py-4">
                      <div className="flex justify-end gap-2">
                        <ActionButton
                          title="Edit model"
                          onClick={() => handleEditModel(model)}
                          icon={<Pencil size={17} />}
                        />
                        <ActionButton
                          title="Delete model"
                          onClick={() => handleModelDelete(model)}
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

function FormField({
  label,
  name,
  value,
  onChange,
  placeholder = '',
  required = false,
}) {
  return (
    <label className="block">
      <span className="mb-1.5 block text-sm font-medium text-slate-700">
        {label}
      </span>

      <input
        name={name}
        value={value}
        onChange={onChange}
        placeholder={placeholder}
        required={required}
        className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
      />
    </label>
  )
}

function CheckboxField({ name, checked, onChange, label }) {
  return (
    <label className="flex items-center gap-2 text-sm font-medium text-slate-700">
      <input
        type="checkbox"
        name={name}
        checked={checked}
        onChange={onChange}
        className="h-4 w-4 rounded border-slate-300 text-blue-600 focus:ring-blue-500"
      />
      {label}
    </label>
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

function EmptyState({ text }) {
  return (
    <div className="p-10 text-center">
      <Car className="mx-auto mb-3 text-slate-400" size={32} />
      <p className="text-sm text-slate-500">{text}</p>
    </div>
  )
}
