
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

const initialForm = {
  name: '',
  icon_reference: '',
  sort_order: 0,
  is_active: true,
}

export default function ServiceCategories() {
  const [categories, setCategories] = useState([])
  const [form, setForm] = useState(initialForm)
  const [editingId, setEditingId] = useState(null)

  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')

  async function loadCategories() {
    setLoading(true)
    setError('')

    try {
      const response = await api.get('/workshop/service-categories/')
      setCategories(response.data)
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Unable to load service categories.'
      )
    } finally {
      setLoading(false)
    }
  }

    useEffect(() => {
      let cancelled = false

      Promise.resolve().then(() => {
        if (!cancelled) {
          loadCategories()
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
    setForm(initialForm)
    setEditingId(null)
    setError('')
    setMessage('')
  }

  function handleEdit(category) {
    setForm({
      name: category.name,
      icon_reference: category.icon_reference || '',
      sort_order: category.sort_order,
      is_active: category.is_active,
    })

    setEditingId(category.id)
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
      sort_order: Number(form.sort_order),
    }

    try {
      if (editingId) {
        await api.patch(
          `/workshop/service-categories/${editingId}/`,
          payload
        )
        setMessage('Service category updated successfully.')
      } else {
        await api.post('/workshop/service-categories/', payload)
        setMessage('Service category created successfully.')
      }

      resetForm()
      await loadCategories()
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
        : 'Unable to save service category.'

      setError(detail)
    } finally {
      setSaving(false)
    }
  }

  async function handleToggle(category) {
    setError('')
    setMessage('')

    try {
      await api.patch(
        `/workshop/service-categories/${category.id}/`,
        { is_active: !category.is_active }
      )

      setMessage('Category status updated successfully.')
      await loadCategories()
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Unable to update category status.'
      )
    }
  }

  async function handleDelete(category) {
    const confirmed = window.confirm(
      `Are you sure you want to delete "${category.name}"?`
    )

    if (!confirmed) return

    setError('')
    setMessage('')

    try {
      await api.delete(
        `/workshop/service-categories/${category.id}/delete/`
      )

      setMessage('Service category deleted successfully.')

      if (editingId === category.id) {
        resetForm()
      }

      await loadCategories()
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Unable to delete service category.'
      )
    }
  }

  return (
    <div className="space-y-6">

      {/* Page Header */}
      <div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-center">
        <div>
          <h1 className="text-2xl font-bold text-slate-800">
            Service Categories
          </h1>

          <p className="mt-1 text-sm text-slate-500">
            Manage the categories used to organize workshop services.
          </p>
        </div>

        <button
          type="button"
          onClick={loadCategories}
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
            {editingId ? 'Edit Service Category' : 'Add Service Category'}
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
          <FormField
            label="Category Name"
            name="name"
            value={form.name}
            onChange={handleChange}
            placeholder="Example: General Service"
            required
          />

          <FormField
            label="Icon Reference"
            name="icon_reference"
            value={form.icon_reference}
            onChange={handleChange}
            placeholder="Example: wrench"
          />

          <FormField
            label="Sort Order"
            name="sort_order"
            type="number"
            value={form.sort_order}
            onChange={handleChange}
            min="0"
          />

          <label className="flex items-center gap-3 pt-7 text-sm font-medium text-slate-700">
            <input
              type="checkbox"
              name="is_active"
              checked={form.is_active}
              onChange={handleChange}
              className="h-4 w-4 rounded border-slate-300 text-blue-600 focus:ring-blue-500"
            />
            Active Category
          </label>
        </div>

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
                ? 'Update Category'
                : 'Add Category'}
          </button>
        </div>
      </form>

      {/* Category List */}
      <div className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">
        <div className="border-b border-slate-100 px-6 py-4">
          <h2 className="font-semibold text-slate-800">
            All Service Categories
          </h2>

          <p className="mt-1 text-sm text-slate-500">
            {categories.length} categories found
          </p>
        </div>

        {loading ? (
          <div className="p-10 text-center text-sm text-slate-500">
            Loading service categories...
          </div>
        ) : categories.length === 0 ? (
          <div className="p-10 text-center">
            <Wrench className="mx-auto mb-3 text-slate-400" size={32} />
            <p className="text-sm text-slate-500">
              No service categories found. Add your first category above.
            </p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="bg-slate-50 text-xs uppercase text-slate-500">
                <tr>
                  <th className="px-6 py-3">Category</th>
                  <th className="px-6 py-3">Icon</th>
                  <th className="px-6 py-3">Sort Order</th>
                  <th className="px-6 py-3">Status</th>
                  <th className="px-6 py-3 text-right">Actions</th>
                </tr>
              </thead>

              <tbody className="divide-y divide-slate-100">
                {categories.map((category) => (
                  <tr key={category.id} className="hover:bg-slate-50">
                    <td className="px-6 py-4 font-medium text-slate-800">
                      {category.name}
                    </td>

                    <td className="px-6 py-4 text-slate-500">
                      {category.icon_reference || '-'}
                    </td>

                    <td className="px-6 py-4 text-slate-600">
                      {category.sort_order}
                    </td>

                    <td className="px-6 py-4">
                      <button
                        type="button"
                        onClick={() => handleToggle(category)}
                        className={`rounded-full px-3 py-1 text-xs font-semibold ${
                          category.is_active
                            ? 'bg-green-100 text-green-700'
                            : 'bg-slate-100 text-slate-600'
                        }`}
                      >
                        {category.is_active ? 'Active' : 'Inactive'}
                      </button>
                    </td>

                    <td className="px-6 py-4">
                      <div className="flex justify-end gap-2">
                        <button
                          type="button"
                          onClick={() => handleEdit(category)}
                          title="Edit category"
                          className="rounded-lg p-2 text-blue-600 hover:bg-blue-50"
                        >
                          <Pencil size={17} />
                        </button>

                        <button
                          type="button"
                          onClick={() => handleDelete(category)}
                          title="Delete category"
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
        className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
      />
    </label>
  )
}
