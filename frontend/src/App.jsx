
import {
  BrowserRouter,
  Navigate,
  Route,
  Routes,
} from 'react-router-dom'

import { AuthProvider } from './context/AuthContext.jsx'
import { useAuth } from './context/useAuth'
import ProtectedRoute from './components/ProtectedRoute'

import AdminLayout from './layouts/AdminLayout'
import AdvisorLayout from './layouts/AdvisorLayout'
import AdvisorSharedLayout from './layouts/AdvisorSharedLayout'
import TechnicianLayout from './layouts/TechnicianLayout'
import Login from './pages/Login'

import AdminDashboard from './pages/admin/AdminDashboard'
import StaffManagement from './pages/admin/StaffManagement'
import RolesPermissions from './pages/admin/RolesPermissions'
import WorkshopSettings from './pages/admin/WorkshopSettings'
import AuditLogs from './pages/admin/AuditLogs'
import ServiceCategories from './pages/admin/ServiceCategories'
import ServiceItems from './pages/admin/ServiceItems'
import Parts from './pages/admin/Parts'
import VehicleMakesModels from './pages/admin/VehicleMakesModels'
import ComplaintManagement from './pages/admin/ComplaintManagement'
import ServicePartKits from './pages/admin/ServicePartKits'
import ServicePackages from './pages/admin/ServicePackages'
import CustomerManagement from './pages/admin/CustomerManagement'
import VehicleManagement from './pages/admin/VehicleManagement'
import WorksheetManagement from './pages/advisor/WorksheetManagement'

import JobCardManagement from './pages/advisor/JobCardManagement'
import EstimateManagement from './pages/advisor/EstimateManagement'
import PublicEstimate from './pages/public/PublicEstimate'
import PublicConsent from './pages/public/PublicConsent'
import TechnicianDashboard from './pages/technician/TechnicianDashboard'
import AdvisorDashboard from './pages/advisor/AdvisorDashboard'


function RoleDashboardRedirect() {
  const { user, loading } = useAuth()

  if (loading) {
    return <div className="p-10 text-center">Loading...</div>
  }

  if (!user) {
    return <Navigate to="/login" replace />
  }

  if (user.role === 'ADMIN') {
    return <Navigate to="/admin" replace />
  }

  if (user.role === 'ADVISOR') {
    return <Navigate to="/advisor" replace />
  }

  if (user.role === 'TECHNICIAN') {
    return <Navigate to="/technician" replace />
  }

  return <Navigate to="/unauthorized" replace />
}


function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <Routes>

          <Route path="/login" element={<Login />} />

          {/* Admin routes */}
          <Route element={<ProtectedRoute allowedRoles={['ADMIN']} />}>
            <Route element={<AdminLayout />}>

              <Route
                path="/admin"
                element={<AdminDashboard />}
              />

              <Route
                path="/admin/staff"
                element={<StaffManagement />}
              />
              <Route
                path="/admin/customers"
                element={<CustomerManagement />}
              />
              <Route
                path="/admin/service-categories"
                element={<ServiceCategories />}
              />
              <Route
                path="/admin/service-items"
                element={<ServiceItems />}
              />
              <Route
                path="/admin/parts"
                element={<Parts />}
              />
              <Route
                path="/admin/vehicle-makes-models"
                element={<VehicleMakesModels />}
              />
              <Route
                path="/admin/vehicles"
                element={<VehicleManagement />}
              />
              <Route
                path="/admin/complaints"
                element={<ComplaintManagement />}
              />
              <Route
                path="/admin/service-part-kits"
                element={<ServicePartKits />}
              />
              <Route
                path="/admin/service-packages"
                element={<ServicePackages />}
              />
              <Route
                path="/admin/permissions"
                element={<RolesPermissions />}
              />

              <Route
                path="/admin/settings"
                element={<WorkshopSettings />}
              />

              <Route
                path="/admin/audit-logs"
                element={<AuditLogs />}
              />

            </Route>
          </Route>


                    {/* Advisor-only routes */}
          <Route element={<ProtectedRoute allowedRoles={['ADVISOR']} />}>
            <Route element={<AdvisorLayout />}>
              <Route
                path="/advisor"
                element={<AdvisorDashboard />}
              />
              <Route
                path="/advisor/job-cards/:jobCardId/worksheet"
                element={<WorksheetManagement />}
              />
            </Route>
          </Route>

          {/* Admin and Advisor shared pages */}
          <Route element={<ProtectedRoute allowedRoles={['ADMIN', 'ADVISOR']} />}>
            <Route element={<AdvisorSharedLayout />}>
              <Route
                path="/advisor/vehicle-receiving"
                element={<JobCardManagement />}
              />
              <Route
                path="/advisor/job-cards"
                element={<JobCardManagement />}
              />
              <Route
                path="/advisor/estimates"
                element={<EstimateManagement />}
              />
            </Route>
          </Route>


          {/* Technician routes */}
          <Route element={<ProtectedRoute allowedRoles={['TECHNICIAN']} />}>
            <Route element={<TechnicianLayout />}>
              <Route
                path="/technician"
                element={<TechnicianDashboard />}
              />
            </Route>
          </Route>


          {/* Unauthorized page */}
          <Route
            path="/unauthorized"
            element={
              <div className="p-10 text-center">
                <h1 className="text-2xl font-bold">Access Denied</h1>
                <p>You do not have permission to view this page.</p>
              </div>
            }
          />

          <Route
            path="/dashboard"
            element={<RoleDashboardRedirect />}
          />

          <Route
            path="/"
            element={<Navigate to="/dashboard" replace />}
          />

          <Route
            path="*"
            element={<Navigate to="/dashboard" replace />}
          />
          <Route
            path="/public/estimates/:publicToken"
            element={<PublicEstimate />}
          />
          <Route
            path="/public/consent/:token"
            element={<PublicConsent />}
          />

        </Routes>
      </AuthProvider>
    </BrowserRouter>
  )
}

export default App
