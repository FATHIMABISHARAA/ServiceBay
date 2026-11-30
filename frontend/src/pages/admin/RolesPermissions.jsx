
import { ShieldCheck } from 'lucide-react'

const permissions = [
  ['View admin dashboard', 'Yes', 'No', 'No'],
  ['Manage staff accounts', 'Yes', 'No', 'No'],
  ['Manage workshop settings', 'Yes', 'No', 'No'],
  ['View audit logs', 'Yes', 'No', 'No'],
  ['Manage customers and vehicles', 'Yes', 'Yes', 'No'],
  ['Create and manage job cards', 'Yes', 'Yes', 'No'],
  ['Create estimates', 'Yes', 'Yes', 'No'],
  ['View estimate prices', 'Yes', 'Yes', 'No'],
  ['View assigned jobs', 'Yes', 'Yes', 'Yes'],
  ['Update technical work', 'Yes', 'No', 'Yes'],
  ['Record inspection findings', 'Yes', 'Yes', 'Yes'],
]

function AccessValue({ value }) {
  return (
    <span
      className={`rounded-full px-3 py-1 text-xs font-semibold ${
        value === 'Yes'
          ? 'bg-green-100 text-green-700'
          : 'bg-slate-100 text-slate-500'
      }`}
    >
      {value}
    </span>
  )
}

export default function RolesPermissions() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-800">
          Roles & Permissions
        </h1>
        <p className="mt-1 text-sm text-slate-500">
          Review access responsibilities for each ServiceBay role.
        </p>
      </div>

      <div className="flex gap-3 rounded-lg border border-blue-200 bg-blue-50 p-4 text-sm text-blue-800">
        <ShieldCheck className="shrink-0" size={21} />
        <p>
          This is the planned access matrix. Actual access must always be
          enforced by the Django backend, not just by the frontend.
        </p>
      </div>

      <div className="overflow-x-auto rounded-xl border border-slate-200 bg-white shadow-sm">
        <table className="w-full min-w-[650px] text-left text-sm">
          <thead className="bg-slate-50 text-slate-600">
            <tr>
              <th className="p-4 font-semibold">Permission</th>
              <th className="p-4 font-semibold">Admin</th>
              <th className="p-4 font-semibold">Advisor</th>
              <th className="p-4 font-semibold">Technician</th>
            </tr>
          </thead>

          <tbody>
            {permissions.map((item) => (
              <tr key={item[0]} className="border-t border-slate-100">
                <td className="p-4 font-medium text-slate-700">
                  {item[0]}
                </td>
                {item.slice(1).map((value, index) => (
                  <td className="p-4" key={index}>
                    <AccessValue value={value} />
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
