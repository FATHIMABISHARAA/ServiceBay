
import { useEffect, useState } from 'react'
import {
  Plus,
  Pencil,
  Trash2,
  RefreshCw,
  Save,
  X,
  Package,
} from 'lucide-react'
import api from '../../api/axios'

const initialForm = {
  code: '',
  name: '',
  part_number: '',
  hsn_code: '',
  unit_of_measure: 'Piece',
  selling_price: '0',
  tax_rate: '18',
  is_active: true,
}

export default function Parts() {
  const [parts, setParts] = useState([])
  const [form, setForm] = useState(initialForm)
  const [editingId, setEditingId] = useState(null)

  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')

  async function loadData() {
    setLoading(true)
    setError('')

    try {
      const response = await api.get('/workshop/parts/')
      setParts(response.data)
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Unable to load parts.'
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
    setError('')
    setMessage('')
  }

  function handleEdit(part) {
    setForm({
      code: part.code,
      name: part.name,
      part_number: part.part_number || '',
      hsn_code: part.hsn_code || '',
      unit_of_measure: part.unit_of_measure,
      selling_price: String(part.selling_price),
      tax_rate: String(part.tax_rate),
      is_active: part.is_active,
    })

    setEditingId(part.id)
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
      selling_price: Number(form.selling_price),
      tax_rate: Number(form.tax_rate),
    }

    try {
      if (editingId) {
        await api.patch(
          `/workshop/parts/${editingId}/`,
          payload
        )
        setMessage('Part updated successfully.')
      } else {
        await api.post('/workshop/parts/', payload)
        setMessage('Part created successfully.')
      }

      resetForm()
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
        : 'Unable to save part.'

      setError(detail)
    } finally {
      setSaving(false)
    }
  }

  async function handleToggle(part) {
    setError('')
    setMessage('')

    try {
      await api.patch(
        `/workshop/parts/${part.id}/`,
        { is_active: !part.is_active }
      )

      setMessage('Part status updated successfully.')
      await loadData()
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Unable to update part status.'
      )
    }
  }

  async function handleDelete(part) {
    const confirmed = window.confirm(
      `Are you sure you want to delete "${part.name}"?`
    )

    if (!confirmed) return

    setError('')
    setMessage('')

    try {
      await api.delete(
        `/workshop/parts/${part.id}/delete/`
      )

      setMessage('Part deleted successfully.')

      if (editingId === part.id) {
        resetForm()
      }

      await loadData()
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Unable to delete part.'
      )
    }
  }

  return (
    <div className="space-y-6">

      {/* Page Header */}
      <div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-center">
        <div>
          <h1 className="text-2xl font-bold text-slate-800">
            Parts Management
          </h1>

          <p className="mt-1 text-sm text-slate-500">
            Manage workshop spare parts and selling prices.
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

      {/* Messages */}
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

      {/* Add / Edit Form */}
      <form
        onSubmit={handleSubmit}
        className="space-y-5 rounded-xl border border-slate-200 bg-white p-6 shadow-sm"
      >
        <div className="flex items-center justify-between border-b border-slate-100 pb-3">
          <h2 className="font-semibold text-slate-800">
            {editingId ? 'Edit Part' : 'Add Part'}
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

        {/* Basic Details */}
        <div>
          <h3 className="mb-3 text-sm font-semibold text-slate-700">
            Basic Details
          </h3>

          <div className="grid gap-4 md:grid-cols-2">
            <FormField
              label="Part Code"
              name="code"
              value={form.code}
              onChange={handleChange}
              placeholder="Example: OILFILTER001"
              required
            />

            <FormField
              label="Part Name"
              name="name"
              value={form.name}
              onChange={handleChange}
              placeholder="Example: Engine Oil Filter"
              required
            />

            <FormField
              label="Part Number"
              name="part_number"
              value={form.part_number}
              onChange={handleChange}
              placeholder="Enter part number"
            />

            <FormField
              label="HSN Code"
              name="hsn_code"
              value={form.hsn_code}
              onChange={handleChange}
              placeholder="Enter HSN code"
            />

            <FormField
              label="Unit of Measure"
              name="unit_of_measure"
              value={form.unit_of_measure}
              onChange={handleChange}
              placeholder="Example: Piece, Set, Litre"
              required
            />

            <FormField
              label="Selling Price (₹)"
              name="selling_price"
              type="number"
              value={form.selling_price}
              onChange={handleChange}
              min="0"
              step="0.01"
              required
            />

            <FormField
              label="Tax Rate (%)"
              name="tax_rate"
              type="number"
              value={form.tax_rate}
              onChange={handleChange}
              min="0"
              max="100"
              step="0.01"
              required
            />
          </div>
        </div>

        {/* Part Options */}
        <div className="border-t border-slate-100 pt-4">
          <h3 className="mb-3 text-sm font-semibold text-slate-700">
            Part Options
          </h3>

          <CheckboxField
            name="is_active"
            checked={form.is_active}
            onChange={handleChange}
            label="Active Part"
          />
        </div>

        {/* Submit */}
        <div className="flex justify-end border-t border-slate-100 pt-4">
          <button
            type="submit"
            disabled={saving}
            className="flex items-center gap-2 rounded-lg bg-blue-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-60"
          >
            {editingId ? <Save size={17} /> : <Plus size={17} />}

            {saving
              ? 'Saving...'
              : editingId
                ? 'Update Part'
                : 'Add Part'}
          </button>
        </div>
      </form>

      {/* Parts List */}
      <div className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">
        <div className="border-b border-slate-100 px-6 py-4">
          <h2 className="font-semibold text-slate-800">
            All Parts
          </h2>

          <p className="mt-1 text-sm text-slate-500">
            {parts.length} parts found
          </p>
        </div>

        {loading ? (
          <div className="p-10 text-center text-sm text-slate-500">
            Loading parts...
          </div>
        ) : parts.length === 0 ? (
          <div className="p-10 text-center">
            <Package className="mx-auto mb-3 text-slate-400" size={32} />

            <p className="text-sm text-slate-500">
              No parts found. Add your first part above.
            </p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="bg-slate-50 text-xs uppercase text-slate-500">
                <tr>
                  <th className="px-6 py-3">Part</th>
                  <th className="px-6 py-3">Part Number</th>
                  <th className="px-6 py-3">HSN</th>
                  <th className="px-6 py-3">Unit</th>
                  <th className="px-6 py-3">Selling Price</th>
                  <th className="px-6 py-3">Tax</th>
                  <th className="px-6 py-3">Status</th>
                  <th className="px-6 py-3 text-right">Actions</th>
                </tr>
              </thead>

              <tbody className="divide-y divide-slate-100">
                {parts.map((part) => (
                  <tr key={part.id} className="hover:bg-slate-50">
                    <td className="px-6 py-4">
                      <p className="font-medium text-slate-800">
                        {part.name}
                      </p>

                      <p className="mt-1 text-xs text-slate-500">
                        {part.code}
                      </p>
                    </td>

                    <td className="px-6 py-4 text-slate-600">
                      {part.part_number || '-'}
                    </td>

                    <td className="px-6 py-4 text-slate-600">
                      {part.hsn_code || '-'}
                    </td>

                    <td className="px-6 py-4 text-slate-600">
                      {part.unit_of_measure}
                    </td>

                    <td className="px-6 py-4 font-medium text-slate-800">
                      ₹{Number(part.selling_price).toFixed(2)}
                    </td>

                    <td className="px-6 py-4 text-slate-600">
                      {part.tax_rate}%
                    </td>

                    <td className="px-6 py-4">
                      <button
                        type="button"
                        onClick={() => handleToggle(part)}
                        className={`rounded-full px-3 py-1 text-xs font-semibold ${
                          part.is_active
                            ? 'bg-green-100 text-green-700'
                            : 'bg-slate-100 text-slate-600'
                        }`}
                      >
                        {part.is_active ? 'Active' : 'Inactive'}
                      </button>
                    </td>

                    <td className="px-6 py-4">
                      <div className="flex justify-end gap-2">
                        <button
                          type="button"
                          onClick={() => handleEdit(part)}
                          title="Edit part"
                          className="rounded-lg p-2 text-blue-600 hover:bg-blue-50"
                        >
                          <Pencil size={17} />
                        </button>

                        <button
                          type="button"
                          onClick={() => handleDelete(part)}
                          title="Delete part"
                          className="rounded-lg p-2 text-red-600 hover:bg-red-50"
                        >
                          <Trash2 size={17} />
                        </button>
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
  type = 'text',
  placeholder = '',
  required = false,
  min,
  max,
  step,
}) {
  return (
    <label className="block">
      <span className="mb-1.5 block text-sm font-medium text-slate-700">
        {label}
      </span>

      <input
        name={name}
        type={type}
        value={value}
        onChange={onChange}
        placeholder={placeholder}
        required={required}
        min={min}
        max={max}
        step={step}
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
