
import { useEffect, useState } from 'react'
import {
  Plus,
  RefreshCw,
  Search,
  Pencil,
  UserX,
  UserCheck,
  X,
} from 'lucide-react'
import api from '../../api/axios'

const emptyForm = {
  username: '',
  phone_number: '',

  first_name: '',
  last_name: '',
  email: '',
  role: 'ADVISOR',
  password: '',
}

export default function StaffManagement() {
  const [staff, setStaff] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')
  const [search, setSearch] = useState('')
  const [showForm, setShowForm] = useState(false)
  const [editingId, setEditingId] = useState(null)
  const [form, setForm] = useState(emptyForm)
  const [saving, setSaving] = useState(false)

  async function loadStaff() {
    setLoading(true)
    setError('')

    try {
      const response = await api.get('/auth/staff/')
      const data = Array.isArray(response.data)
        ? response.data
        : response.data.results || []

      setStaff(data)
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Unable to load staff. Please check your connection and permissions.'
      )
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    let ignore = false

    async function loadInitialStaff() {
      try {
        const response = await api.get('/auth/staff/')

        const data = Array.isArray(response.data)
          ? response.data
          : response.data.results || []

        if (!ignore) {
          setStaff(data)
        }
      } catch (err) {
        if (!ignore) {
          setError(
            err.response?.data?.detail ||
            'Unable to load staff. Please check your connection and permissions.'
          )
        }
      } finally {
        if (!ignore) {
          setLoading(false)
        }
      }
    }

    loadInitialStaff()

    return () => {
      ignore = true
    }
  }, [])

  function openAddForm() {
    setEditingId(null)
    setForm(emptyForm)
    setMessage('')
    setError('')
    setShowForm(true)
  }

  function openEditForm(person) {
    setEditingId(person.id)
    setForm({
      username: person.username || '',
      phone_number: person.phone_number || '',
      first_name: person.first_name || '',
      last_name: person.last_name || '',
      email: person.email || '',
      role: person.role || 'ADVISOR',
      password: '',
    })
    setMessage('')
    setError('')
    setShowForm(true)
  }
  function closeForm() {
    setShowForm(false)
    setEditingId(null)
    setForm(emptyForm)
  }

  function handleChange(event) {
    const { name, value } = event.target

    setForm((current) => ({
      ...current,
      [name]: value,
    }))
  }

  async function handleSubmit(event) {
    event.preventDefault()
    setSaving(true)
    setError('')
    setMessage('')

    const payload = { ...form }

    if (editingId && !payload.password) {
      delete payload.password
    }

    try {
      if (editingId) {
        await api.patch(`/auth/staff/${editingId}/`, payload)
        setMessage('Staff details updated successfully.')
      } else {
        await api.post('/auth/staff/', payload)
        setMessage('Staff account created successfully.')
      }

      closeForm()
      await loadStaff()
    } catch (err) {
      const data = err.response?.data
      const detail = data
        ? Object.entries(data)
            .map(([field, messages]) =>
              `${field}: ${Array.isArray(messages) ? messages.join(', ') : messages}`
            )
            .join(' | ')
        : 'Unable to save staff details.'

      setError(detail)
    } finally {
      setSaving(false)
    }
  }

  async function deactivateStaff(person) {
    const confirmed = window.confirm(
      `Are you sure you want to deactivate ${person.username}?`
    )

    if (!confirmed) return

    setError('')
    setMessage('')

    try {
      await api.patch(`/auth/staff/${person.id}/`, {
        is_active: false,
      })

      setMessage(`${person.username} has been deactivated.`)
      await loadStaff()
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Unable to deactivate this staff account.'
      )
    }
  }
  
  async function reactivateStaff(person) {
  const confirmed = window.confirm(
    `Are you sure you want to reactivate ${person.username}?`
  )

  if (!confirmed) return

  setError('')
  setMessage('')

  try {
    await api.patch(`/auth/staff/${person.id}/`, {
      is_active: true,
    })

    setMessage(`${person.username} has been reactivated.`)
    await loadStaff()
  } catch (err) {
    setError(
      err.response?.data?.detail ||
      'Unable to reactivate this staff account.'
    )
  }
}
  const filteredStaff = staff.filter((person) => {
    const text = `${person.username} ${person.phone_number || ''} ${person.first_name} ${person.last_name} ${person.email} ${person.role}`
      .toLowerCase()

    return text.includes(search.toLowerCase())
  })

  return (
    <div className="space-y-6">
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <h1 className="text-2xl font-bold text-slate-800">
            Staff Management
          </h1>
          <p className="mt-1 text-sm text-slate-500">
            Add, update and manage ServiceBay staff accounts.
          </p>
        </div>

        <div className="flex gap-2">
          <button
            onClick={loadStaff}
            disabled={loading}
            className="flex items-center gap-2 rounded-lg border border-slate-300 bg-white px-4 py-2.5 text-sm font-medium text-slate-700 hover:bg-slate-50"
          >
            <RefreshCw size={16} />
            Refresh
          </button>

          <button
            onClick={openAddForm}
            className="flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-blue-700"
          >
            <Plus size={17} />
            Add Staff
          </button>
        </div>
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

      <div className="rounded-xl border border-slate-200 bg-white shadow-sm">
        <div className="border-b border-slate-100 p-4">
          <div className="relative max-w-sm">
            <Search
              size={18}
              className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400"
            />
            <input
              value={search}
              onChange={(event) => setSearch(event.target.value)}
              placeholder="Search staff..."
              className="w-full rounded-lg border border-slate-300 py-2.5 pl-10 pr-3 text-sm outline-none focus:border-blue-500"
            />
          </div>
        </div>

        {loading ? (
          <p className="p-8 text-center text-sm text-slate-500">
            Loading staff...
          </p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full min-w-[750px] text-left text-sm">
              <thead className="bg-slate-50 text-slate-600">
                <tr>
                  <th className="p-4 font-semibold">Username</th>
                  <th className="p-4 font-semibold">Phone Number</th>
                  <th className="p-4 font-semibold">Full Name</th>
                  <th className="p-4 font-semibold">Email</th>
                  <th className="p-4 font-semibold">Role</th>
                  <th className="p-4 font-semibold">Status</th>
                  <th className="p-4 font-semibold">Actions</th>
                </tr>
              </thead>

              <tbody>
                {filteredStaff.map((person) => (
                  <tr key={person.id} className="border-t border-slate-100">
                    <td className="p-4 font-medium text-slate-800">
                      {person.username}
                    </td>

                    <td className="p-4 text-slate-600">
                      {person.phone_number || '—'}
                    </td>

                    <td className="p-4 text-slate-600">
                      {[person.first_name, person.last_name]
                        .filter(Boolean)
                        .join(' ') || '—'}
                    </td>

                    <td className="p-4 text-slate-600">
                      {person.email || '—'}
                    </td>

                    <td className="p-4 text-slate-600">
                      {person.role}
                    </td>

                    <td className="p-4">
                      <span
                        className={`rounded-full px-3 py-1 text-xs font-semibold ${
                          person.is_active
                            ? 'bg-green-100 text-green-700'
                            : 'bg-red-100 text-red-700'
                        }`}
                      >
                        {person.is_active ? 'Active' : 'Inactive'}
                      </span>
                    </td>

                    <td className="p-4">
                      <div className="flex gap-2">
                        <button
                          onClick={() => openEditForm(person)}
                          title="Edit staff"
                          className="rounded-lg border border-slate-200 p-2 text-slate-600 hover:bg-slate-50"
                        >
                          <Pencil size={16} />
                        </button>

                        {person.is_active ? (
                          <button
                            onClick={() => deactivateStaff(person)}
                            title="Deactivate staff"
                            className="rounded-lg border border-red-200 p-2 text-red-600 hover:bg-red-50"
                          >
                            <UserX size={16} />
                          </button>
                        ) : (
                          <button
                            onClick={() => reactivateStaff(person)}
                            title="Reactivate staff"
                            className="rounded-lg border border-green-200 p-2 text-green-600 hover:bg-green-50"
                          >
                            <UserCheck size={16} />
                          </button>
                        )}


                      </div>
                    </td>
                  </tr>
                ))}

                {filteredStaff.length === 0 && (
                  <tr>
                    <td
                      colSpan="6"
                      className="p-8 text-center text-slate-500"
                    >
                      No staff members found.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {showForm && (
        <div className="fixed inset-0 z-50 flex items-center justify-center overflow-y-auto bg-black/40 p-4">
          <div className="my-8 w-full max-w-xl rounded-xl bg-white shadow-xl">
            <div className="flex items-center justify-between border-b border-slate-100 p-5">
              <h2 className="text-lg font-semibold text-slate-800">
                {editingId ? 'Edit Staff' : 'Add New Staff'}
              </h2>

              <button
                onClick={closeForm}
                className="rounded-lg p-2 text-slate-500 hover:bg-slate-100"
              >
                <X size={20} />
              </button>
            </div>

            <form onSubmit={handleSubmit} className="space-y-4 p-5">
              <div className="grid gap-4 sm:grid-cols-2">
                <FormField
                  label="Username"
                  name="username"
                  value={form.username}
                  onChange={handleChange}
                  required
                />
                <FormField
                  label="Phone Number"
                  name="phone_number"
                  value={form.phone_number}
                  onChange={handleChange}
                  placeholder="Enter phone number (10–15 digits)"
                />

                <FormField
                  label="Email"
                  name="email"
                  type="email"
                  value={form.email}
                  onChange={handleChange}
                />

                <FormField
                  label="First Name"
                  name="first_name"
                  value={form.first_name}
                  onChange={handleChange}
                />

                <FormField
                  label="Last Name"
                  name="last_name"
                  value={form.last_name}
                  onChange={handleChange}
                />
              </div>

              <label className="block">
                <span className="mb-1.5 block text-sm font-medium text-slate-700">
                  Role
                </span>

                <select
                  name="role"
                  value={form.role}
                  onChange={handleChange}
                  className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm"
                >
                  <option value="ADVISOR">Advisor</option>
                  <option value="TECHNICIAN">Technician</option>
                </select>
              </label>

              <FormField
                label={editingId ? 'New Password (optional)' : 'Password'}
                name="password"
                type="password"
                value={form.password}
                onChange={handleChange}
                required={!editingId}
                placeholder={editingId ? 'Leave blank to keep current password' : 'Minimum 8 characters'}
              />

              <div className="flex justify-end gap-3 border-t border-slate-100 pt-4">
                <button
                  type="button"
                  onClick={closeForm}
                  className="rounded-lg border border-slate-300 px-4 py-2.5 text-sm font-medium text-slate-700"
                >
                  Cancel
                </button>

                <button
                  type="submit"
                  disabled={saving}
                  className="rounded-lg bg-blue-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-blue-700 disabled:opacity-60"
                >
                  {saving ? 'Saving...' : editingId ? 'Update Staff' : 'Create Staff'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  )
}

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
        minLength={type === 'password' && required ? 8 : undefined}
        className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
      />
    </label>
  )
}
