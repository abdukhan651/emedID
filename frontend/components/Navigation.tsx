"use client"

import { useState, useEffect } from "react"
import { useRouter, usePathname } from "next/navigation"
import { Button } from "@/components/ui/button"
import { Breadcrumb } from "@/components/ui/breadcrumb"
import { Stethoscope, User, Settings, LogOut, Menu, X } from "lucide-react"
import { RoleSwitcher } from "@/components/RoleSwitcher"
import { roleAPI, roleUtils, UserRole } from "@/lib/roleManagement"
import { getBreadcrumbs } from "@/lib/breadcrumbs"

interface NavigationProps {
  title?: string
  subtitle?: string
  breadcrumbKey?: string
  showRoleSwitcher?: boolean
  children?: React.ReactNode
}

export function Navigation({ 
  title = "Dashboard", 
  subtitle, 
  breadcrumbKey,
  showRoleSwitcher = true,
  children 
}: NavigationProps) {
  const [currentRole, setCurrentRole] = useState<UserRole | null>(null)
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false)
  const router = useRouter()
  const pathname = usePathname()

  useEffect(() => {
    loadCurrentRole()
  }, [])

  const loadCurrentRole = async () => {
    try {
      const currentRoleData = await roleAPI.getCurrentRole()
      const rolesData = await roleAPI.getUserRoles()
      const verifiedRoles = roleUtils.getVerifiedRoles(rolesData.roles)
      const currentRoleObj = verifiedRoles.find(r => r.id === currentRoleData.current_role)
      setCurrentRole(currentRoleObj || null)
    } catch (error) {
      console.error('Failed to load current role:', error)
    }
  }

  const handleLogout = () => {
    // Clear tokens and redirect to login
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
    router.push('/auth/login')
  }

  const getRoleIcon = (roleId: string) => {
    const icons = {
      patient: User,
      doctor: Stethoscope,
      nurse: Stethoscope,
      admin: Settings,
      pharmacist: Stethoscope,
    }
    const IconComponent = icons[roleId as keyof typeof icons] || User
    return <IconComponent className="w-5 h-5" />
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Breadcrumb */}
      {breadcrumbKey && (
        <div className="bg-white/80 backdrop-blur-sm border-b">
          <div className="container mx-auto px-4 py-2">
            <Breadcrumb items={getBreadcrumbs(breadcrumbKey as any)} />
          </div>
        </div>
      )}

      {/* Header */}
      <div className="bg-white shadow-sm border-b">
        <div className="container mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            {/* Left side - Title and role info */}
            <div className="flex items-center gap-4">
              {currentRole && (
                <div className={`w-10 h-10 ${roleUtils.getRoleColor(currentRole.id)} rounded-full flex items-center justify-center`}>
                  {getRoleIcon(currentRole.id)}
                </div>
              )}
              <div>
                <h1 className="text-xl font-semibold">{title}</h1>
                {subtitle && (
                  <p className="text-sm text-gray-600">{subtitle}</p>
                )}
                {currentRole && !subtitle && (
                  <p className="text-sm text-gray-600">{currentRole.title}</p>
                )}
              </div>
            </div>

            {/* Right side - Actions */}
            <div className="flex items-center gap-2">
              {/* Role Switcher */}
              {showRoleSwitcher && <RoleSwitcher />}
              
              {/* Mobile menu button */}
              <Button
                variant="outline"
                size="sm"
                className="md:hidden"
                onClick={() => setIsMobileMenuOpen(!isMobileMenuOpen)}
              >
                {isMobileMenuOpen ? <X className="w-4 h-4" /> : <Menu className="w-4 h-4" />}
              </Button>

              {/* Logout button */}
              <Button variant="outline" size="sm" onClick={handleLogout}>
                <LogOut className="w-4 h-4 mr-2" />
                <span className="hidden sm:inline">Logout</span>
              </Button>
            </div>
          </div>

          {/* Mobile menu */}
          {isMobileMenuOpen && (
            <div className="md:hidden mt-4 pt-4 border-t">
              <div className="flex flex-col gap-2">
                {showRoleSwitcher && (
                  <div className="w-full">
                    <RoleSwitcher />
                  </div>
                )}
                <Button variant="outline" size="sm" onClick={handleLogout} className="w-full">
                  <LogOut className="w-4 h-4 mr-2" />
                  Logout
                </Button>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Main content */}
      <div className="container mx-auto px-4 py-6">
        {children}
      </div>
    </div>
  )
} 