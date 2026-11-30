
import { useState } from 'react'
import { Save, Settings } from 'lucide-react'

const initialSettings = {
  workshopName: '',
  phone: '',
  email: '',
  address: '',
  openingTime: '09:00',
  closingTime: '18:00',
  financialYear: '2026-2027',
  taxPercentage: '18',
}

export default function WorkshopSettings() {
  const [settings, setSettings] = useState(initialSettings)
  const [message, setMessage] = useState('')

  function handleChange(event) {
    const { name, value } = event.target

    setSettings((current) => ({
      ...current,
      [name]: value,
    }))

    setMessage('')
  }

  function handleSubmit(event) {
    event.preventDefault()
    setMessage(
      'Settings are currently displayed in this form only. Backend saving has not been implemented yet.'
    )
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-800">
          Workshop Settings
        </h1>
        <p className="mt-1 text-sm text-slate-500">
          Configure basic workshop information and business preferences.
        </p>
      </div>

      <div className="flex gap-3 rounded-lg border border-amber-200 bg-amber-50 p-4 text-sm text-amber-800">
        <Settings className="shrink-0" size={21} />
        <p>
          Backend storage is not connected yet. Saving this form will not
          update the database.
        </p>
      </div>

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
              name="workshopName"
              value={settings.workshopName}
              onChange={handleChange}
              placeholder="Enter workshop name"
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
              name="openingTime"
              type="time"
              value={settings.openingTime}
              onChange={handleChange}
            />

            <FormField
              label="Closing Time"
              name="closingTime"
              type="time"
              value={settings.closingTime}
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
              name="financialYear"
              value={settings.financialYear}
              onChange={handleChange}
              placeholder="2026-2027"
            />

            <FormField
              label="Tax Percentage"
              name="taxPercentage"
              type="number"
              value={settings.taxPercentage}
              onChange={handleChange}
              placeholder="18"
            />
          </div>
        </section>

        {message && (
          <div className="rounded-lg bg-amber-50 p-3 text-sm text-amber-800">
            {message}
          </div>
        )}

        <div className="flex justify-end">
          <button
            type="submit"
            className="flex items-center gap-2 rounded-lg bg-blue-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-blue-700"
          >
            <Save size={17} />
            Save Settings
          </button>
        </div>
      </form>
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
        className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
      />
    </label>
  )
}
