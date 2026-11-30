
import { useState } from 'react'
import { ClipboardList, Search } from 'lucide-react'

export default function AuditLogs() {
  const [search, setSearch] = useState('')
  const [date, setDate] = useState('')

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-800">
          Audit Logs
        </h1>
        <p className="mt-1 text-sm text-slate-500">
          Review important activities performed by ServiceBay users.
        </p>
      </div>

      <div className="grid gap-3 rounded-xl border border-slate-200 bg-white p-4 shadow-sm md:grid-cols-2">
        <div className="relative">
          <Search
            size={18}
            className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400"
          />

          <input
            type="text"
            value={search}
            onChange={(event) => setSearch(event.target.value)}
            placeholder="Search activity or username"
            className="w-full rounded-lg border border-slate-300 py-2.5 pl-10 pr-3 text-sm outline-none focus:border-blue-500"
          />
        </div>

        <input
          type="date"
          value={date}
          onChange={(event) => setDate(event.target.value)}
          className="rounded-lg border border-slate-300 px-3 py-2.5 text-sm outline-none focus:border-blue-500"
        />
      </div>

      <div className="rounded-xl border border-slate-200 bg-white p-10 text-center shadow-sm">
        <div className="mx-auto mb-4 flex h-14 w-14 items-center justify-center rounded-full bg-slate-100 text-slate-500">
          <ClipboardList size={27} />
        </div>

        <h2 className="font-semibold text-slate-800">
          No audit records available
        </h2>

        <p className="mx-auto mt-2 max-w-md text-sm leading-6 text-slate-500">
          Audit log storage and API integration have not been implemented
          yet. Once connected, this page will show user actions, timestamps,
          and activity details.
        </p>
      </div>
    </div>
  )
}
