"use client"

import { useState } from "react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Badge } from "@/components/ui/badge"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Alert, AlertDescription } from "@/components/ui/alert"
import { Breadcrumb } from "@/components/ui/breadcrumb"
import { Stethoscope, Search, Users, FileText, Plus, AlertTriangle, Shield, Bot, Upload, Eye, User } from "lucide-react"
import Link from "next/link"
import { getBreadcrumbs } from "@/lib/breadcrumbs"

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
    <div className="min-h-screen bg-gray-50">
      {/* Breadcrumb */}
      <div className="bg-white/80 backdrop-blur-sm border-b">
        <div className="container mx-auto px-4 py-2">
          <Breadcrumb items={getBreadcrumbs('providerDashboard')} />
        </div>
      </div>
      {/* Header */}
      <div className="bg-white shadow-sm border-b">
        <div className="container mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <div className="w-10 h-10 bg-green-600 rounded-full flex items-center justify-center">
                <Stethoscope className="w-5 h-5 text-white" />
              </div>
              <div>
                <h1 className="text-xl font-semibold">Provider Dashboard</h1>
                <p className="text-sm text-gray-600">Dr. Sarah Johnson - Cardiology</p>
              </div>
            </div>
            <div className="flex items-center gap-2">
              <Button variant="outline" size="sm">
                <Plus className="w-4 h-4 mr-2" />
                New Visit
              </Button>
            </div>
          </div>
        </div>
      </div>

      <div className="container mx-auto px-4 py-6">
        <Tabs defaultValue="overview" className="space-y-6">
          <TabsList className="grid w-full grid-cols-6">
            <TabsTrigger value="overview">Overview</TabsTrigger>
            <TabsTrigger value="patients">Patients</TabsTrigger>
            <TabsTrigger value="visits">Visits</TabsTrigger>
            <TabsTrigger value="labs">Lab Results</TabsTrigger>
            <TabsTrigger value="prescriptions">Prescriptions</TabsTrigger>
            <TabsTrigger value="consent">Consent</TabsTrigger>
          </TabsList>

          <TabsContent value="overview" className="space-y-6">
            {/* Quick Stats */}
            <div className="grid md:grid-cols-4 gap-6">
              <Card>
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm font-medium">Today's Patients</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold">12</div>
                  <p className="text-xs text-gray-600">3 pending</p>
                </CardContent>
              </Card>

              <Card>
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm font-medium">Active Cases</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold">45</div>
                  <p className="text-xs text-gray-600">Under treatment</p>
                </CardContent>
              </Card>

              <Card>
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm font-medium">Lab Results</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold">8</div>
                  <p className="text-xs text-gray-600">Pending review</p>
                </CardContent>
              </Card>

              <Card>
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm font-medium">Prescriptions</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold">23</div>
                  <p className="text-xs text-gray-600">This week</p>
                </CardContent>
              </Card>
            </div>

            {/* Today's Schedule */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Users className="w-5 h-5" />
                  Today's Schedule
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {todaySchedule.map((appointment, index) => (
                    <div key={index} className="flex items-center justify-between p-4 border rounded-lg">
                      <div className="flex items-center gap-4">
                        <div className="text-sm font-mono bg-gray-100 px-2 py-1 rounded">{appointment.time}</div>
                        <div>
                          <h4 className="font-medium">{appointment.patient}</h4>
                          <p className="text-sm text-gray-600">{appointment.type}</p>
                        </div>
                      </div>
                      <Badge
                        variant={
                          appointment.status === "confirmed"
                            ? "default"
                            : appointment.status === "in-progress"
                              ? "secondary"
                              : "outline"
                        }
                      >
                        {appointment.status}
                      </Badge>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>

            {/* Recent Patients */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <FileText className="w-5 h-5" />
                  Recent Patients
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {recentPatients.map((patient) => (
                    <div key={patient.id} className="flex items-center justify-between p-4 border rounded-lg">
                      <div>
                        <h4 className="font-medium">{patient.name}</h4>
                        <p className="text-sm text-gray-600">
                          Age: {patient.age} • {patient.condition}
                        </p>
                        <p className="text-sm text-gray-500">Last visit: {patient.lastVisit}</p>
                      </div>
                      <div className="flex items-center gap-2">
                        <Badge variant="outline">{patient.status}</Badge>
                        <Button variant="outline" size="sm">
                          <Eye className="w-4 h-4" />
                        </Button>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="patients" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Search className="w-5 h-5" />
                  Patient Search
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="flex gap-4 mb-6">
                  <Input
                    placeholder="Search by name, ID, or phone number..."
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                    className="flex-1"
                  />
                  <Button>Search</Button>
                </div>

                {/* Consent Check Alert */}
                <Alert className="mb-4">
                  <Shield className="h-4 w-4" />
                  <AlertDescription>
                    Patient consent verification required for all record access. Access will be automatically logged.
                  </AlertDescription>
                </Alert>

                <div className="text-center py-8 text-gray-500">Enter search criteria to find patients</div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="visits" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Plus className="w-5 h-5" />
                  Add New Visit Record
                </CardTitle>
                <CardDescription>Document patient symptoms, diagnosis, and treatment</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="grid md:grid-cols-2 gap-4">
                  <Link href="/dashboard/provider/visit-record">
                    <Button className="w-full h-20 bg-transparent border-2 border-dashed border-gray-300 hover:border-blue-500 hover:bg-blue-50">
                      <Plus className="w-6 h-6 mr-2" />
                      Create Visit Record
                    </Button>
                  </Link>
                  <Link href="/dashboard/provider/patient-registration">
                    <Button variant="outline" className="w-full h-20 bg-transparent border-2 border-dashed border-gray-300 hover:border-green-500 hover:bg-green-50">
                      <User className="w-6 h-6 mr-2" />
                      Register New Patient
                    </Button>
                  </Link>
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="labs" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Upload className="w-5 h-5" />
                  Lab Results Management
                </CardTitle>
                <CardDescription>Upload and manage laboratory reports</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="grid md:grid-cols-2 gap-4">
                  <Link href="/dashboard/provider/lab-result">
                    <Button variant="outline" className="w-full h-20 bg-transparent border-2 border-dashed border-gray-300 hover:border-blue-500 hover:bg-blue-50">
                      <Upload className="w-6 h-6 mr-2" />
                      Enter Lab Results
                    </Button>
                  </Link>
                  <Button variant="outline" className="h-20 bg-transparent">
                    <FileText className="w-6 h-6 mr-2" />
                    View Pending Results
                  </Button>
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="prescriptions" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Bot className="w-5 h-5" />
                  AI-Powered Prescription Assistant
                </CardTitle>
                <CardDescription>Smart medication checking with drug interaction alerts</CardDescription>
              </CardHeader>
              <CardContent>
                <Alert className="mb-4">
                  <AlertTriangle className="h-4 w-4" />
                  <AlertDescription>
                    AI medication checker will alert you to potential drug interactions and contraindications.
                  </AlertDescription>
                </Alert>
                <Link href="/dashboard/provider/prescription">
                  <Button className="w-full">
                    <Plus className="w-4 h-4 mr-2" />
                    Create New Prescription
                  </Button>
                </Link>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="consent" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Shield className="w-5 h-5" />
                  Patient Consent Verification
                </CardTitle>
                <CardDescription>All patient record access requires verified consent</CardDescription>
              </CardHeader>
              <CardContent>
                <Alert>
                  <Shield className="h-4 w-4" />
                  <AlertDescription>
                    Every access to patient records is logged and requires active consent verification. Patients can
                    grant or revoke access permissions at any time.
                  </AlertDescription>
                </Alert>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </div>
    </div>
  )
}
