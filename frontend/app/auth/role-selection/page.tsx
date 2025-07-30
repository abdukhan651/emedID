"use client"

import { useState } from "react"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Breadcrumb } from "@/components/ui/breadcrumb"
import { User, Stethoscope, Heart, Settings } from "lucide-react"
import { useRouter } from "next/navigation"
import { getBreadcrumbs } from "@/lib/breadcrumbs"

export default function RoleSelectionPage() {
  const [selectedRole, setSelectedRole] = useState<string | null>(null)
  const [isLoading, setIsLoading] = useState(false)
  const router = useRouter()

  const roles = [
    {
      id: "patient",
      title: "Patient",
      description: "Access your health records, appointments, and medical history",
      icon: User,
      color: "bg-blue-500",
      route: "/patient/dashboard",
    },
    {
      id: "doctor",
      title: "Doctor",
      description: "Manage patient records, diagnoses, and treatment plans",
      icon: Stethoscope,
      color: "bg-green-500",
      route: "/dashboard/provider",
    },
    {
      id: "nurse",
      title: "Nurse",
      description: "Record vital signs, assist with patient care",
      icon: Heart,
      color: "bg-pink-500",
      route: "/dashboard/provider",
    },
    {
      id: "admin",
      title: "Administrator",
      description: "System management, user roles, and analytics",
      icon: Settings,
      color: "bg-purple-500",
      route: "/admin",
    },
  ]

  const handleRoleSelection = async () => {
    if (!selectedRole) return

    setIsLoading(true)
    const role = roles.find((r) => r.id === selectedRole)

    // Simulate role setup
    setTimeout(() => {
      setIsLoading(false)
      if (role) {
        router.push(role.route)
      }
    }, 1500)
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-green-50">
      {/* Breadcrumb */}
      <div className="bg-white/80 backdrop-blur-sm border-b">
        <div className="container mx-auto px-4 py-2">
          <Breadcrumb items={getBreadcrumbs('roleSelection')} />
        </div>
      </div>

      <div className="flex items-center justify-center p-4 min-h-[calc(100vh-60px)]">
        <div className="w-full max-w-4xl">
          <div className="text-center mb-8">
            <h1 className="text-3xl font-bold text-gray-900 mb-2">Select Your Role</h1>
            <p className="text-gray-600">Choose how you'll be using eMedID</p>
          </div>

        <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          {roles.map((role) => (
            <Card
              key={role.id}
              className={`cursor-pointer transition-all duration-200 ${
                selectedRole === role.id ? "ring-2 ring-blue-500 shadow-lg" : "hover:shadow-md"
              }`}
              onClick={() => setSelectedRole(role.id)}
            >
              <CardHeader className="text-center">
                <div className={`w-16 h-16 ${role.color} rounded-full flex items-center justify-center mx-auto mb-4`}>
                  <role.icon className="w-8 h-8 text-white" />
                </div>
                <CardTitle className="text-lg">{role.title}</CardTitle>
                {selectedRole === role.id && <Badge className="mx-auto">Selected</Badge>}
              </CardHeader>
              <CardContent>
                <CardDescription className="text-center">{role.description}</CardDescription>
              </CardContent>
            </Card>
          ))}
        </div>

        <div className="text-center">
          <Button onClick={handleRoleSelection} disabled={!selectedRole || isLoading} size="lg" className="px-8">
            {isLoading ? "Setting up your account..." : "Continue"}
          </Button>
        </div>

        <div className="text-center mt-6">
          <p className="text-sm text-gray-500">You can change your role later in account settings</p>
        </div>
      </div>
    </div>
  </div>
  )
}
