"use client"

import { useState } from "react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Badge } from "@/components/ui/badge"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Alert, AlertDescription } from "@/components/ui/alert"
import { Stethoscope, Search, Users, FileText, Plus, AlertTriangle, Shield, Bot, Upload, Eye, User } from "lucide-react"
import Link from "next/link"
import { Navigation } from "@/components/Navigation"

export default function ProviderDashboard() {
  const [searchQuery, setSearchQuery] = useState("")
  const [selectedPatient, setSelectedPatient] = useState<any>(null)

  const recentPatients = [
    {
      id: 1,
      name: "John Doe",
      age: 45,
      lastVisit: "2024-01-15",
      condition: "Hypertension",
      status: "stable",
    },
    {
      id: 2,
      name: "Jane Smith",
      age: 32,
      lastVisit: "2024-01-14",
      condition: "Diabetes",
      status: "monitoring",
    },
    {
      id: 3,
      name: "Robert Johnson",
      age: 58,
      lastVisit: "2024-01-13",
      condition: "Cardiac Checkup",
      status: "follow-up",
    },
  ]

  const todaySchedule = [
    {
      time: "09:00",
      patient: "Alice Brown",
      type: "Consultation",
      status: "confirmed",
    },
    {
      time: "10:30",
      patient: "David Wilson",
      type: "Follow-up",
      status: "in-progress",
    },
    {
      time: "14:00",
      patient: "Emma Davis",
      type: "New Patient",
      status: "pending",
    },
  ]

  return (
    <Navigation 
      title="Provider Dashboard" 
      subtitle="Dr. Sarah Johnson - Cardiology"
      breadcrumbKey="providerDashboard"
      showRoleSwitcher={true}
    >
      <Tabs defaultValue="overview" className="space-y-6">
        <TabsList className="grid w-full grid-cols-6">
          <TabsTrigger value="overview">Overview</TabsTrigger>
          <TabsTrigger value="patients">Patients</TabsTrigger>
          <TabsTrigger value="schedule">Schedule</TabsTrigger>
          <TabsTrigger value="records">Records</TabsTrigger>
          <TabsTrigger value="ai">AI Health</TabsTrigger>
          <TabsTrigger value="settings">Settings</TabsTrigger>
        </TabsList>

        {/* Overview Tab */}
        <TabsContent value="overview" className="space-y-6">
          {/* Quick Actions */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            <Card className="cursor-pointer hover:shadow-md transition-shadow">
              <CardHeader className="pb-3">
                <CardTitle className="text-sm font-medium">New Visit</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="flex items-center justify-between">
                  <Plus className="w-8 h-8 text-blue-500" />
                  <span className="text-2xl font-bold">+</span>
                </div>
              </CardContent>
            </Card>

            <Card className="cursor-pointer hover:shadow-md transition-shadow">
              <CardHeader className="pb-3">
                <CardTitle className="text-sm font-medium">Today's Patients</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="flex items-center justify-between">
                  <Users className="w-8 h-8 text-green-500" />
                  <span className="text-2xl font-bold">{todaySchedule.length}</span>
                </div>
              </CardContent>
            </Card>

            <Card className="cursor-pointer hover:shadow-md transition-shadow">
              <CardHeader className="pb-3">
                <CardTitle className="text-sm font-medium">Pending Records</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="flex items-center justify-between">
                  <FileText className="w-8 h-8 text-orange-500" />
                  <span className="text-2xl font-bold">5</span>
                </div>
              </CardContent>
            </Card>

            <Card className="cursor-pointer hover:shadow-md transition-shadow">
              <CardHeader className="pb-3">
                <CardTitle className="text-sm font-medium">AI Analysis</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="flex items-center justify-between">
                  <Bot className="w-8 h-8 text-purple-500" />
                  <span className="text-2xl font-bold">3</span>
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Recent Activity */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Recent Patients */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Users className="w-5 h-5" />
                  Recent Patients
                </CardTitle>
                <CardDescription>Patients you've seen recently</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  {recentPatients.map((patient) => (
                    <div key={patient.id} className="flex items-center justify-between p-3 border rounded-lg">
                      <div className="flex items-center gap-3">
                        <div className="w-8 h-8 bg-blue-100 rounded-full flex items-center justify-center">
                          <User className="w-4 h-4 text-blue-600" />
                        </div>
                        <div>
                          <p className="font-medium">{patient.name}</p>
                          <p className="text-sm text-gray-500">{patient.age} years • {patient.condition}</p>
                        </div>
                      </div>
                      <div className="flex items-center gap-2">
                        <Badge variant={patient.status === 'stable' ? 'default' : 'secondary'}>
                          {patient.status}
                        </Badge>
                        <Button variant="ghost" size="sm">
                          <Eye className="w-4 h-4" />
                        </Button>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>

            {/* Today's Schedule */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Stethoscope className="w-5 h-5" />
                  Today's Schedule
                </CardTitle>
                <CardDescription>Your appointments for today</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  {todaySchedule.map((appointment, index) => (
                    <div key={index} className="flex items-center justify-between p-3 border rounded-lg">
                      <div className="flex items-center gap-3">
                        <div className="text-sm font-mono text-gray-500 w-12">
                          {appointment.time}
                        </div>
                        <div>
                          <p className="font-medium">{appointment.patient}</p>
                          <p className="text-sm text-gray-500">{appointment.type}</p>
                        </div>
                      </div>
                      <Badge variant={
                        appointment.status === 'confirmed' ? 'default' : 
                        appointment.status === 'in-progress' ? 'secondary' : 'outline'
                      }>
                        {appointment.status}
                      </Badge>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Alerts */}
          <Alert>
            <AlertTriangle className="h-4 w-4" />
            <AlertDescription>
              You have 3 pending lab results to review and 2 patient records that need updates.
            </AlertDescription>
          </Alert>
        </TabsContent>

        {/* Patients Tab */}
        <TabsContent value="patients" className="space-y-6">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <div className="relative">
                <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-4 h-4" />
                <Input
                  placeholder="Search patients..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  className="pl-10 w-80"
                />
              </div>
            </div>
            <Button>
              <Plus className="w-4 h-4 mr-2" />
              Add Patient
            </Button>
          </div>

          <Card>
            <CardHeader>
              <CardTitle>Patient Directory</CardTitle>
              <CardDescription>Manage and view all your patients</CardDescription>
            </CardHeader>
            <CardContent>
              <p className="text-gray-500">Patient management interface will be implemented here.</p>
            </CardContent>
          </Card>
        </TabsContent>

        {/* Schedule Tab */}
        <TabsContent value="schedule" className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>Appointment Schedule</CardTitle>
              <CardDescription>Manage your appointments and schedule</CardDescription>
            </CardHeader>
            <CardContent>
              <p className="text-gray-500">Schedule management interface will be implemented here.</p>
            </CardContent>
          </Card>
        </TabsContent>

        {/* Records Tab */}
        <TabsContent value="records" className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>Medical Records</CardTitle>
              <CardDescription>Access and manage patient medical records</CardDescription>
            </CardHeader>
            <CardContent>
              <p className="text-gray-500">Medical records interface will be implemented here.</p>
            </CardContent>
          </Card>
        </TabsContent>

        {/* AI Health Tab */}
        <TabsContent value="ai" className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>AI Health Assistant</CardTitle>
              <CardDescription>AI-powered health analysis and recommendations</CardDescription>
            </CardHeader>
            <CardContent>
              <p className="text-gray-500">AI health interface will be implemented here.</p>
            </CardContent>
          </Card>
        </TabsContent>

        {/* Settings Tab */}
        <TabsContent value="settings" className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>Provider Settings</CardTitle>
              <CardDescription>Manage your account and preferences</CardDescription>
            </CardHeader>
            <CardContent>
              <p className="text-gray-500">Settings interface will be implemented here.</p>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </Navigation>
  )
}
