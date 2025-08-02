"use client"

import { useState, useEffect } from "react"
import { useRouter } from "next/navigation"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { User, Stethoscope, Heart, Settings, Pill, Loader2 } from "lucide-react"
import { roleAPI, roleUtils, UserRole } from "@/lib/roleManagement"

const roleIcons = {
  patient: User,
  doctor: Stethoscope,
  nurse: Heart,
  admin: Settings,
  pharmacist: Pill,
}

export default function RoleSelectionPage() {
  const [userRoles, setUserRoles] = useState<UserRole[]>([])
  const [selectedRole, setSelectedRole] = useState<string | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [isRedirecting, setIsRedirecting] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const router = useRouter()

  useEffect(() => {
    loadUserRoles()
  }, [])

  const loadUserRoles = async () => {
    try {
      setIsLoading(true)
      setError(null)
      
      // First, check if user has set a PIN
      const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8000'
      try {
        const pinCheckResponse = await fetch(`${API_BASE_URL}/api/users/my-emed-id/`, {
          headers: {
            'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
            'Content-Type': 'application/json',
          },
        })
        
        if (pinCheckResponse.ok) {
          const pinData = await pinCheckResponse.json()
          console.log('PIN check data:', pinData) // Debug log
          
          // If user doesn't have a PIN set, redirect to PIN setup
          if (pinData.success && pinData.data && !pinData.data.pin_set) {
            console.log('No PIN set, redirecting to PIN setup') // Debug log
            router.push('/auth/pin-setup')
            return
          }
        } else {
          console.log('PIN check failed:', pinCheckResponse.status) // Debug log
        }
      } catch (error) {
        console.error('Error checking PIN:', error) // Debug log
      }
      
      const rolesData = await roleAPI.getUserRoles()
      const verifiedRoles = roleUtils.getVerifiedRoles(rolesData.roles)
      setUserRoles(verifiedRoles)

      // If user has no roles, show error
      if (verifiedRoles.length === 0) {
        setError("No roles assigned. Please contact administrator.")
        return
      }

      // If user has only one role, auto-redirect
      if (verifiedRoles.length === 1) {
        const singleRole = verifiedRoles[0]
        setIsRedirecting(true)
        router.push(singleRole.route)
        return
      }

      // If user has multiple roles, auto-select primary role
      const primaryRole = roleUtils.getPrimaryRole(verifiedRoles)
      if (primaryRole) {
        setSelectedRole(primaryRole.id)
      } else {
        // If no primary role, select the first one
        setSelectedRole(verifiedRoles[0].id)
      }

    } catch (error) {
      console.error('Failed to load user roles:', error)
      setError("Failed to load your roles. Please try again.")
    } finally {
      setIsLoading(false)
    }
  }

  const handleRoleSelection = async () => {
    if (!selectedRole || isRedirecting) return

    setIsRedirecting(true)
    const role = userRoles.find((r) => r.id === selectedRole)

    if (role) {
      try {
        // Switch to selected role
        await roleAPI.switchRole(role.id)
        router.push(role.route)
      } catch (error) {
        console.error('Failed to switch role:', error)
        setError("Failed to switch role. Please try again.")
        setIsRedirecting(false)
      }
    }
  }

  const getRoleIcon = (roleId: string) => {
    const IconComponent = roleIcons[roleId as keyof typeof roleIcons] || User
    return <IconComponent className="w-8 h-8 text-white" />
  }

  // Loading state
  if (isLoading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 to-green-50 flex items-center justify-center p-4">
        <div className="text-center">
          <Loader2 className="w-8 h-8 animate-spin mx-auto mb-4 text-blue-500" />
          <h2 className="text-xl font-semibold text-gray-900 mb-2">Loading your roles...</h2>
          <p className="text-gray-600">Please wait while we fetch your account information.</p>
        </div>
      </div>
    )
  }

  // Error state
  if (error) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 to-green-50 flex items-center justify-center p-4">
        <div className="text-center max-w-md">
          <div className="bg-red-100 rounded-full w-16 h-16 flex items-center justify-center mx-auto mb-4">
            <Settings className="w-8 h-8 text-red-500" />
          </div>
          <h2 className="text-xl font-semibold text-gray-900 mb-2">Role Assignment Required</h2>
          <p className="text-gray-600 mb-6">{error}</p>
          <Button onClick={loadUserRoles} variant="outline">
            Try Again
          </Button>
        </div>
      </div>
    )
  }

  // Redirecting state
  if (isRedirecting) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 to-green-50 flex items-center justify-center p-4">
        <div className="text-center">
          <Loader2 className="w-8 h-8 animate-spin mx-auto mb-4 text-blue-500" />
          <h2 className="text-xl font-semibold text-gray-900 mb-2">Redirecting...</h2>
          <p className="text-gray-600">Taking you to your dashboard.</p>
        </div>
      </div>
    )
  }

  // Multiple roles selection
  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-green-50 flex items-center justify-center p-4">
      <div className="w-full max-w-4xl">
        <div className="text-center mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">Choose Your Role</h1>
          <p className="text-gray-600">
            You have multiple roles. Select which role you want to use right now.
          </p>
        </div>

        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6 mb-8">
          {userRoles.map((role) => (
            <Card
              key={role.id}
              className={`cursor-pointer transition-all duration-200 ${
                selectedRole === role.id ? "ring-2 ring-blue-500 shadow-lg" : "hover:shadow-md"
              }`}
              onClick={() => setSelectedRole(role.id)}
            >
              <CardHeader className="text-center">
                <div className={`w-16 h-16 ${roleUtils.getRoleColor(role.id)} rounded-full flex items-center justify-center mx-auto mb-4`}>
                  {getRoleIcon(role.id)}
                </div>
                <CardTitle className="text-lg">{role.title}</CardTitle>
                <div className="flex justify-center gap-2">
                  {role.is_primary && <Badge variant="secondary">Primary</Badge>}
                  {selectedRole === role.id && <Badge>Selected</Badge>}
                </div>
              </CardHeader>
              <CardContent>
                <CardDescription className="text-center">
                  {roleUtils.getRoleDescription(role.id)}
                </CardDescription>
              </CardContent>
            </Card>
          ))}
        </div>

        <div className="text-center">
          <Button 
            onClick={handleRoleSelection} 
            disabled={!selectedRole || isRedirecting} 
            size="lg" 
            className="px-8"
          >
            {isRedirecting ? (
              <>
                <Loader2 className="w-4 h-4 animate-spin mr-2" />
                Redirecting...
              </>
            ) : (
              "Continue"
            )}
          </Button>
        </div>

        <div className="text-center mt-6">
          <p className="text-sm text-gray-500">
            You can switch roles anytime from the menu
          </p>
        </div>
      </div>
    </div>
  )
}
