"use client"

import { useState } from "react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Input } from "@/components/ui/input"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Alert, AlertDescription } from "@/components/ui/alert"
import { Progress } from "@/components/ui/progress"
import {
  Pill,
  Clock,
  AlertTriangle,
  Calendar,
  MapPin,
  Phone,
  QrCode,
  Bell,
  Search,
  Filter,
  RefreshCw,
} from "lucide-react"
import { Breadcrumb } from "@/components/ui/breadcrumb"
import { getBreadcrumbs } from "@/lib/breadcrumbs"

export default function PrescriptionsPage() {
  const [searchQuery, setSearchQuery] = useState("")

  const activePrescriptions = [
    {
      id: 1,
      medication: "Lisinopril",
      dosage: "10mg",
      frequency: "Once daily",
      prescribedBy: "Dr. Sarah Johnson",
      prescribedDate: "2024-01-15",
      duration: "90 days",
      refillsLeft: 2,
      totalRefills: 3,
      nextRefillDate: "2024-04-15",
      instructions: "Take with food in the morning",
      sideEffects: ["Dizziness", "Dry cough", "Fatigue"],
      pharmacy: "MedCare Pharmacy",
      status: "active",
      adherence: 95,
    },
    {
      id: 2,
      medication: "Amlodipine",
      dosage: "5mg",
      frequency: "Once daily",
      prescribedBy: "Dr. Sarah Johnson",
      prescribedDate: "2024-01-15",
      duration: "90 days",
      refillsLeft: 1,
      totalRefills: 3,
      nextRefillDate: "2024-03-20",
      instructions: "Take at the same time each day",
      sideEffects: ["Swelling", "Flushing", "Fatigue"],
      pharmacy: "MedCare Pharmacy",
      status: "refill-due",
      adherence: 88,
    },
    {
      id: 3,
      medication: "Metformin",
      dosage: "500mg",
      frequency: "Twice daily",
      prescribedBy: "Dr. Michael Chen",
      prescribedDate: "2024-01-10",
      duration: "90 days",
      refillsLeft: 3,
      totalRefills: 5,
      nextRefillDate: "2024-04-10",
      instructions: "Take with meals to reduce stomach upset",
      sideEffects: ["Nausea", "Diarrhea", "Metallic taste"],
      pharmacy: "Community Pharmacy",
      status: "active",
      adherence: 92,
    },
  ]

  const medicationHistory = [
    {
      id: 4,
      medication: "Atorvastatin",
      dosage: "20mg",
      frequency: "Once daily",
      prescribedBy: "Dr. Sarah Johnson",
      prescribedDate: "2023-06-15",
      endDate: "2023-12-15",
      reason: "Completed course",
      status: "completed",
    },
    {
      id: 5,
      medication: "Amoxicillin",
      dosage: "500mg",
      frequency: "Three times daily",
      prescribedBy: "Dr. Michael Chen",
      prescribedDate: "2023-11-20",
      endDate: "2023-11-30",
      reason: "Antibiotic course completed",
      status: "completed",
    },
  ]

  const upcomingRefills = [
    {
      medication: "Amlodipine 5mg",
      dueDate: "2024-03-20",
      daysLeft: 5,
      pharmacy: "MedCare Pharmacy",
      autoRefill: true,
    },
    {
      medication: "Metformin 500mg",
      dueDate: "2024-04-10",
      daysLeft: 26,
      pharmacy: "Community Pharmacy",
      autoRefill: false,
    },
  ]

  const getStatusColor = (status: string) => {
    switch (status) {
      case "active":
        return "default"
      case "refill-due":
        return "destructive"
      case "completed":
        return "outline"
      case "discontinued":
        return "secondary"
      default:
        return "secondary"
    }
  }

  const getAdherenceColor = (adherence: number) => {
    if (adherence >= 90) return "text-green-600"
    if (adherence >= 80) return "text-yellow-600"
    return "text-red-600"
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Breadcrumb */}
      <div className="bg-white/80 backdrop-blur-sm border-b">
        <div className="container mx-auto px-4 py-2">
          <Breadcrumb items={getBreadcrumbs('patientPrescriptions')} />
        </div>
      </div>

      {/* Header */}
      <div className="bg-white shadow-sm border-b">
        <div className="container mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-2xl font-semibold">My Prescriptions</h1>
              <p className="text-gray-600">Manage your medications and refills</p>
            </div>
            <div className="flex items-center gap-2">
              <Button variant="outline" size="sm">
                <QrCode className="w-4 h-4 mr-2" />
                Show QR Code
              </Button>
              <Button variant="outline" size="sm">
                <RefreshCw className="w-4 h-4 mr-2" />
                Sync
              </Button>
            </div>
          </div>
        </div>
      </div>

      <div className="container mx-auto px-4 py-6">
        {/* Alerts */}
        <div className="space-y-4 mb-6">
          <Alert className="border-red-200 bg-red-50">
            <AlertTriangle className="h-4 w-4" />
            <AlertDescription>
              <strong>Refill Due:</strong> Your Amlodipine prescription needs to be refilled in 5 days.
              <Button size="sm" className="ml-2">
                Order Refill
              </Button>
            </AlertDescription>
          </Alert>
          <Alert className="border-blue-200 bg-blue-50">
            <Bell className="h-4 w-4" />
            <AlertDescription>
              <strong>Medication Reminder:</strong> Don't forget to take your evening Metformin dose.
            </AlertDescription>
          </Alert>
        </div>

        <Tabs defaultValue="active" className="space-y-6">
          <div className="flex items-center justify-between">
            <TabsList>
              <TabsTrigger value="active">Active Prescriptions</TabsTrigger>
              <TabsTrigger value="history">Medication History</TabsTrigger>
              <TabsTrigger value="refills">Refill Management</TabsTrigger>
            </TabsList>

            <div className="flex items-center gap-4">
              <div className="relative">
                <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-4 h-4" />
                <Input
                  placeholder="Search medications..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  className="pl-10 w-64"
                />
              </div>
              <Button variant="outline" size="sm">
                <Filter className="w-4 h-4 mr-2" />
                Filter
              </Button>
            </div>
          </div>

          <TabsContent value="active" className="space-y-4">
            {activePrescriptions.map((prescription) => (
              <Card key={prescription.id} className="hover:shadow-md transition-shadow">
                <CardContent className="p-6">
                  <div className="flex items-start justify-between mb-4">
                    <div className="flex items-start gap-4">
                      <div className="w-12 h-12 bg-purple-100 rounded-full flex items-center justify-center">
                        <Pill className="w-6 h-6 text-purple-600" />
                      </div>
                      <div>
                        <h3 className="font-semibold text-lg">
                          {prescription.medication} {prescription.dosage}
                        </h3>
                        <p className="text-gray-600">{prescription.frequency}</p>
                        <p className="text-sm text-gray-500">
                          Prescribed by {prescription.prescribedBy} on {prescription.prescribedDate}
                        </p>
                      </div>
                    </div>
                    <div className="flex items-center gap-2">
                      <Badge variant={getStatusColor(prescription.status)}>
                        {prescription.status.replace("-", " ")}
                      </Badge>
                    </div>
                  </div>

                  <div className="grid md:grid-cols-2 gap-6 mb-4">
                    <div className="space-y-3">
                      <div>
                        <h4 className="font-medium text-sm mb-1">Instructions</h4>
                        <p className="text-sm text-gray-600">{prescription.instructions}</p>
                      </div>
                      <div>
                        <h4 className="font-medium text-sm mb-1">Duration & Refills</h4>
                        <p className="text-sm text-gray-600">
                          {prescription.duration} • {prescription.refillsLeft} of {prescription.totalRefills} refills
                          left
                        </p>
                      </div>
                      <div>
                        <h4 className="font-medium text-sm mb-1">Pharmacy</h4>
                        <p className="text-sm text-gray-600">{prescription.pharmacy}</p>
                      </div>
                    </div>

                    <div className="space-y-3">
                      <div>
                        <h4 className="font-medium text-sm mb-1">Medication Adherence</h4>
                        <div className="flex items-center gap-2">
                          <Progress value={prescription.adherence} className="flex-1 h-2" />
                          <span className={`text-sm font-medium ${getAdherenceColor(prescription.adherence)}`}>
                            {prescription.adherence}%
                          </span>
                        </div>
                      </div>
                      <div>
                        <h4 className="font-medium text-sm mb-1">Next Refill Due</h4>
                        <p className="text-sm text-gray-600 flex items-center gap-1">
                          <Calendar className="w-4 h-4" />
                          {prescription.nextRefillDate}
                        </p>
                      </div>
                      <div>
                        <h4 className="font-medium text-sm mb-1">Common Side Effects</h4>
                        <div className="flex flex-wrap gap-1">
                          {prescription.sideEffects.map((effect, index) => (
                            <Badge key={index} variant="outline" className="text-xs">
                              {effect}
                            </Badge>
                          ))}
                        </div>
                      </div>
                    </div>
                  </div>

                  <div className="flex items-center gap-2 pt-4 border-t">
                    <Button size="sm">Order Refill</Button>
                    <Button size="sm" variant="outline">
                      <MapPin className="w-4 h-4 mr-2" />
                      Find Pharmacy
                    </Button>
                    <Button size="sm" variant="outline">
                      <Phone className="w-4 h-4 mr-2" />
                      Call Doctor
                    </Button>
                    <Button size="sm" variant="outline">
                      Set Reminder
                    </Button>
                  </div>
                </CardContent>
              </Card>
            ))}
          </TabsContent>

          <TabsContent value="history" className="space-y-4">
            {medicationHistory.map((prescription) => (
              <Card key={prescription.id}>
                <CardContent className="p-6">
                  <div className="flex items-start justify-between mb-4">
                    <div className="flex items-start gap-4">
                      <div className="w-12 h-12 bg-gray-100 rounded-full flex items-center justify-center">
                        <Pill className="w-6 h-6 text-gray-600" />
                      </div>
                      <div>
                        <h3 className="font-semibold text-lg">
                          {prescription.medication} {prescription.dosage}
                        </h3>
                        <p className="text-gray-600">{prescription.frequency}</p>
                        <p className="text-sm text-gray-500">Prescribed by {prescription.prescribedBy}</p>
                      </div>
                    </div>
                    <Badge variant={getStatusColor(prescription.status)}>{prescription.status}</Badge>
                  </div>

                  <div className="grid md:grid-cols-2 gap-4 text-sm">
                    <div>
                      <span className="font-medium">Start Date:</span> {prescription.prescribedDate}
                    </div>
                    <div>
                      <span className="font-medium">End Date:</span> {prescription.endDate}
                    </div>
                    <div className="md:col-span-2">
                      <span className="font-medium">Reason for Discontinuation:</span> {prescription.reason}
                    </div>
                  </div>
                </CardContent>
              </Card>
            ))}
          </TabsContent>

          <TabsContent value="refills" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Clock className="w-5 h-5" />
                  Upcoming Refills
                </CardTitle>
                <CardDescription>Medications that need to be refilled soon</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {upcomingRefills.map((refill, index) => (
                    <div key={index} className="flex items-center justify-between p-4 border rounded-lg">
                      <div>
                        <h3 className="font-semibold">{refill.medication}</h3>
                        <p className="text-sm text-gray-600">{refill.pharmacy}</p>
                        <div className="flex items-center gap-4 mt-1 text-sm text-gray-500">
                          <span className="flex items-center gap-1">
                            <Calendar className="w-4 h-4" />
                            Due: {refill.dueDate}
                          </span>
                          <span className={`font-medium ${refill.daysLeft <= 7 ? "text-red-600" : "text-gray-600"}`}>
                            {refill.daysLeft} days left
                          </span>
                        </div>
                      </div>
                      <div className="flex items-center gap-2">
                        {refill.autoRefill && <Badge variant="outline">Auto-refill enabled</Badge>}
                        <Button size="sm">Order Now</Button>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Auto-Refill Settings</CardTitle>
                <CardDescription>Manage automatic prescription refills</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  <div className="flex items-center justify-between p-4 border rounded-lg">
                    <div>
                      <h3 className="font-semibold">Enable Auto-Refill</h3>
                      <p className="text-sm text-gray-600">Automatically order refills 7 days before they're due</p>
                    </div>
                    <Button variant="outline">Configure</Button>
                  </div>
                  <div className="flex items-center justify-between p-4 border rounded-lg">
                    <div>
                      <h3 className="font-semibold">Refill Notifications</h3>
                      <p className="text-sm text-gray-600">Get notified when refills are ready for pickup</p>
                    </div>
                    <Button variant="outline">Settings</Button>
                  </div>
                </div>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </div>
    </div>
  )
}
