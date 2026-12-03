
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
  name: '',
  description: '',
  is_active: true,
}

const initialItemForm = {
  service_package: '',
  service_item: '',
  quantity: '1.00',
  is_active: true,
}

export default function ServicePackages() {
  const [packages, setPackages] = useState([])
  const [packageItems, setPackageItems] = useState([])
  const [serviceItems, setServiceItems] = useState([])

  const [activeTab, setActiveTab] = useState('packages')

  const [form, setForm] = useState(initialForm)
  const [itemForm, setItemForm] = useState(initialItemForm)

  const [editingId, setEditingId] = useState(null)
  const [editingItemId, setEditingItemId] = useState(null)

  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)

  const [error, setError] = useState('')
  const [message, setMessage] = useState('')

  useEffect(() => {
    loadPackages()
    loadPackageItems()
    loadServiceItems()
  }, [])

  async function loadPackages() {
    setLoading(true)
    setError('')

    try {
      const response = await api.get('/workshop/service-packages/')
      setPackages(response.data)
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Unable to load service packages.'
      )
    } finally {
      setLoading(false)
    }
  }

  async function loadPackageItems() {
    try {
      const response = await api.get('/workshop/service-package-items/')
      setPackageItems(response.data)
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Unable to load package items.'
      )
    }
  }

  async function loadServiceItems() {
    try {
      const response = await api.get('/workshop/service-items/')
      setServiceItems(response.data)
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Unable to load service items.'
      )
    }
  }

  function handleChange(event) {
    const { name, value, type, checked } = event.target

    setForm((current) => ({
      ...current,
      [name]: type === 'checkbox' ? checked : value,
    }))

    setError('')
    setMessage('')
  }

  function handleItemChange(event) {
    const { name, value, type, checked } = event.target

    setItemForm((current) => ({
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

  function resetItemForm() {
    setItemForm({ ...initialItemForm })
    setEditingItemId(null)
    setError('')
    setMessage('')
  }

  function handleEdit(servicePackage) {
    setForm({
      name: servicePackage.name,
      description: servicePackage.description || '',
      is_active: servicePackage.is_active,
    })

    setEditingId(servicePackage.id)
    setActiveTab('packages')
    setError('')
    setMessage('')
  }

  function handleEditItem(item) {
    setItemForm({
      service_package: String(item.service_package),
      service_item: String(item.service_item),
      quantity: String(item.quantity),
      is_active: item.is_active,
    })

    setEditingItemId(item.id)
    setActiveTab('items')
    setError('')
    setMessage('')
  }

  async function handleSubmit(event) {
    event.preventDefault()

    setSaving(true)
    setError('')
    setMessage('')

    try {
      if (editingId) {
        await api.patch(
          `/workshop/service-packages/${editingId}/`,
          form
        )
        setMessage('Service package updated successfully.')
      } else {
        await api.post('/workshop/service-packages/', form)
        setMessage('Service package created successfully.')
      }

      resetForm()
      await loadPackages()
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
        : 'Unable to save service package.'

      setError(detail)
    } finally {
      setSaving(false)
    }
  }

  async function handleItemSubmit(event) {
    event.preventDefault()

    setSaving(true)
    setError('')
    setMessage('')

    const payload = {
      ...itemForm,
      service_package: Number(itemForm.service_package),
      service_item: Number(itemForm.service_item),
      quantity: Number(itemForm.quantity),
    }

    try {
      if (editingItemId) {
        await api.patch(
          `/workshop/service-package-items/${editingItemId}/`,
          payload
        )
        setMessage('Package item updated successfully.')
      } else {
        await api.post('/workshop/service-package-items/', payload)
        setMessage('Package item added successfully.')
      }

      resetItemForm()
      await loadPackageItems()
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
        : 'Unable to save package item.'

      setError(detail)
    } finally {
      setSaving(false)
    }
  }

  async function handleToggle(servicePackage) {
    setError('')
    setMessage('')

    try {
      await api.patch(
        `/workshop/service-packages/${servicePackage.id}/`,
        { is_active: !servicePackage.is_active }
      )

      setMessage('Service package status updated successfully.')
      await loadPackages()
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Unable to update package status.'
      )
    }
  }

  async function handleToggleItem(item) {
    setError('')
    setMessage('')

    try {
      await api.patch(
        `/workshop/service-package-items/${item.id}/`,
        { is_active: !item.is_active }
      )

      setMessage('Package item status updated successfully.')
      await loadPackageItems()
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Unable to update package item status.'
      )
    }
  }

  async function handleDelete(servicePackage) {
    const confirmed = window.confirm(
      `Are you sure you want to delete "${servicePackage.name}"?`
    )

    if (!confirmed) return

    setError('')
    setMessage('')

    try {
      await api.delete(
        `/workshop/service-packages/${servicePackage.id}/delete/`
      )

      setMessage('Service package deleted successfully.')

      if (editingId === servicePackage.id) {
        resetForm()
      }

      await loadPackages()
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Unable to delete service package.'
      )
    }
  }

  async function handleDeleteItem(item) {
    const confirmed = window.confirm(
      'Are you sure you want to remove this service from the package?'
    )

    if (!confirmed) return

    setError('')
    setMessage('')

    try {
      await api.delete(
        `/workshop/service-package-items/${item.id}/delete/`
      )

      setMessage('Package item removed successfully.')

      if (editingItemId === item.id) {
        resetItemForm()
      }

      await loadPackageItems()
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Unable to remove package item.'
      )
    }
  }

  return (
    <div className="space-y-6">

      {/* Page Header */}
      <div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-center">
        <div>
          <h1 className="text-2xl font-bold text-slate-800">
            Service Packages
          </h1>

          <p className="mt-1 text-sm text-slate-500">
            Create and manage groups of workshop services.
          </p>
        </div>

        <button
          type="button"
          onClick={() => {
            loadPackages()
            loadPackageItems()
            loadServiceItems()
          }}
          disabled={loading}
          className="flex items-center gap-2 rounded-lg border border-slate-300 bg-white px-4 py-2.5 text-sm font-medium text-slate-700 hover:bg-slate-50 disabled:opacity-60"
        >
          <RefreshCw size={16} />
          Refresh
        </button>
      </div>

      {/* Tabs */}
      <div className="flex gap-2 border-b border-slate-200">
        <button
          type="button"
          onClick={() => setActiveTab('packages')}
          className={`px-5 py-3 text-sm font-semibold ${
            activeTab === 'packages'
              ? 'border-b-2 border-blue-600 text-blue-600'
              : 'text-slate-500 hover:text-slate-800'
          }`}
        >
          Service Packages
        </button>

        <button
          type="button"
          onClick={() => setActiveTab('items')}
          className={`px-5 py-3 text-sm font-semibold ${
            activeTab === 'items'
              ? 'border-b-2 border-blue-600 text-blue-600'
              : 'text-slate-500 hover:text-slate-800'
          }`}
        >
          Package Items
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

      {/* Service Packages Tab */}
      {activeTab === 'packages' && (
        <>
          {/* Add / Edit Package Form */}
          <form
            onSubmit={handleSubmit}
            className="space-y-5 rounded-xl border border-slate-200 bg-white p-6 shadow-sm"
          >
            <div className="flex items-center justify-between border-b border-slate-100 pb-3">
              <h2 className="font-semibold text-slate-800">
                {editingId ? 'Edit Service Package' : 'Add Service Package'}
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

            <div className="grid gap-4">
              <FormField
                label="Package Name"
                name="name"
                value={form.name}
                onChange={handleChange}
                placeholder="Example: Basic Service Package"
                required
              />

              <label className="block">
                <span className="mb-1.5 block text-sm font-medium text-slate-700">
                  Description
                </span>

                <textarea
                  name="description"
                  value={form.description}
                  onChange={handleChange}
                  rows={3}
                  placeholder="Describe the services included in this package"
                  className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
                />
              </label>
            </div>

            <div className="border-t border-slate-100 pt-4">
              <CheckboxField
                name="is_active"
                checked={form.is_active}
                onChange={handleChange}
                label="Active Package"
              />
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
                    ? 'Update Package'
                    : 'Add Package'}
              </button>
            </div>
          </form>

          {/* Packages List */}
          <div className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">
            <div className="border-b border-slate-100 px-6 py-4">
              <h2 className="font-semibold text-slate-800">
                All Service Packages
              </h2>

              <p className="mt-1 text-sm text-slate-500">
                {packages.length} packages found
              </p>
            </div>

            {loading ? (
              <div className="p-10 text-center text-sm text-slate-500">
                Loading service packages...
              </div>
            ) : packages.length === 0 ? (
              <div className="p-10 text-center">
                <Package
                  className="mx-auto mb-3 text-slate-400"
                  size={32}
                />

                <p className="text-sm text-slate-500">
                  No service packages found. Add your first package above.
                </p>
              </div>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-left text-sm">
                  <thead className="bg-slate-50 text-xs uppercase text-slate-500">
                    <tr>
                      <th className="px-6 py-3">Package</th>
                      <th className="px-6 py-3">Description</th>
                      <th className="px-6 py-3">Status</th>
                      <th className="px-6 py-3 text-right">Actions</th>
                    </tr>
                  </thead>

                  <tbody className="divide-y divide-slate-100">
                    {packages.map((servicePackage) => (
                      <tr
                        key={servicePackage.id}
                        className="hover:bg-slate-50"
                      >
                        <td className="px-6 py-4 font-medium text-slate-800">
                          {servicePackage.name}
                        </td>

                        <td className="px-6 py-4 text-slate-600">
                          {servicePackage.description || '-'}
                        </td>

                        <td className="px-6 py-4">
                          <button
                            type="button"
                            onClick={() => handleToggle(servicePackage)}
                            className={`rounded-full px-3 py-1 text-xs font-semibold ${
                              servicePackage.is_active
                                ? 'bg-green-100 text-green-700'
                                : 'bg-slate-100 text-slate-600'
                            }`}
                          >
                            {servicePackage.is_active ? 'Active' : 'Inactive'}
                          </button>
                        </td>

                        <td className="px-6 py-4">
                          <div className="flex justify-end gap-2">
                            <button
                              type="button"
                              onClick={() => handleEdit(servicePackage)}
                              title="Edit package"
                              className="rounded-lg p-2 text-blue-600 hover:bg-blue-50"
                            >
                              <Pencil size={17} />
                            </button>

                            <button
                              type="button"
                              onClick={() => handleDelete(servicePackage)}
                              title="Delete package"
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
        </>
      )}

      {/* Package Items Tab */}
      {activeTab === 'items' && (
        <>
          {/* Add / Edit Package Item Form */}
          <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
            <div className="mb-5">
              <h2 className="text-lg font-semibold text-slate-800">
                {editingItemId ? 'Edit Package Item' : 'Add Service to Package'}
              </h2>

              <p className="mt-1 text-sm text-slate-500">
                Select a package and the service it should include.
              </p>
            </div>

            <form onSubmit={handleItemSubmit} className="space-y-5">
              <div className="grid grid-cols-1 gap-5 md:grid-cols-2">
                <FormFieldSelect
                  label="Service Package"
                  name="service_package"
                  value={itemForm.service_package}
                  onChange={handleItemChange}
                  options={packages
                    .filter((item) => item.is_active)
                    .map((item) => ({
                      value: item.id,
                      label: item.name,
                    }))}
                  placeholder="Select package"
                />

                <FormFieldSelect
                  label="Service Item"
                  name="service_item"
                  value={itemForm.service_item}
                  onChange={handleItemChange}
                  options={serviceItems
                    .filter((item) => item.is_active)
                    .map((item) => ({
                      value: item.id,
                      label: item.name,
                    }))}
                  placeholder="Select service"
                />

                <FormField
                  label="Quantity"
                  name="quantity"
                  value={itemForm.quantity}
                  onChange={handleItemChange}
                  required
                  type="number"
                  min="0.01"
                  step="0.01"
                />
              </div>

              <CheckboxField
                name="is_active"
                checked={itemForm.is_active}
                onChange={handleItemChange}
                label="Active"
              />

              <div className="flex gap-3">
                <button
                  type="submit"
                  disabled={saving}
                  className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-white hover:bg-blue-700 disabled:opacity-50"
                >
                  <Save size={16} />
                  {saving
                    ? 'Saving...'
                    : editingItemId
                      ? 'Update Item'
                      : 'Add Item'}
                </button>

                <button
                  type="button"
                  onClick={resetItemForm}
                  className="inline-flex items-center gap-2 rounded-lg border border-slate-300 px-4 py-2 text-slate-700 hover:bg-slate-50"
                >
                  <X size={16} />
                  Clear
                </button>
              </div>
            </form>
          </div>

          {/* Package Items List */}
          <div className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">
            <div className="border-b border-slate-100 px-6 py-4">
              <h2 className="font-semibold text-slate-800">
                All Package Items
              </h2>

              <p className="mt-1 text-sm text-slate-500">
                {packageItems.length} package items found
              </p>
            </div>

            {packageItems.length === 0 ? (
              <div className="p-10 text-center">
                <Package
                  className="mx-auto mb-3 text-slate-400"
                  size={32}
                />

                <p className="text-sm text-slate-500">
                  No package items found. Add a service to a package above.
                </p>
              </div>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-left text-sm">
                  <thead className="bg-slate-50 text-xs uppercase text-slate-500">
                    <tr>
                      <th className="px-6 py-3">Package</th>
                      <th className="px-6 py-3">Service</th>
                      <th className="px-6 py-3">Quantity</th>
                      <th className="px-6 py-3">Status</th>
                      <th className="px-6 py-3 text-right">Actions</th>
                    </tr>
                  </thead>

                  <tbody className="divide-y divide-slate-100">
                    {packageItems.map((item) => (
                      <tr key={item.id} className="hover:bg-slate-50">
                        <td className="px-6 py-4 font-medium text-slate-800">
                          {item.service_package_name}
                        </td>

                        <td className="px-6 py-4 text-slate-600">
                          {item.service_item_name}
                        </td>

                        <td className="px-6 py-4 text-slate-600">
                          {item.quantity}
                        </td>

                        <td className="px-6 py-4">
                          <button
                            type="button"
                            onClick={() => handleToggleItem(item)}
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
                              onClick={() => handleEditItem(item)}
                              title="Edit package item"
                              className="rounded-lg p-2 text-blue-600 hover:bg-blue-50"
                            >
                              <Pencil size={17} />
                            </button>

                            <button
                              type="button"
                              onClick={() => handleDeleteItem(item)}
                              title="Remove package item"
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
        </>
      )}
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
  type = 'text',
  min,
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
        step={step}
        className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
      />
    </label>
  )
}

function FormFieldSelect({
  label,
  name,
  value,
  onChange,
  options,
  placeholder,
}) {
  return (
    <label className="block">
      <span className="mb-1.5 block text-sm font-medium text-slate-700">
        {label}
      </span>

      <select
        name={name}
        value={value}
        onChange={onChange}
        required
        className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
      >
        <option value="">{placeholder}</option>

        {options.map((option) => (
          <option key={option.value} value={option.value}>
            {option.label}
          </option>
        ))}
      </select>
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
