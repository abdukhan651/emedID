"use client"

import { useState } from "react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Textarea } from "@/components/ui/textarea"
import { Switch } from "@/components/ui/switch"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Alert, AlertDescription } from "@/components/ui/alert"
import { Breadcrumb } from "@/components/ui/breadcrumb"
import {
  Shield,
  Phone,
  Heart,
  AlertTriangle,
  User,
  Plus,
  Edit,
  Trash2,
  Download,
  QrCode,
  ArrowLeft,
  Save,
  CheckCircle,
  Info,
  Stethoscope,
  Pill,
  TrendingUp,
  TrendingDown,
  Minus,
} from "lucide-react"
import Link from "next/link"
import { getBreadcrumbs } from "@/lib/breadcrumbs"

export default function EmergencyPlanPage() {
  const [isEditing, setIsEditing] = useState(false)
  const [showQR, setShowQR] = useState(false)

  const emergencyContacts = [
    {
      id: 1,
      name: "Dr. Sarah Johnson",
      relationship: "Primary Care Physician",
      phone: "+251 911 123 456",
      email: "dr.johnson@cityhospital.et",
      isEmergency: true,
    },
    {
      id: 2,
      name: "Alemayehu Bekele",
      relationship: "Spouse",
      phone: "+251 922 234 567",
      email: "alemu.bekele@email.com",
      isEmergency: true,
    },
    {
      id: 3,
      name: "Dr. Michael Chen",
      relationship: "Cardiologist",
      phone: "+251 933 345 678",
      email: "dr.chen@cardiology.et",
      isEmergency: false,
    },
  ]

  const medicalConditions = [
    {
      id: 1,
      condition: "Type 2 Diabetes",
      severity: "moderate",
      medications: ["Metformin 500mg", "Glimepiride 1mg"],
      notes: "Monitor blood sugar daily. Take medications with meals.",
    },
    {
      id: 2,
      condition: "Hypertension",
      severity: "mild",
      medications: ["Amlodipine 5mg"],
      notes: "Check blood pressure weekly. Low sodium diet recommended.",
    },
    {
      id: 3,
      condition: "Asthma",
      severity: "mild",
      medications: ["Albuterol inhaler"],
      notes: "Use inhaler as needed. Avoid triggers like dust and smoke.",
    },
  ]

  const allergies = [
    { id: 1, allergen: "Penicillin", reaction: "Rash, difficulty breathing", severity: "severe" },
    { id: 2, allergen: "Peanuts", reaction: "Swelling, hives", severity: "moderate" },
    { id: 3, allergen: "Latex", reaction: "Skin irritation", severity: "mild" },
  ]

  const emergencyPreferences = {
    preferredHospital: "City General Hospital",
    preferredLanguage: "Amharic",
    bloodType: "O+",
    organDonor: true,
    dnrOrder: false,
    advanceDirective: true,
  }

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case "severe":
        return "destructive"
      case "moderate":
        return "secondary"
      case "mild":
        return "default"
      default:
        return "outline"
    }
  }

  const getSeverityIcon = (severity: string) => {
    switch (severity) {
      case "severe":
        return <AlertTriangle className="w-4 h-4 text-red-600" />
      case "moderate":
        return <TrendingDown className="w-4 h-4 text-yellow-600" />
      case "mild":
        return <CheckCircle className="w-4 h-4 text-green-600" />
      default:
        return <Info className="w-4 h-4 text-gray-600" />
    }
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Breadcrumb */}
      <div className="bg-white/80 backdrop-blur-sm border-b">
        <div className="container mx-auto px-4 py-2">
          <Breadcrumb items={getBreadcrumbs('patientEmergencyPlan')} />
        </div>
      </div>

      {/* Header */}
      <div className="bg-white shadow-sm border-b">
        <div className="container mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <Link href="/patient/dashboard">
                <Button variant="ghost" size="sm">
                  <ArrowLeft className="w-4 h-4 mr-2" />
                  Back to Dashboard
                </Button>
              </Link>
              <div>
                <h1 className="text-2xl font-semibold">Emergency Plan</h1>
                <p className="text-gray-600">Manage your emergency information and contacts</p>
              </div>
            </div>
            <div className="flex items-center gap-2">
              <Button variant="outline" size="sm" onClick={() => setShowQR(!showQR)}>
                <QrCode className="w-4 h-4 mr-2" />
                {showQR ? "Hide QR" : "Show QR"}
              </Button>
              <Button variant="outline" size="sm">
                <Download className="w-4 h-4 mr-2" />
                Export Plan
              </Button>
              <Button onClick={() => setIsEditing(!isEditing)}>
                {isEditing ? (
                  <>
                    <Save className="w-4 h-4 mr-2" />
                    Save Changes
                  </>
                ) : (
                  <>
                    <Edit className="w-4 h-4 mr-2" />
                    Edit Plan
                  </>
                )}
              </Button>
            </div>
          </div>
        </div>
      </div>

      <div className="container mx-auto px-4 py-6">
        <Tabs defaultValue="overview" className="space-y-6">
          <TabsList className="grid w-full grid-cols-4">
            <TabsTrigger value="overview">Overview</TabsTrigger>
            <TabsTrigger value="contacts">Emergency Contacts</TabsTrigger>
            <TabsTrigger value="medical">Medical Info</TabsTrigger>
            <TabsTrigger value="preferences">Preferences</TabsTrigger>
          </TabsList>

          <TabsContent value="overview" className="space-y-6">
            {/* Emergency Alert */}
            <Alert className="border-red-200 bg-red-50">
              <AlertTriangle className="h-4 w-4 text-red-600" />
              <AlertDescription className="text-red-800">
                <strong>Emergency Information:</strong> This information is accessible to emergency personnel 
                when needed. Keep it updated and accurate.
              </AlertDescription>
            </Alert>

            {/* Quick Summary */}
            <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-4">
              <Card>
                <CardContent className="p-4">
                  <div className="flex items-center gap-2 mb-2">
                    <Phone className="w-5 h-5 text-blue-600" />
                    <h3 className="font-semibold">Emergency Contacts</h3>
                  </div>
                  <p className="text-2xl font-bold text-blue-600">
                    {emergencyContacts.filter(c => c.isEmergency).length}
                  </p>
                  <p className="text-sm text-gray-600">Primary contacts</p>
                </CardContent>
              </Card>

              <Card>
                <CardContent className="p-4">
                  <div className="flex items-center gap-2 mb-2">
                    <Stethoscope className="w-5 h-5 text-green-600" />
                    <h3 className="font-semibold">Medical Conditions</h3>
                  </div>
                  <p className="text-2xl font-bold text-green-600">{medicalConditions.length}</p>
                  <p className="text-sm text-gray-600">Active conditions</p>
                </CardContent>
              </Card>

              <Card>
                <CardContent className="p-4">
                  <div className="flex items-center gap-2 mb-2">
                    <AlertTriangle className="w-5 h-5 text-red-600" />
                    <h3 className="font-semibold">Allergies</h3>
                  </div>
                  <p className="text-2xl font-bold text-red-600">{allergies.length}</p>
                  <p className="text-sm text-gray-600">Known allergies</p>
                </CardContent>
              </Card>

              <Card>
                <CardContent className="p-4">
                  <div className="flex items-center gap-2 mb-2">
                    <Heart className="w-5 h-5 text-purple-600" />
                    <h3 className="font-semibold">Blood Type</h3>
                  </div>
                  <p className="text-2xl font-bold text-purple-600">{emergencyPreferences.bloodType}</p>
                  <p className="text-sm text-gray-600">Blood group</p>
                </CardContent>
              </Card>
            </div>

            {/* Recent Updates */}
            <Card>
              <CardHeader>
                <CardTitle>Recent Updates</CardTitle>
                <CardDescription>Latest changes to your emergency plan</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  <div className="flex items-center gap-3 p-3 bg-green-50 rounded-lg">
                    <CheckCircle className="w-5 h-5 text-green-600" />
                    <div>
                      <p className="font-medium">Emergency plan updated</p>
                      <p className="text-sm text-gray-600">2 days ago</p>
                    </div>
                  </div>
                  <div className="flex items-center gap-3 p-3 bg-blue-50 rounded-lg">
                    <User className="w-5 h-5 text-blue-600" />
                    <div>
                      <p className="font-medium">New emergency contact added</p>
                      <p className="text-sm text-gray-600">1 week ago</p>
                    </div>
                  </div>
                  <div className="flex items-center gap-3 p-3 bg-yellow-50 rounded-lg">
                    <Pill className="w-5 h-5 text-yellow-600" />
                    <div>
                      <p className="font-medium">Medication list updated</p>
                      <p className="text-sm text-gray-600">2 weeks ago</p>
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="contacts" className="space-y-6">
            <div className="flex items-center justify-between">
              <h2 className="text-xl font-semibold">Emergency Contacts</h2>
              <Button size="sm">
                <Plus className="w-4 h-4 mr-2" />
                Add Contact
              </Button>
            </div>

            <div className="space-y-4">
              {emergencyContacts.map((contact) => (
                <Card key={contact.id}>
                  <CardContent className="p-6">
                    <div className="flex items-start justify-between">
                      <div className="flex items-start gap-4">
                        <div className="w-12 h-12 bg-blue-100 rounded-full flex items-center justify-center">
                          <User className="w-6 h-6 text-blue-600" />
                        </div>
                        <div>
                          <div className="flex items-center gap-2 mb-1">
                            <h3 className="font-semibold text-lg">{contact.name}</h3>
                            {contact.isEmergency && (
                              <Badge variant="destructive" className="text-xs">
                                Emergency
                              </Badge>
                            )}
                          </div>
                          <p className="text-gray-600 mb-2">{contact.relationship}</p>
                          <div className="space-y-1 text-sm">
                            <p className="flex items-center gap-2">
                              <Phone className="w-4 h-4" />
                              {contact.phone}
                            </p>
                            <p className="flex items-center gap-2">
                              <User className="w-4 h-4" />
                              {contact.email}
                            </p>
                          </div>
                        </div>
                      </div>
                      <div className="flex items-center gap-2">
                        <Button variant="ghost" size="sm">
                          <Edit className="w-4 h-4" />
                        </Button>
                        <Button variant="ghost" size="sm">
                          <Trash2 className="w-4 h-4" />
                        </Button>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          </TabsContent>

          <TabsContent value="medical" className="space-y-6">
            {/* Medical Conditions */}
            <div>
              <div className="flex items-center justify-between mb-4">
                <h2 className="text-xl font-semibold">Medical Conditions</h2>
                <Button size="sm">
                  <Plus className="w-4 h-4 mr-2" />
                  Add Condition
                </Button>
              </div>

              <div className="space-y-4">
                {medicalConditions.map((condition) => (
                  <Card key={condition.id}>
                    <CardContent className="p-6">
                      <div className="flex items-start justify-between mb-4">
                        <div className="flex items-center gap-3">
                          <div className="w-10 h-10 bg-red-100 rounded-full flex items-center justify-center">
                            <Stethoscope className="w-5 h-5 text-red-600" />
                          </div>
                          <div>
                            <div className="flex items-center gap-2 mb-1">
                              <h3 className="font-semibold">{condition.condition}</h3>
                              <Badge variant={getSeverityColor(condition.severity)}>
                                {getSeverityIcon(condition.severity)}
                                {condition.severity}
                              </Badge>
                            </div>
                            <p className="text-sm text-gray-600">{condition.notes}</p>
                          </div>
                        </div>
                        <div className="flex items-center gap-2">
                          <Button variant="ghost" size="sm">
                            <Edit className="w-4 h-4" />
                          </Button>
                          <Button variant="ghost" size="sm">
                            <Trash2 className="w-4 h-4" />
                          </Button>
                        </div>
                      </div>

                      <div className="space-y-2">
                        <h4 className="font-medium text-sm">Medications:</h4>
                        <div className="flex flex-wrap gap-2">
                          {condition.medications.map((med, index) => (
                            <Badge key={index} variant="outline" className="text-xs">
                              <Pill className="w-3 h-3 mr-1" />
                              {med}
                            </Badge>
                          ))}
                        </div>
                      </div>
                    </CardContent>
                  </Card>
                ))}
              </div>
            </div>

            {/* Allergies */}
            <div>
              <div className="flex items-center justify-between mb-4">
                <h2 className="text-xl font-semibold">Allergies</h2>
                <Button size="sm">
                  <Plus className="w-4 h-4 mr-2" />
                  Add Allergy
                </Button>
              </div>

              <div className="space-y-4">
                {allergies.map((allergy) => (
                  <Card key={allergy.id}>
                    <CardContent className="p-4">
                      <div className="flex items-center justify-between">
                        <div className="flex items-center gap-3">
                          <div className="w-10 h-10 bg-yellow-100 rounded-full flex items-center justify-center">
                            <AlertTriangle className="w-5 h-5 text-yellow-600" />
                          </div>
                          <div>
                            <div className="flex items-center gap-2 mb-1">
                              <h3 className="font-semibold">{allergy.allergen}</h3>
                              <Badge variant={getSeverityColor(allergy.severity)}>
                                {allergy.severity}
                              </Badge>
                            </div>
                            <p className="text-sm text-gray-600">{allergy.reaction}</p>
                          </div>
                        </div>
                        <div className="flex items-center gap-2">
                          <Button variant="ghost" size="sm">
                            <Edit className="w-4 h-4" />
                          </Button>
                          <Button variant="ghost" size="sm">
                            <Trash2 className="w-4 h-4" />
                          </Button>
                        </div>
                      </div>
                    </CardContent>
                  </Card>
                ))}
              </div>
            </div>
          </TabsContent>

          <TabsContent value="preferences" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle>Emergency Preferences</CardTitle>
                <CardDescription>Configure your emergency care preferences</CardDescription>
              </CardHeader>
              <CardContent className="space-y-6">
                <div className="grid md:grid-cols-2 gap-6">
                  <div className="space-y-4">
                    <div>
                      <Label htmlFor="hospital">Preferred Hospital</Label>
                      <Input
                        id="hospital"
                        value={emergencyPreferences.preferredHospital}
                        disabled={!isEditing}
                      />
                    </div>
                    <div>
                      <Label htmlFor="language">Preferred Language</Label>
                      <Input
                        id="language"
                        value={emergencyPreferences.preferredLanguage}
                        disabled={!isEditing}
                      />
                    </div>
                    <div>
                      <Label htmlFor="bloodType">Blood Type</Label>
                      <Input
                        id="bloodType"
                        value={emergencyPreferences.bloodType}
                        disabled={!isEditing}
                      />
                    </div>
                  </div>

                  <div className="space-y-4">
                    <div className="flex items-center justify-between">
                      <div>
                        <Label>Organ Donor</Label>
                        <p className="text-sm text-gray-600">Allow organ donation after death</p>
                      </div>
                      <Switch checked={emergencyPreferences.organDonor} disabled={!isEditing} />
                    </div>
                    <div className="flex items-center justify-between">
                      <div>
                        <Label>Do Not Resuscitate (DNR)</Label>
                        <p className="text-sm text-gray-600">Do not attempt CPR if heart stops</p>
                      </div>
                      <Switch checked={emergencyPreferences.dnrOrder} disabled={!isEditing} />
                    </div>
                    <div className="flex items-center justify-between">
                      <div>
                        <Label>Advance Directive</Label>
                        <p className="text-sm text-gray-600">Living will and healthcare proxy</p>
                      </div>
                      <Switch checked={emergencyPreferences.advanceDirective} disabled={!isEditing} />
                    </div>
                  </div>
                </div>

                <div>
                  <Label>Additional Notes</Label>
                  <Textarea
                    placeholder="Any additional emergency information..."
                    className="mt-2"
                    disabled={!isEditing}
                  />
                </div>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </div>
    </div>
  )
} 