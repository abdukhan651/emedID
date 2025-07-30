"use client"

import { useState } from "react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import {
  Heart,
  Calendar,
  FileText,
  Shield,
  Bot,
  QrCode,
  Activity,
  AlertTriangle,
  CheckCircle,
  WifiOff,
} from "lucide-react"

export default function PatientDashboard() {
  const [isOffline, setIsOffline] = useState(false)

  const healthSummary = {
    bloodPressure: "120/80",
    heartRate: "72 bpm",
    weight: "70 kg",
    lastCheckup: "2024-01-15",
  }

  const upcomingAppointments = [
    {
      id: 1,
      doctor: "Dr. Sarah Johnson",
      specialty: "Cardiology",
      date: "2024-02-15",
      time: "10:00 AM",
      status: "confirmed",
    },
    {
      id: 2,
      doctor: "Dr. Michael Chen",
      specialty: "General Practice",
      date: "2024-02-20",
      time: "2:30 PM",
      status: "pending",
    },
  ]

  const recentVisits = [
    {
      id: 1,
      date: "2024-01-15",
      doctor: "Dr. Sarah Johnson",
      diagnosis: "Routine Checkup",
      status: "completed",
    },
    {
      id: 2,
      date: "2024-01-10",
      doctor: "Dr. Michael Chen",
      diagnosis: "Flu Symptoms",
      status: "completed",
    },
  ]

  const immunizations = [
    { name: "COVID-19", status: "up-to-date", nextDue: "2024-12-01" },
    { name: "Influenza", status: "due", nextDue: "2024-03-01" },
    { name: "Tetanus", status: "up-to-date", nextDue: "2025-01-15" },
  ]

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white shadow-sm border-b">
        <div className="container mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <div className="w-10 h-10 bg-blue-600 rounded-full flex items-center justify-center">
                <Heart className="w-5 h-5 text-white" />
              </div>
              <div>
                <h1 className="text-xl font-semibold">Patient Dashboard</h1>
                <p className="text-sm text-gray-600">Welcome back, John Doe</p>
              </div>
            </div>
            <div className="flex items-center gap-2">
              {isOffline && (
                <Badge variant="destructive" className="flex items-center gap-1">
                  <WifiOff className="w-3 h-3" />
                  Offline Mode
                </Badge>
              )}
              <Button variant="outline" size="sm">
                <QrCode className="w-4 h-4 mr-2" />
                Emergency QR
              </Button>
            </div>
          </div>
        </div>
      </div>

      <div className="container mx-auto px-4 py-6">
        <Tabs defaultValue="overview" className="space-y-6">
          <TabsList className="grid w-full grid-cols-6">
            <TabsTrigger value="overview">Overview</TabsTrigger>
            <TabsTrigger value="records">Records</TabsTrigger>
            <TabsTrigger value="consent">Consent</TabsTrigger>
            <TabsTrigger value="symptoms">AI Checker</TabsTrigger>
            <TabsTrigger value="emergency">Emergency</TabsTrigger>
            <TabsTrigger value="settings">Settings</TabsTrigger>
          </TabsList>

          <TabsContent value="overview" className="space-y-6">
            {/* Health Summary */}
            <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
              <Card>
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm font-medium">Blood Pressure</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold text-green-600">{healthSummary.bloodPressure}</div>
                  <p className="text-xs text-gray-600">Normal range</p>
                </CardContent>
              </Card>

              <Card>
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm font-medium">Heart Rate</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold text-blue-600">{healthSummary.heartRate}</div>
                  <p className="text-xs text-gray-600">Resting rate</p>
                </CardContent>
              </Card>

              <Card>
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm font-medium">Weight</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold">{healthSummary.weight}</div>
                  <p className="text-xs text-gray-600">Last updated</p>
                </CardContent>
              </Card>

              <Card>
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm font-medium">Last Checkup</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold">{healthSummary.lastCheckup}</div>
                  <p className="text-xs text-gray-600">2 weeks ago</p>
                </CardContent>
              </Card>
            </div>

            {/* Upcoming Appointments */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Calendar className="w-5 h-5" />
                  Upcoming Appointments
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {upcomingAppointments.map((appointment) => (
                    <div key={appointment.id} className="flex items-center justify-between p-4 border rounded-lg">
                      <div>
                        <h4 className="font-medium">{appointment.doctor}</h4>
                        <p className="text-sm text-gray-600">{appointment.specialty}</p>
                        <p className="text-sm text-gray-500">
                          {appointment.date} at {appointment.time}
                        </p>
                      </div>
                      <Badge variant={appointment.status === "confirmed" ? "default" : "secondary"}>
                        {appointment.status}
                      </Badge>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>

            {/* Immunization Status */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Shield className="w-5 h-5" />
                  Immunization Status
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {immunizations.map((vaccine, index) => (
                    <div key={index} className="flex items-center justify-between">
                      <div>
                        <h4 className="font-medium">{vaccine.name}</h4>
                        <p className="text-sm text-gray-600">Next due: {vaccine.nextDue}</p>
                      </div>
                      <Badge variant={vaccine.status === "up-to-date" ? "default" : "destructive"}>
                        {vaccine.status === "up-to-date" ? (
                          <CheckCircle className="w-3 h-3 mr-1" />
                        ) : (
                          <AlertTriangle className="w-3 h-3 mr-1" />
                        )}
                        {vaccine.status}
                      </Badge>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="records" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <FileText className="w-5 h-5" />
                  Medical Records
                </CardTitle>
                <CardDescription>Chronological view of your medical history</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {recentVisits.map((visit) => (
                    <div key={visit.id} className="border rounded-lg p-4">
                      <div className="flex items-center justify-between mb-2">
                        <h4 className="font-medium">{visit.diagnosis}</h4>
                        <Badge variant="outline">{visit.status}</Badge>
                      </div>
                      <p className="text-sm text-gray-600">Dr. {visit.doctor}</p>
                      <p className="text-sm text-gray-500">{visit.date}</p>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="symptoms" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Bot className="w-5 h-5" />
                  AI Symptom Checker
                </CardTitle>
                <CardDescription>Describe your symptoms for AI-powered health insights</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="text-center py-8">
                  <Bot className="w-16 h-16 text-blue-600 mx-auto mb-4" />
                  <h3 className="text-lg font-semibold mb-2">AI Health Assistant</h3>
                  <p className="text-gray-600 mb-6">Get preliminary health insights based on your symptoms</p>
                  <Button>Start Symptom Check</Button>
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="emergency" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2 text-red-600">
                  <AlertTriangle className="w-5 h-5" />
                  Emergency Access
                </CardTitle>
                <CardDescription>Generate emergency access codes for critical care situations</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="grid md:grid-cols-2 gap-4">
                  <Button variant="destructive" className="h-20">
                    <QrCode className="w-6 h-6 mr-2" />
                    Generate Emergency QR
                  </Button>
                  <Button variant="outline" className="h-20 bg-transparent">
                    <Activity className="w-6 h-6 mr-2" />
                    Biometric Fallback
                  </Button>
                </div>
                <div className="text-sm text-gray-600 p-4 bg-yellow-50 rounded-lg">
                  <AlertTriangle className="w-4 h-4 inline mr-2" />
                  Emergency access allows healthcare providers to view critical medical information during emergencies.
                </div>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </div>
    </div>
  )
}
