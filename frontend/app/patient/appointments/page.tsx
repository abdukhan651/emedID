"use client"

import { useState } from "react"
import { Card, CardContent } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Input } from "@/components/ui/input"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Calendar, Clock, MapPin, Phone, Plus, Search, Filter, Video, User, AlertCircle } from "lucide-react"
import Link from "next/link"
import { Breadcrumb } from "@/components/ui/breadcrumb"
import { getBreadcrumbs } from "@/lib/breadcrumbs"

export default function AppointmentsPage() {
  const [searchQuery, setSearchQuery] = useState("")
  const [selectedFilter, setSelectedFilter] = useState("all")

  const appointments = [
    {
      id: 1,
      doctor: "Dr. Sarah Johnson",
      specialty: "Cardiology",
      date: "2024-02-15",
      time: "10:00 AM",
      status: "confirmed",
      location: "City General Hospital, Room 205",
      type: "Follow-up",
      duration: "30 minutes",
      isVirtual: false,
      preparation: "Bring previous test results and current medications list",
      notes: "Routine cardiac follow-up after recent stress test",
    },
    {
      id: 2,
      doctor: "Dr. Michael Chen",
      specialty: "General Practice",
      date: "2024-02-20",
      time: "2:30 PM",
      status: "pending",
      location: "Community Health Center",
      type: "Annual Checkup",
      duration: "45 minutes",
      isVirtual: false,
      preparation: "Fasting required (12 hours before appointment)",
      notes: "Annual physical examination and health screening",
    },
    {
      id: 3,
      doctor: "Dr. Emily Rodriguez",
      specialty: "Dermatology",
      date: "2024-02-25",
      time: "11:15 AM",
      status: "confirmed",
      location: "Virtual Consultation",
      type: "Consultation",
      duration: "20 minutes",
      isVirtual: true,
      preparation: "Ensure good lighting for skin examination",
      notes: "Follow-up on skin condition treatment progress",
    },
  ]

  const pastAppointments = [
    {
      id: 4,
      doctor: "Dr. Sarah Johnson",
      specialty: "Cardiology",
      date: "2024-01-15",
      time: "10:00 AM",
      status: "completed",
      location: "City General Hospital",
      type: "Consultation",
      summary: "Blood pressure stable, continue current medication",
      nextSteps: "Follow-up in 3 months",
    },
    {
      id: 5,
      doctor: "Dr. James Wilson",
      specialty: "Orthopedics",
      date: "2024-01-08",
      time: "3:00 PM",
      status: "completed",
      location: "Sports Medicine Clinic",
      type: "Follow-up",
      summary: "Knee recovery progressing well, physical therapy effective",
      nextSteps: "Continue PT for 4 more weeks",
    },
  ]

  const getStatusColor = (status: string) => {
    switch (status) {
      case "confirmed":
        return "default"
      case "pending":
        return "secondary"
      case "cancelled":
        return "destructive"
      case "completed":
        return "outline"
      default:
        return "secondary"
    }
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Breadcrumb */}
      <div className="bg-white/80 backdrop-blur-sm border-b">
        <div className="container mx-auto px-4 py-2">
          <Breadcrumb items={getBreadcrumbs('patientAppointments')} />
        </div>
      </div>

      {/* Header */}
      <div className="bg-white shadow-sm border-b">
        <div className="container mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-2xl font-semibold">My Appointments</h1>
              <p className="text-gray-600">Manage your healthcare appointments</p>
            </div>
            <Link href="/patient/appointments/book">
              <Button>
                <Plus className="w-4 h-4 mr-2" />
                Book Appointment
              </Button>
            </Link>
          </div>
        </div>
      </div>

      <div className="container mx-auto px-4 py-6">
        <Tabs defaultValue="upcoming" className="space-y-6">
          <div className="flex items-center justify-between">
            <TabsList>
              <TabsTrigger value="upcoming">Upcoming</TabsTrigger>
              <TabsTrigger value="past">Past Appointments</TabsTrigger>
            </TabsList>

            <div className="flex items-center gap-4">
              <div className="relative">
                <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-4 h-4" />
                <Input
                  placeholder="Search appointments..."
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

          <TabsContent value="upcoming" className="space-y-4">
            {appointments.map((appointment) => (
              <Card key={appointment.id} className="hover:shadow-md transition-shadow">
                <CardContent className="p-6">
                  <div className="flex items-start justify-between mb-4">
                    <div className="flex items-start gap-4">
                      <div className="w-12 h-12 bg-blue-100 rounded-full flex items-center justify-center">
                        {appointment.isVirtual ? (
                          <Video className="w-6 h-6 text-blue-600" />
                        ) : (
                          <User className="w-6 h-6 text-blue-600" />
                        )}
                      </div>
                      <div>
                        <h3 className="font-semibold text-lg">{appointment.doctor}</h3>
                        <p className="text-gray-600">{appointment.specialty}</p>
                        <div className="flex items-center gap-4 mt-2 text-sm text-gray-500">
                          <span className="flex items-center gap-1">
                            <Calendar className="w-4 h-4" />
                            {appointment.date}
                          </span>
                          <span className="flex items-center gap-1">
                            <Clock className="w-4 h-4" />
                            {appointment.time} ({appointment.duration})
                          </span>
                        </div>
                        <div className="flex items-center gap-1 mt-1 text-sm text-gray-500">
                          <MapPin className="w-4 h-4" />
                          {appointment.location}
                        </div>
                      </div>
                    </div>
                    <div className="flex items-center gap-2">
                      <Badge variant={getStatusColor(appointment.status)}>{appointment.status}</Badge>
                      {appointment.isVirtual && <Badge variant="outline">Virtual</Badge>}
                    </div>
                  </div>

                  <div className="space-y-3">
                    <div>
                      <h4 className="font-medium text-sm mb-1">Appointment Type</h4>
                      <p className="text-sm text-gray-600">{appointment.type}</p>
                    </div>

                    {appointment.preparation && (
                      <div className="p-3 bg-yellow-50 border border-yellow-200 rounded-lg">
                        <div className="flex items-center gap-2 mb-1">
                          <AlertCircle className="w-4 h-4 text-yellow-600" />
                          <span className="font-medium text-yellow-800 text-sm">Preparation Required</span>
                        </div>
                        <p className="text-sm text-yellow-700">{appointment.preparation}</p>
                      </div>
                    )}

                    {appointment.notes && (
                      <div>
                        <h4 className="font-medium text-sm mb-1">Notes</h4>
                        <p className="text-sm text-gray-600">{appointment.notes}</p>
                      </div>
                    )}
                  </div>

                  <div className="flex items-center gap-2 mt-4 pt-4 border-t">
                    {appointment.isVirtual ? (
                      <Button size="sm">
                        <Video className="w-4 h-4 mr-2" />
                        Join Video Call
                      </Button>
                    ) : (
                      <Button size="sm" variant="outline">
                        <MapPin className="w-4 h-4 mr-2" />
                        Get Directions
                      </Button>
                    )}
                    <Button size="sm" variant="outline">
                      <Phone className="w-4 h-4 mr-2" />
                      Call Office
                    </Button>
                    <Button size="sm" variant="outline">
                      Reschedule
                    </Button>
                    <Button size="sm" variant="outline">
                      Cancel
                    </Button>
                  </div>
                </CardContent>
              </Card>
            ))}
          </TabsContent>

          <TabsContent value="past" className="space-y-4">
            {pastAppointments.map((appointment) => (
              <Card key={appointment.id}>
                <CardContent className="p-6">
                  <div className="flex items-start justify-between mb-4">
                    <div className="flex items-start gap-4">
                      <div className="w-12 h-12 bg-gray-100 rounded-full flex items-center justify-center">
                        <User className="w-6 h-6 text-gray-600" />
                      </div>
                      <div>
                        <h3 className="font-semibold text-lg">{appointment.doctor}</h3>
                        <p className="text-gray-600">{appointment.specialty}</p>
                        <div className="flex items-center gap-4 mt-2 text-sm text-gray-500">
                          <span className="flex items-center gap-1">
                            <Calendar className="w-4 h-4" />
                            {appointment.date}
                          </span>
                          <span className="flex items-center gap-1">
                            <Clock className="w-4 h-4" />
                            {appointment.time}
                          </span>
                        </div>
                        <div className="flex items-center gap-1 mt-1 text-sm text-gray-500">
                          <MapPin className="w-4 h-4" />
                          {appointment.location}
                        </div>
                      </div>
                    </div>
                    <Badge variant={getStatusColor(appointment.status)}>{appointment.status}</Badge>
                  </div>

                  <div className="space-y-3">
                    <div>
                      <h4 className="font-medium text-sm mb-1">Summary</h4>
                      <p className="text-sm text-gray-600">{appointment.summary}</p>
                    </div>
                    <div>
                      <h4 className="font-medium text-sm mb-1">Next Steps</h4>
                      <p className="text-sm text-gray-600">{appointment.nextSteps}</p>
                    </div>
                  </div>

                  <div className="flex items-center gap-2 mt-4 pt-4 border-t">
                    <Button size="sm" variant="outline">
                      View Full Report
                    </Button>
                    <Button size="sm" variant="outline">
                      Book Follow-up
                    </Button>
                  </div>
                </CardContent>
              </Card>
            ))}
          </TabsContent>
        </Tabs>
      </div>
    </div>
  )
}
