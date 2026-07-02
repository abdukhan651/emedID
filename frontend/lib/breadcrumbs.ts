import { Home, User, Shield, Heart, FileText, Calendar, Pill, Activity, Bot, AlertTriangle, Settings, Users, Database, BarChart3, QrCode, TestTube, Stethoscope } from "lucide-react"
import { BreadcrumbItem } from "@/components/ui/breadcrumb"

export const breadcrumbConfig = {
  // Home page
  home: [
    { label: "Home", href: "/", icon: Home }
  ],

  // Authentication pages
  login: [
    { label: "Home", href: "/", icon: Home },
    { label: "Login", icon: Shield }
  ],
  pinSetup: [
    { label: "Home", href: "/", icon: Home },
    { label: "Authentication", href: "/auth/login", icon: Shield },
    { label: "PIN Setup", icon: Shield }
  ],
  roleSelection: [
    { label: "Home", href: "/", icon: Home },
    { label: "Login", href: "/auth/login", icon: Shield },
    { label: "Role Selection", icon: User }
  ],

  // Patient pages
  patientDashboard: [
    { label: "Home", href: "/", icon: Home },
    { label: "Patient", icon: User },
    { label: "Dashboard", icon: Heart }
  ],
  patientRecords: [
    { label: "Home", href: "/", icon: Home },
    { label: "Patient", href: "/patient/dashboard", icon: User },
    { label: "Medical Records", icon: FileText }
  ],
  patientAppointments: [
    { label: "Home", href: "/", icon: Home },
    { label: "Patient", href: "/patient/dashboard", icon: User },
    { label: "Appointments", icon: Calendar }
  ],
  patientBookAppointment: [
    { label: "Home", href: "/", icon: Home },
    { label: "Patient", href: "/patient/dashboard", icon: User },
    { label: "Appointments", href: "/patient/appointments", icon: Calendar },
    { label: "Book Appointment", icon: Calendar }
  ],
  patientPrescriptions: [
    { label: "Home", href: "/", icon: Home },
    { label: "Patient", href: "/patient/dashboard", icon: User },
    { label: "Prescriptions", icon: Pill }
  ],
  patientTestResults: [
    { label: "Home", href: "/", icon: Home },
    { label: "Patient", href: "/patient/dashboard", icon: User },
    { label: "Test Results", icon: TestTube }
  ],
  patientAIHealth: [
    { label: "Home", href: "/", icon: Home },
    { label: "Patient", href: "/patient/dashboard", icon: User },
    { label: "AI Health Check", icon: Bot }
  ],
  patientEmergencyPlan: [
    { label: "Home", href: "/", icon: Home },
    { label: "Patient", href: "/patient/dashboard", icon: User },
    { label: "Emergency Plan", icon: AlertTriangle }
  ],

  patientProfile: [
    { label: "Home", href: "/", icon: Home },
    { label: "Patient", href: "/patient/dashboard", icon: User },
    { label: "Profile", icon: User }
  ],

  // Admin pages
  adminDashboard: [
    { label: "Home", href: "/", icon: Home },
    { label: "Admin", icon: Shield }
  ],

  // Emergency page
  emergency: [
    { label: "Home", href: "/", icon: Home },
    { label: "Emergency", icon: AlertTriangle }
  ],

  // Pharmacy pages (if they exist)
  pharmacy: [
    { label: "Home", href: "/", icon: Home },
    { label: "Pharmacy", icon: Pill }
  ],

  // Dashboard pages (if they exist)
  dashboard: [
    { label: "Home", href: "/", icon: Home },
    { label: "Dashboard", icon: BarChart3 }
  ],

  // Provider pages
  providerDashboard: [
    { label: "Home", href: "/", icon: Home },
    { label: "Provider", icon: Stethoscope },
    { label: "Dashboard", icon: BarChart3 }
  ],
  providerVisitRecord: [
    { label: "Home", href: "/", icon: Home },
    { label: "Provider", href: "/dashboard/provider", icon: Stethoscope },
    { label: "Visit Record", icon: FileText }
  ],
  providerPrescription: [
    { label: "Home", href: "/", icon: Home },
    { label: "Provider", href: "/dashboard/provider", icon: Stethoscope },
    { label: "Prescription", icon: Pill }
  ],
  providerLabResult: [
    { label: "Home", href: "/", icon: Home },
    { label: "Provider", href: "/dashboard/provider", icon: Stethoscope },
    { label: "Lab Results", icon: TestTube }
  ],
} as const

export type BreadcrumbKey = keyof typeof breadcrumbConfig

export function getBreadcrumbs(key: BreadcrumbKey): BreadcrumbItem[] {
  return [...(breadcrumbConfig[key] || [])]
}

// Utility function to get breadcrumbs based on current pathname
export function getBreadcrumbsFromPath(pathname: string): BreadcrumbItem[] {
  const pathSegments = pathname.split('/').filter(Boolean)
  
  if (pathSegments.length === 0) {
    return getBreadcrumbs('home')
  }

  // Map pathname to breadcrumb key
  const pathToKey: Record<string, BreadcrumbKey> = {
    'auth/login': 'login',
    'auth/pin-setup': 'pinSetup',
    'auth/role-selection': 'roleSelection',
    'patient/dashboard': 'patientDashboard',
    'patient/records': 'patientRecords',
    'patient/appointments': 'patientAppointments',
    'patient/appointments/book': 'patientBookAppointment',
    'patient/prescriptions': 'patientPrescriptions',
    'patient/test-results': 'patientTestResults',
    'patient/ai-health': 'patientAIHealth',
    'patient/emergency-plan': 'patientEmergencyPlan',
    'admin': 'adminDashboard',
    'emergency': 'emergency',
    'pharmacy': 'pharmacy',
    'dashboard': 'dashboard',
    'dashboard/provider': 'providerDashboard',
    'dashboard/provider/visit-record': 'providerVisitRecord',
    'dashboard/provider/prescription': 'providerPrescription',
    'dashboard/provider/lab-result': 'providerLabResult',
  }

  const key = pathToKey[pathSegments.join('/')]
  return key ? getBreadcrumbs(key) : getBreadcrumbs('home')
} 