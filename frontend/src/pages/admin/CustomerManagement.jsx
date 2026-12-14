
import { useEffect, useState } from 'react'
import {
  Plus,
  RefreshCw,
  Search,
  Pencil,
  Trash2,
  X,
} from 'lucide-react'
import api from '../../api/axios'

const emptyForm = {
  name: '',
  phone: '',
  alternate_phone: '',
  email: '',
  address: '',
  is_active: true,
}

export default function CustomerManagement() {
  const [customers, setCustomers] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')
  const [search, setSearch] = useState('')
  const [showForm, setShowForm] = useState(false)
  const [editingId, setEditingId] = useState(null)
  const [form, setForm] = useState(emptyForm)
  const [saving, setSaving] = useState(false)

  // Load customers
  async function loadCustomers() {
    setLoading(true)
    setError('')

    try {
      const response = await api.get('/workshop/customers/')

      const data = Array.isArray(response.data)
        ? response.data
        : response.data.results || []

      setCustomers(data)
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Unable to load customers. Please check your connection and permissions.'
      )
    } finally {
      setLoading(false)
    }
  }

  // Load customers when page opens
    useEffect(() => {
      let cancelled = false

      Promise.resolve().then(() => {
        if (!cancelled) {
          loadCustomers()
        }
      })

      return () => {
        cancelled = true
      }
    }, [])

  // Open add form
  function openAddForm() {
    setEditingId(null)
    setForm(emptyForm)
    setError('')
    setMessage('')
    setShowForm(true)
  }

  // Open edit form
  function openEditForm(customer) {
    setEditingId(customer.id)

    setForm({
      name: customer.name || '',
      phone: customer.phone || '',
      alternate_phone: customer.alternate_phone || '',
      email: customer.email || '',
      address: customer.address || '',
      is_active: customer.is_active,
    })

    setError('')
    setMessage('')
    setShowForm(true)
  }

  // Close form
  function closeForm() {
    setShowForm(false)
    setEditingId(null)
    setForm(emptyForm)
  }

  // Handle form changes
  function handleChange(event) {
    const { name, value } = event.target

    setForm((current) => ({
      ...current,
      [name]: value,
    }))
  }

  // Handle form submission
  async function handleSubmit(event) {
    event.preventDefault()

    setSaving(true)
    setError('')
    setMessage('')

    try {
      const payload = {
        ...form,
        name: form.name.trim(),
        phone: form.phone.trim(),
        alternate_phone: form.alternate_phone.trim(),
        email: form.email.trim(),
        address: form.address.trim(),
      }

      if (editingId) {
        await api.patch(
          `/workshop/customers/${editingId}/`,
          payload
        )

        setMessage('Customer details updated successfully.')
      } else {
        await api.post('/workshop/customers/', payload)

        setMessage('Customer created successfully.')
      }

      closeForm()
      await loadCustomers()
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
        : 'Unable to save customer details.'

      setError(detail)
    } finally {
      setSaving(false)
    }
  }

  // Soft-delete customer
  async function deleteCustomer(customer) {
    const confirmed = window.confirm(
      `Are you sure you want to delete ${customer.name}?`
    )

    if (!confirmed) return

    setError('')
    setMessage('')

    try {
      await api.delete(
        `/workshop/customers/${customer.id}/delete/`
      )

      setMessage(`${customer.name} was deleted successfully.`)

      await loadCustomers()
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Unable to delete this customer.'
      )
    }
  }

  // Search customers
  const filteredCustomers = customers.filter((customer) => {
    const text = [
      customer.name,
      customer.phone,
      customer.alternate_phone,
      customer.email,
      customer.address,
    ]
      .filter(Boolean)
      .join(' ')
      .toLowerCase()

    return text.includes(search.toLowerCase())
  })

  return (
    <div className="space-y-6">

      {/* Page Header */}
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <h1 className="text-2xl font-bold text-slate-800">
            Customer Management
          </h1>

          <p className="mt-1 text-sm text-slate-500">
            Add, update, search and manage workshop customers.
          </p>
        </div>

        <div className="flex gap-2">
          <button
            onClick={loadCustomers}
            disabled={loading}
            className="flex items-center gap-2 rounded-lg border border-slate-300 bg-white px-4 py-2.5 text-sm font-medium text-slate-700 hover:bg-slate-50 disabled:opacity-60"
          >
            <RefreshCw size={16} />
            Refresh
          </button>

          <button
            onClick={openAddForm}
            className="flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-blue-700"
          >
            <Plus size={17} />
            Add Customer
          </button>
        </div>
      </div>

      {/* Error Message */}
      {error && (
        <div className="rounded-lg bg-red-50 p-3 text-sm text-red-700">
          {error}
        </div>
      )}

      {/* Success Message */}
      {message && (
        <div className="rounded-lg bg-green-50 p-3 text-sm text-green-700">
          {message}
        </div>
      )}

      {/* Customer Table */}
      <div className="rounded-xl border border-slate-200 bg-white shadow-sm">

        {/* Search */}
        <div className="border-b border-slate-100 p-4">
          <div className="relative max-w-sm">
            <Search
              size={18}
              className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400"
            />

            <input
              value={search}
              onChange={(event) => setSearch(event.target.value)}
              placeholder="Search by name, phone or email..."
              className="w-full rounded-lg border border-slate-300 py-2.5 pl-10 pr-3 text-sm outline-none focus:border-blue-500"
            />
          </div>
        </div>

        {/* Loading */}
        {loading ? (
          <p className="p-8 text-center text-sm text-slate-500">
            Loading customers...
          </p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full min-w-[850px] text-left text-sm">

              <thead className="bg-slate-50 text-slate-600">
                <tr>
                  <th className="p-4 font-semibold">Customer Name</th>
                  <th className="p-4 font-semibold">Phone</th>
                  <th className="p-4 font-semibold">Alternate Phone</th>
                  <th className="p-4 font-semibold">Email</th>
                  <th className="p-4 font-semibold">Status</th>
                  <th className="p-4 font-semibold">Actions</th>
                </tr>
              </thead>

              <tbody>
                {filteredCustomers.map((customer) => (
                  <tr
                    key={customer.id}
                    className="border-t border-slate-100"
                  >
                    <td className="p-4 font-medium text-slate-800">
                      {customer.name}
                    </td>

                    <td className="p-4 text-slate-600">
                      {customer.phone}
                    </td>

                    <td className="p-4 text-slate-600">
                      {customer.alternate_phone || '—'}
                    </td>

                    <td className="p-4 text-slate-600">
                      {customer.email || '—'}
                    </td>

                    <td className="p-4">
                      <span
                        className={`rounded-full px-3 py-1 text-xs font-semibold ${
                          customer.is_active
                            ? 'bg-green-100 text-green-700'
                            : 'bg-red-100 text-red-700'
                        }`}
                      >
                        {customer.is_active ? 'Active' : 'Inactive'}
                      </span>
                    </td>

                    <td className="p-4">
                      <div className="flex gap-2">

                        <button
                          onClick={() => openEditForm(customer)}
                          title="Edit customer"
                          className="rounded-lg border border-slate-200 p-2 text-slate-600 hover:bg-slate-50"
                        >
                          <Pencil size={16} />
                        </button>

                        <button
                          onClick={() => deleteCustomer(customer)}
                          title="Delete customer"
                          className="rounded-lg border border-red-200 p-2 text-red-600 hover:bg-red-50"
                        >
                          <Trash2 size={16} />
                        </button>

                      </div>
                    </td>
                  </tr>
                ))}

                {filteredCustomers.length === 0 && (
                  <tr>
                    <td
                      colSpan="6"
                      className="p-8 text-center text-slate-500"
                    >
                      No customers found.
                    </td>
                  </tr>
                )}
              </tbody>

            </table>
          </div>
        )}
      </div>

      {/* Add / Edit Customer Modal */}
      {showForm && (
        <div className="fixed inset-0 z-50 flex items-center justify-center overflow-y-auto bg-black/40 p-4">

          <div className="my-8 w-full max-w-xl rounded-xl bg-white shadow-xl">

            {/* Modal Header */}
            <div className="flex items-center justify-between border-b border-slate-100 p-5">
              <h2 className="text-lg font-semibold text-slate-800">
                {editingId ? 'Edit Customer' : 'Add New Customer'}
              </h2>

              <button
                onClick={closeForm}
                className="rounded-lg p-2 text-slate-500 hover:bg-slate-100"
              >
                <X size={20} />
              </button>
            </div>

            {/* Customer Form */}
            <form
              onSubmit={handleSubmit}
              className="space-y-4 p-5"
            >

              <div className="grid gap-4 sm:grid-cols-2">

                <FormField
                  label="Customer Name"
                  name="name"
                  value={form.name}
                  onChange={handleChange}
                  required
                  placeholder="Enter customer name"
                />

                <FormField
                  label="Phone Number"
                  name="phone"
                  value={form.phone}
                  onChange={handleChange}
                  required
                  placeholder="Enter phone number"
                />

                <FormField
                  label="Alternate Phone"
                  name="alternate_phone"
                  value={form.alternate_phone}
                  onChange={handleChange}
                  placeholder="Optional"
                />

                <FormField
                  label="Email"
                  name="email"
                  type="email"
                  value={form.email}
                  onChange={handleChange}
                  placeholder="Enter email address"
                />

              </div>

              {/* Address */}
              <label className="block">
                <span className="mb-1.5 block text-sm font-medium text-slate-700">
                  Address
                </span>

                <textarea
                  name="address"
                  value={form.address}
                  onChange={handleChange}
                  rows={3}
                  placeholder="Enter customer address"
                  className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
                />
              </label>

              {/* Customer Status */}
              {editingId && (
                <label className="flex items-center gap-2 text-sm text-slate-700">
                  <input
                    type="checkbox"
                    name="is_active"
                    checked={form.is_active}
                    onChange={(event) =>
                      setForm((current) => ({
                        ...current,
                        is_active: event.target.checked,
                      }))
                    }
                    className="h-4 w-4 rounded border-slate-300"
                  />
                  Active Customer
                </label>
              )}

              {/* Form Actions */}
              <div className="flex justify-end gap-3 border-t border-slate-100 pt-4">

                <button
                  type="button"
                  onClick={closeForm}
                  className="rounded-lg border border-slate-300 px-4 py-2.5 text-sm font-medium text-slate-700 hover:bg-slate-50"
                >
                  Cancel
                </button>

                <button
                  type="submit"
                  disabled={saving}
                  className="rounded-lg bg-blue-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-blue-700 disabled:opacity-60"
                >
                  {saving
                    ? 'Saving...'
                    : editingId
                      ? 'Update Customer'
                      : 'Create Customer'}
                </button>

              </div>

            </form>
          </div>
        </div>
      )}

    </div>
  )
}

// Reusable Form Field
function FormField({
  label,
  name,
  value,
  onChange,
  type = 'text',
  required = false,
  placeholder = '',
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
        required={required}
        placeholder={placeholder}
        className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
      />
    </label>
  )
}
