"use client"

import { useState, useEffect } from "react"
import { useRouter } from "next/navigation"
import { Button } from "@/components/ui/button"
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu"
import { Badge } from "@/components/ui/badge"
import { User, Stethoscope, Heart, Settings, Pill, ChevronDown } from "lucide-react"
import { roleAPI, roleUtils, UserRole } from "@/lib/roleManagement"

const roleIcons = {
  patient: User,
  doctor: Stethoscope,
  nurse: Heart,
  admin: Settings,
  pharmacist: Pill,
}

export function RoleSwitcher() {
  const [currentRole, setCurrentRole] = useState<UserRole | null>(null)
  const [availableRoles, setAvailableRoles] = useState<UserRole[]>([])
  const [isOpen, setIsOpen] = useState(false)
  const [isLoading, setIsLoading] = useState(false)
  const router = useRouter()

  useEffect(() => {
    loadUserRoles()
  }, [])

  const loadUserRoles = async () => {
    try {
      const rolesData = await roleAPI.getUserRoles()
      const verifiedRoles = roleUtils.getVerifiedRoles(rolesData.roles)
      setAvailableRoles(verifiedRoles)
      
      // Get current role
      const currentRoleData = await roleAPI.getCurrentRole()
      const currentRoleObj = verifiedRoles.find(r => r.id === currentRoleData.current_role)
      setCurrentRole(currentRoleObj || null)
    } catch (error) {
      console.error('Failed to load user roles:', error)
    }
  }

  const switchRole = async (newRole: UserRole) => {
    if (isLoading) return
    
    setIsLoading(true)
    try {
      const result = await roleAPI.switchRole(newRole.id)
      setCurrentRole(newRole)
      setIsOpen(false)
      
      // Redirect to new role dashboard
      if (result.route) {
        router.push(result.route)
      }
    } catch (error) {
      console.error('Failed to switch role:', error)
    } finally {
      setIsLoading(false)
    }
  }

  const getRoleIcon = (roleId: string) => {
    const IconComponent = roleIcons[roleId as keyof typeof roleIcons] || User
    return <IconComponent className="w-4 h-4" />
  }

  if (availableRoles.length <= 1) {
    return null // Don't show switcher if user has only one role
  }

  return (
    <DropdownMenu open={isOpen} onOpenChange={setIsOpen}>
      <DropdownMenuTrigger asChild>
        <Button 
          variant="outline" 
          className="flex items-center gap-2 min-w-[140px]"
          disabled={isLoading}
        >
          {currentRole && getRoleIcon(currentRole.id)}
          <span className="truncate">
            {currentRole?.title || 'Select Role'}
          </span>
          <ChevronDown className="w-4 h-4" />
        </Button>
      </DropdownMenuTrigger>
      <DropdownMenuContent align="end" className="w-56">
        {availableRoles.map((role) => (
          <DropdownMenuItem 
            key={role.id} 
            onClick={() => switchRole(role)}
            className={`flex items-center gap-3 p-3 cursor-pointer ${
              currentRole?.id === role.id ? 'bg-blue-50' : ''
            }`}
            disabled={isLoading}
          >
            <div className="flex items-center gap-3 flex-1">
              {getRoleIcon(role.id)}
              <div className="flex-1">
                <div className="font-medium">{role.title}</div>
                <div className="text-xs text-gray-500">
                  {roleUtils.getRoleDescription(role.id)}
                </div>
              </div>
            </div>
            <div className="flex items-center gap-1">
              {role.is_primary && (
                <Badge variant="secondary" className="text-xs">
                  Primary
                </Badge>
              )}
              {currentRole?.id === role.id && (
                <Badge variant="default" className="text-xs">
                  Current
                </Badge>
              )}
            </div>
          </DropdownMenuItem>
        ))}
      </DropdownMenuContent>
    </DropdownMenu>
  )
} 