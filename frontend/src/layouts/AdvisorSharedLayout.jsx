import { useAuth } from '../context/useAuth'
import AdminLayout from './AdminLayout'
import AdvisorLayout from './AdvisorLayout'

export default function AdvisorSharedLayout() {
  const { user } = useAuth()

  if (user?.role === 'ADMIN') {
    return <AdminLayout />
  }

  return <AdvisorLayout />
}
