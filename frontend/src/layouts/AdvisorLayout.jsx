
import { useState } from 'react'
import { Outlet } from 'react-router-dom'
import AdvisorSidebar from '../components/advisor/AdvisorSidebar'
import RoleHeader from '../components/shared/RoleHeader'

export default function AdvisorLayout() {
  const [sidebarOpen, setSidebarOpen] = useState(false)

  return (
    <div className="min-h-screen bg-slate-100">
      {sidebarOpen && (
        <button
          type="button"
          aria-label="Close navigation menu"
          onClick={() => setSidebarOpen(false)}
          className="fixed inset-0 z-40 bg-slate-950/50 md:hidden"
        />
      )}

      <AdvisorSidebar
        isOpen={sidebarOpen}
        onClose={() => setSidebarOpen(false)}
      />

      <div className="min-h-screen min-w-0 md:pl-64">
        <RoleHeader
          roleTitle="Service Advisor"
          onMenuClick={() => setSidebarOpen(true)}
        />

        <main className="min-w-0 p-4 sm:p-6 lg:p-8">
          <Outlet />
        </main>
      </div>
    </div>
  )
}

