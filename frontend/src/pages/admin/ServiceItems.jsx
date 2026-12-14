
import { useEffect, useState } from 'react'
import {
  Plus,
  Pencil,
  Trash2,
  RefreshCw,
  Save,
  X,
  Wrench,
} from 'lucide-react'
import api from '../../api/axios'

const segments = [
  { value: 'HATCHBACK', label: 'Hatchback' },
  { value: 'SEDAN', label: 'Sedan' },
  { value: 'SUV', label: 'SUV' },
  { value: 'MUV', label: 'MUV' },
  { value: 'COMMERCIAL', label: 'Commercial' },
]

const initialForm = {
  category: '',
  code: '',
  name: '',
  malayalam_name: '',
  sac_code: '',
  tax_percentage: '0',
  standard_hours: '0',
  requires_parts: false,
  is_common: false,
  sort_order: 0,
  is_active: true,
  vehicle_prices: segments.map((segment) => ({
    vehicle_segment: segment.value,
    labour_rate: '0',
  })),
}

export default function ServiceItems() {
  const [items, setItems] = useState([])
  const [categories, setCategories] = useState([])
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
      const [itemsResponse, categoriesResponse] = await Promise.all([
        api.get('/workshop/service-items/'),
        api.get('/workshop/service-categories/'),
      ])

      setItems(itemsResponse.data)
      setCategories(categoriesResponse.data)
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Unable to load service items.'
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

  function handlePriceChange(segment, value) {
    setForm((current) => ({
      ...current,
      vehicle_prices: current.vehicle_prices.map((price) =>
        price.vehicle_segment === segment
          ? { ...price, labour_rate: value }
          : price
      ),
    }))

    setError('')
    setMessage('')
  }

  function resetForm() {
    setForm({
      ...initialForm,
      vehicle_prices: initialForm.vehicle_prices.map((price) => ({
        ...price,
      })),
    })
    setEditingId(null)
    setError('')
    setMessage('')
  }

  function handleEdit(item) {
    const existingPrices = item.vehicle_prices || []

    setForm({
      category: String(item.category),
      code: item.code,
      name: item.name,
      malayalam_name: item.malayalam_name || '',
      sac_code: item.sac_code || '',
      tax_percentage: String(item.tax_percentage),
      standard_hours: String(item.standard_hours),
      requires_parts: item.requires_parts,
      is_common: item.is_common,
      sort_order: item.sort_order,
      is_active: item.is_active,
      vehicle_prices: segments.map((segment) => {
        const existing = existingPrices.find(
          (price) => price.vehicle_segment === segment.value
        )

        return {
          vehicle_segment: segment.value,
          labour_rate: existing
            ? String(existing.labour_rate)
            : '0',
        }
      }),
    })

    setEditingId(item.id)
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
      category: Number(form.category),
      tax_percentage: Number(form.tax_percentage),
      standard_hours: Number(form.standard_hours),
      sort_order: Number(form.sort_order),
      vehicle_prices: form.vehicle_prices.map((price) => ({
        vehicle_segment: price.vehicle_segment,
        labour_rate: Number(price.labour_rate),
      })),
    }

    try {
      if (editingId) {
        await api.patch(
          `/workshop/service-items/${editingId}/`,
          payload
        )
        setMessage('Service item updated successfully.')
      } else {
        await api.post('/workshop/service-items/', payload)
        setMessage('Service item created successfully.')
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
        : 'Unable to save service item.'

      setError(detail)
    } finally {
      setSaving(false)
    }
  }

  async function handleToggle(item) {
    setError('')
    setMessage('')

    try {
      await api.patch(
        `/workshop/service-items/${item.id}/`,
        { is_active: !item.is_active }
      )

      setMessage('Service item status updated successfully.')
      await loadData()
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Unable to update service item status.'
      )
    }
  }

  async function handleDelete(item) {
    const confirmed = window.confirm(
      `Are you sure you want to delete "${item.name}"?`
    )

    if (!confirmed) return

    setError('')
    setMessage('')

    try {
      await api.delete(
        `/workshop/service-items/${item.id}/delete/`
      )

      setMessage('Service item deleted successfully.')

      if (editingId === item.id) {
        resetForm()
      }

      await loadData()
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Unable to delete service item.'
      )
    }
  }

  return (
    <div className="space-y-6">

      {/* Page Header */}
      <div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-center">
        <div>
          <h1 className="text-2xl font-bold text-slate-800">
            Service Items
          </h1>

          <p className="mt-1 text-sm text-slate-500">
            Manage workshop services and vehicle-wise labour prices.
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
            {editingId ? 'Edit Service Item' : 'Add Service Item'}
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
            <label className="block">
              <span className="mb-1.5 block text-sm font-medium text-slate-700">
                Service Category *
              </span>

              <select
                name="category"
                value={form.category}
                onChange={handleChange}
                required
                className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2.5 text-sm outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
              >
                <option value="">Select category</option>

                {categories.map((category) => (
                  <option key={category.id} value={category.id}>
                    {category.name}
                  </option>
                ))}
              </select>
            </label>

            <FormField
              label="Service Code"
              name="code"
              value={form.code}
              onChange={handleChange}
              placeholder="Example: OIL001"
              required
            />

            <FormField
              label="Service Name"
              name="name"
              value={form.name}
              onChange={handleChange}
              placeholder="Example: Engine Oil Change"
              required
            />

            <FormField
              label="Malayalam Name"
              name="malayalam_name"
              value={form.malayalam_name}
              onChange={handleChange}
              placeholder="സർവീസ് പേര്"
            />

            <FormField
              label="SAC Code"
              name="sac_code"
              value={form.sac_code}
              onChange={handleChange}
              placeholder="Enter SAC code"
            />

            <FormField
              label="Tax Percentage (%)"
              name="tax_percentage"
              type="number"
              value={form.tax_percentage}
              onChange={handleChange}
              min="0"
              max="100"
              step="0.01"
              required
            />

            <FormField
              label="Standard Labour Hours"
              name="standard_hours"
              type="number"
              value={form.standard_hours}
              onChange={handleChange}
              min="0"
              step="0.01"
              required
            />

            <FormField
              label="Sort Order"
              name="sort_order"
              type="number"
              value={form.sort_order}
              onChange={handleChange}
              min="0"
            />
          </div>
        </div>

        {/* Service Options */}
        <div className="border-t border-slate-100 pt-4">
          <h3 className="mb-3 text-sm font-semibold text-slate-700">
            Service Options
          </h3>

          <div className="flex flex-wrap gap-6">
            <CheckboxField
              name="requires_parts"
              checked={form.requires_parts}
              onChange={handleChange}
              label="Requires Parts"
            />

            <CheckboxField
              name="is_common"
              checked={form.is_common}
              onChange={handleChange}
              label="Common Service"
            />

            <CheckboxField
              name="is_active"
              checked={form.is_active}
              onChange={handleChange}
              label="Active Service"
            />
          </div>
        </div>

        {/* Vehicle-wise Labour Prices */}
        <div className="border-t border-slate-100 pt-4">
          <h3 className="mb-1 text-sm font-semibold text-slate-700">
            Vehicle-wise Labour Prices
          </h3>

          <p className="mb-4 text-xs text-slate-500">
            Enter the standard labour rate for each vehicle segment.
          </p>

          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {segments.map((segment) => {
              const price = form.vehicle_prices.find(
                (item) => item.vehicle_segment === segment.value
              )

              return (
                <FormField
                  key={segment.value}
                  label={`${segment.label} Labour Rate (₹)`}
                  name={`price_${segment.value}`}
                  type="number"
                  value={price?.labour_rate ?? '0'}
                  onChange={(event) =>
                    handlePriceChange(
                      segment.value,
                      event.target.value
                    )
                  }
                  min="0"
                  step="0.01"
                  required
                />
              )
            })}
          </div>
        </div>

        {/* Submit */}
        <div className="flex justify-end border-t border-slate-100 pt-4">
          <button
            type="submit"
            disabled={saving || categories.length === 0}
            className="flex items-center gap-2 rounded-lg bg-blue-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-60"
          >
            {editingId ? <Save size={17} /> : <Plus size={17} />}

            {saving
              ? 'Saving...'
              : editingId
                ? 'Update Service Item'
                : 'Add Service Item'}
          </button>
        </div>
      </form>

      {/* Service Items List */}
      <div className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">
        <div className="border-b border-slate-100 px-6 py-4">
          <h2 className="font-semibold text-slate-800">
            All Service Items
          </h2>

          <p className="mt-1 text-sm text-slate-500">
            {items.length} service items found
          </p>
        </div>

        {loading ? (
          <div className="p-10 text-center text-sm text-slate-500">
            Loading service items...
          </div>
        ) : items.length === 0 ? (
          <div className="p-10 text-center">
            <Wrench className="mx-auto mb-3 text-slate-400" size={32} />
            <p className="text-sm text-slate-500">
              No service items found. Add your first service item above.
            </p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="bg-slate-50 text-xs uppercase text-slate-500">
                <tr>
                  <th className="px-6 py-3">Service</th>
                  <th className="px-6 py-3">Category</th>
                  <th className="px-6 py-3">Common</th>
                  <th className="px-6 py-3">Labour Prices</th>
                  <th className="px-6 py-3">Status</th>
                  <th className="px-6 py-3 text-right">Actions</th>
                </tr>
              </thead>

              <tbody className="divide-y divide-slate-100">
                {items.map((item) => (
                  <tr key={item.id} className="hover:bg-slate-50">
                    <td className="px-6 py-4">
                      <p className="font-medium text-slate-800">
                        {item.name}
                      </p>
                      <p className="mt-1 text-xs text-slate-500">
                        {item.code}
                      </p>
                    </td>

                    <td className="px-6 py-4 text-slate-600">
                      {item.category_name || '-'}
                    </td>

                    <td className="px-6 py-4">
                      {item.is_common ? 'Yes' : 'No'}
                    </td>

                    <td className="px-6 py-4">
                      <div className="space-y-1 text-xs text-slate-600">
                        {(item.vehicle_prices || []).map((price) => (
                          <p key={price.vehicle_segment}>
                            {price.vehicle_segment_display ||
                              price.vehicle_segment}
                            : ₹{price.labour_rate}
                          </p>
                        ))}
                      </div>
                    </td>

                    <td className="px-6 py-4">
                      <button
                        type="button"
                        onClick={() => handleToggle(item)}
                        className={`rounded-full px-3 py-1 text-xs font-semibold ${
                          item.is_active
                            ? 'bg-green-100 text-green-700'
                            : 'bg-slate-100 text-slate-600'
                        }`}
                      >
                        {item.is_active ? 'Active' : 'Inactive'}
                      </button>
                    </td>

                    <td className="px-6 py-4">
                      <div className="flex justify-end gap-2">
                        <button
                          type="button"
                          onClick={() => handleEdit(item)}
                          title="Edit service item"
                          className="rounded-lg p-2 text-blue-600 hover:bg-blue-50"
                        >
                          <Pencil size={17} />
                        </button>

                        <button
                          type="button"
                          onClick={() => handleDelete(item)}
                          title="Delete service item"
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
