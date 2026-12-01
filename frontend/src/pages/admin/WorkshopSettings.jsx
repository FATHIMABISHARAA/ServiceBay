
import { useEffect, useState } from 'react'
import { Save, RefreshCw } from 'lucide-react'
import api from '../../api/axios'

const initialSettings = {
  workshop_name: '',
  phone: '',
  email: '',
  address: '',
  opening_time: '',
  closing_time: '',
  financial_year: '2026-2027',
  tax_percentage: '0.00',
}

export default function WorkshopSettings() {
  const [settings, setSettings] = useState(initialSettings)
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')

  async function loadSettings() {
    setLoading(true)
    setError('')

    try {
      const response = await api.get('/workshop/settings/')

      setSettings({
        workshop_name: response.data.workshop_name || '',
        phone: response.data.phone || '',
        email: response.data.email || '',
        address: response.data.address || '',
        opening_time: response.data.opening_time || '',
        closing_time: response.data.closing_time || '',
        financial_year: response.data.financial_year || '',
        tax_percentage: response.data.tax_percentage ?? '0.00',
      })
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Unable to load workshop settings.'
      )
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    let ignore = false

    async function loadInitialSettings() {
      try {
        const response = await api.get('/workshop/settings/')

        if (!ignore) {
          setSettings({
            workshop_name: response.data.workshop_name || '',
            phone: response.data.phone || '',
            email: response.data.email || '',
            address: response.data.address || '',
            opening_time: response.data.opening_time || '',
            closing_time: response.data.closing_time || '',
            financial_year: response.data.financial_year || '',
            tax_percentage: response.data.tax_percentage ?? '0.00',
          })
        }
      } catch (err) {
        if (!ignore) {
          setError(
            err.response?.data?.detail ||
            'Unable to load workshop settings.'
          )
        }
      } finally {
        if (!ignore) {
          setLoading(false)
        }
      }
    }

    loadInitialSettings()

    return () => {
      ignore = true
    }
  }, [])

  function handleChange(event) {
    const { name, value } = event.target

    setSettings((current) => ({
      ...current,
      [name]: value,
    }))

    setError('')
    setMessage('')
  }

  async function handleSubmit(event) {
    event.preventDefault()

    setSaving(true)
    setError('')
    setMessage('')

    if (
      settings.opening_time &&
      settings.closing_time &&
      settings.closing_time <= settings.opening_time
    ) {
      setError('Closing time must be later than opening time.')
      setSaving(false)
      return
    }

    try {
      await api.patch('/workshop/settings/', {
        ...settings,
        opening_time: settings.opening_time || null,
        closing_time: settings.closing_time || null,
      })

      setMessage('Workshop settings saved successfully.')
      await loadSettings()
    } catch (err) {
      const data = err.response?.data

      const detail = data
        ? Object.entries(data)
            .map(([field, messages]) =>
              `${field}: ${Array.isArray(messages) ? messages.join(', ') : messages}`
            )
            .join(' | ')
        : 'Unable to save workshop settings.'

      setError(detail)
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-center">
        <div>
          <h1 className="text-2xl font-bold text-slate-800">
            Workshop Settings
          </h1>

          <p className="mt-1 text-sm text-slate-500">
            Configure basic workshop information and business preferences.
          </p>
        </div>

        <button
          type="button"
          onClick={loadSettings}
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

      {loading ? (
        <div className="rounded-xl border border-slate-200 bg-white p-10 text-center text-sm text-slate-500">
          Loading workshop settings...
        </div>
      ) : (
        <form
          onSubmit={handleSubmit}
          className="space-y-6 rounded-xl border border-slate-200 bg-white p-6 shadow-sm"
        >
          <section className="space-y-4">
            <h2 className="border-b border-slate-100 pb-3 font-semibold text-slate-800">
              Workshop Information
            </h2>

            <div className="grid gap-4 md:grid-cols-2">
              <FormField
                label="Workshop Name"
                name="workshop_name"
                value={settings.workshop_name}
                onChange={handleChange}
                placeholder="Enter workshop name"
                required
              />

              <FormField
                label="Contact Number"
                name="phone"
                value={settings.phone}
                onChange={handleChange}
                placeholder="Enter contact number"
              />

              <FormField
                label="Email Address"
                name="email"
                type="email"
                value={settings.email}
                onChange={handleChange}
                placeholder="Enter email address"
              />

              <FormField
                label="Workshop Address"
                name="address"
                value={settings.address}
                onChange={handleChange}
                placeholder="Enter workshop address"
              />
            </div>
          </section>

          <section className="space-y-4">
            <h2 className="border-b border-slate-100 pb-3 font-semibold text-slate-800">
              Business Hours
            </h2>

            <div className="grid gap-4 md:grid-cols-2">
              <FormField
                label="Opening Time"
                name="opening_time"
                type="time"
                value={settings.opening_time}
                onChange={handleChange}
              />

              <FormField
                label="Closing Time"
                name="closing_time"
                type="time"
                value={settings.closing_time}
                onChange={handleChange}
              />
            </div>
          </section>

          <section className="space-y-4">
            <h2 className="border-b border-slate-100 pb-3 font-semibold text-slate-800">
              Financial Settings
            </h2>

            <div className="grid gap-4 md:grid-cols-2">
              <FormField
                label="Financial Year"
                name="financial_year"
                value={settings.financial_year}
                onChange={handleChange}
                placeholder="2026-2027"
                required
              />

              <FormField
                label="Tax Percentage"
                name="tax_percentage"
                type="number"
                value={settings.tax_percentage}
                onChange={handleChange}
                placeholder="18"
                min="0"
                max="100"
                step="0.01"
                required
              />
            </div>
          </section>

          <div className="flex justify-end border-t border-slate-100 pt-4">
            <button
              type="submit"
              disabled={saving}
              className="flex items-center gap-2 rounded-lg bg-blue-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-60"
            >
              <Save size={17} />
              {saving ? 'Saving...' : 'Save Settings'}
            </button>
          </div>
        </form>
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
