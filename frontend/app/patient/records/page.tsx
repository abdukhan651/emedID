"use client"

import { useState } from "react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Input } from "@/components/ui/input"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Alert, AlertDescription } from "@/components/ui/alert"
import { Breadcrumb } from "@/components/ui/breadcrumb"
import {
  FileText,
  Download,
  Search,
  Filter,
  Calendar,
  User,
  Heart,
  TestTube,
  Pill,
  Shield,
  Eye,
  Share,
  Lock,
  AlertTriangle,
} from "lucide-react"
import { getBreadcrumbs } from "@/lib/breadcrumbs"

export default function MedicalRecordsPage() {
  const [searchQuery, setSearchQuery] = useState("")
  const [selectedRecord, setSelectedRecord] = useState<any>(null)

  const medicalHistory = [
    {
      id: 1,
      date: "2024-01-15",
      type: "consultation",
      title: "Cardiology Consultation",
      doctor: "Dr. Sarah Johnson",
      hospital: "City General Hospital",
      diagnosis: "Hypertension - Well Controlled",
      treatment: "Continue current medication regimen",
      notes: "Blood pressure stable at 120/80. Patient reports no side effects from current medications.",
      medications: ["Lisinopril 10mg daily", "Amlodipine 5mg daily"],
      vitals: {
        bloodPressure: "120/80",
        heartRate: "72 bpm",
        weight: "70 kg",
        temperature: "36.5°C",
      },
      followUp: "3 months",
      status: "completed",
    },
    {
      id: 2,
      date: "2024-01-10",
      type: "test",
      title: "Blood Test Results",
      doctor: "Dr. Michael Chen",
      hospital: "Community Health Center",
      testType: "Complete Blood Count + Lipid Panel",
      results: {
        hemoglobin: "14.2 g/dL (Normal)",
        whiteBloodCells: "6,800/μL (Normal)",
        platelets: "280,000/μL (Normal)",
        cholesterol: "185 mg/dL (Normal)",
        hdl: "55 mg/dL (Good)",
        ldl: "110 mg/dL (Normal)",
        triglycerides: "120 mg/dL (Normal)",
      },
      status: "reviewed",
    },
    {
      id: 3,
      date: "2024-01-05",
      type: "prescription",
      title: "Prescription Renewal",
      doctor: "Dr. Sarah Johnson",
      hospital: "City General Hospital",
      medications: [
        {
          name: "Lisinopril",
          dosage: "10mg",
          frequency: "Once daily",
          duration: "90 days",
          refills: 2,
        },
        {
          name: "Amlodipine",
          dosage: "5mg",
          frequency: "Once daily",
          duration: "90 days",
          refills: 2,
        },
      ],
      status: "active",
    },
  ]

  const allergies = [
    { name: "Penicillin", severity: "Severe", reaction: "Anaphylaxis", dateDiscovered: "2010-03-15" },
    { name: "Shellfish", severity: "Moderate", reaction: "Hives, swelling", dateDiscovered: "2015-07-22" },
  ]

  const chronicConditions = [
    {
      condition: "Hypertension",
      diagnosedDate: "2020-05-15",
      status: "Well Controlled",
      lastReview: "2024-01-15",
      managingDoctor: "Dr. Sarah Johnson",
    },
    {
      condition: "Type 2 Diabetes",
      diagnosedDate: "2021-08-10",
      status: "Controlled",
      lastReview: "2024-01-10",
      managingDoctor: "Dr. Michael Chen",
    },
  ]

  const immunizations = [
    { vaccine: "COVID-19", date: "2023-10-15", nextDue: "2024-10-15", status: "up-to-date" },
    { vaccine: "Influenza", date: "2023-09-20", nextDue: "2024-09-20", status: "due-soon" },
    { vaccine: "Tetanus", date: "2022-03-10", nextDue: "2032-03-10", status: "up-to-date" },
    { vaccine: "Hepatitis B", date: "2020-01-15", nextDue: "N/A", status: "complete" },
  ]

  const getRecordIcon = (type: string) => {
    switch (type) {
      case "consultation":
        return <User className="w-5 h-5 text-blue-600" />
      case "test":
        return <TestTube className="w-5 h-5 text-green-600" />
      case "prescription":
        return <Pill className="w-5 h-5 text-purple-600" />
      default:
        return <FileText className="w-5 h-5 text-gray-600" />
    }
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case "completed":
        return "default"
      case "active":
        return "secondary"
      case "reviewed":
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
          <Breadcrumb items={getBreadcrumbs('patientRecords')} />
        </div>
      </div>

      {/* Header */}
      <div className="bg-white shadow-sm border-b">
        <div className="container mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-2xl font-semibold">Medical Records</h1>
              <p className="text-gray-600">Your complete health history and documents</p>
            </div>
            <div className="flex items-center gap-2">
              <Button variant="outline" size="sm">
                <Share className="w-4 h-4 mr-2" />
                Share Records
              </Button>
              <Button variant="outline" size="sm">
                <Download className="w-4 h-4 mr-2" />
                Export PDF
              </Button>
            </div>
          </div>
        </div>
      </div>

      <div className="container mx-auto px-4 py-6">
        <Tabs defaultValue="history" className="space-y-6">
          <TabsList className="grid w-full grid-cols-5">
            <TabsTrigger value="history">Medical History</TabsTrigger>
            <TabsTrigger value="conditions">Conditions</TabsTrigger>
            <TabsTrigger value="allergies">Allergies</TabsTrigger>
            <TabsTrigger value="immunizations">Immunizations</TabsTrigger>
            <TabsTrigger value="privacy">Privacy</TabsTrigger>
          </TabsList>

          <TabsContent value="history" className="space-y-6">
            <div className="flex items-center gap-4">
              <div className="relative flex-1">
                <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-4 h-4" />
                <Input
                  placeholder="Search medical records..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  className="pl-10"
                />
              </div>
              <Button variant="outline" size="sm">
                <Filter className="w-4 h-4 mr-2" />
                Filter
              </Button>
            </div>

            <div className="space-y-4">
              {medicalHistory.map((record) => (
                <Card key={record.id} className="hover:shadow-md transition-shadow">
                  <CardContent className="p-6">
                    <div className="flex items-start justify-between mb-4">
                      <div className="flex items-start gap-4">
                        <div className="w-12 h-12 bg-gray-100 rounded-full flex items-center justify-center">
                          {getRecordIcon(record.type)}
                        </div>
                        <div>
                          <h3 className="font-semibold text-lg">{record.title}</h3>
                          <p className="text-gray-600">
                            {record.doctor} • {record.hospital}
                          </p>
                          <div className="flex items-center gap-2 mt-1 text-sm text-gray-500">
                            <Calendar className="w-4 h-4" />
                            {record.date}
                          </div>
                        </div>
                      </div>
                      <div className="flex items-center gap-2">
                        <Badge variant={getStatusColor(record.status)}>{record.status}</Badge>
                        <Button variant="ghost" size="sm">
                          <Eye className="w-4 h-4" />
                        </Button>
                      </div>
                    </div>

                    {record.type === "consultation" && (
                      <div className="space-y-3">
                        <div>
                          <h4 className="font-medium text-sm mb-1">Diagnosis</h4>
                          <p className="text-sm text-gray-600">{record.diagnosis}</p>
                        </div>
                        <div>
                          <h4 className="font-medium text-sm mb-1">Treatment</h4>
                          <p className="text-sm text-gray-600">{record.treatment}</p>
                        </div>
                        {record.vitals && (
                          <div>
                            <h4 className="font-medium text-sm mb-2">Vital Signs</h4>
                            <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
                              <div>
                                <span className="text-gray-500">BP:</span> {record.vitals.bloodPressure}
                              </div>
                              <div>
                                <span className="text-gray-500">HR:</span> {record.vitals.heartRate}
                              </div>
                              <div>
                                <span className="text-gray-500">Weight:</span> {record.vitals.weight}
                              </div>
                              <div>
                                <span className="text-gray-500">Temp:</span> {record.vitals.temperature}
                              </div>
                            </div>
                          </div>
                        )}
                        {record.medications && (
                          <div>
                            <h4 className="font-medium text-sm mb-2">Medications</h4>
                            <div className="flex flex-wrap gap-2">
                              {record.medications.map((med, index) => (
                                <Badge key={index} variant="outline">
                                  {med}
                                </Badge>
                              ))}
                            </div>
                          </div>
                        )}
                      </div>
                    )}

                    {record.type === "test" && record.results && (
                      <div>
                        <h4 className="font-medium text-sm mb-2">Test Results</h4>
                        <div className="grid md:grid-cols-2 gap-4 text-sm">
                          {Object.entries(record.results).map(([key, value]) => (
                            <div key={key} className="flex justify-between">
                              <span className="text-gray-600 capitalize">{key.replace(/([A-Z])/g, " $1")}:</span>
                              <span className="font-medium">{value}</span>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}

                    {record.type === "prescription" && record.medications && (
                      <div>
                        <h4 className="font-medium text-sm mb-2">Prescribed Medications</h4>
                        <div className="space-y-2">
                          {record.medications.map((med: any, index: number) => (
                            <div key={index} className="p-3 border rounded-lg">
                              <div className="flex justify-between items-start">
                                <div>
                                  <h5 className="font-medium">
                                    {med.name} {med.dosage}
                                  </h5>
                                  <p className="text-sm text-gray-600">{med.frequency}</p>
                                </div>
                                <div className="text-right text-sm">
                                  <p className="text-gray-500">{med.duration}</p>
                                  <p className="text-gray-500">{med.refills} refills left</p>
                                </div>
                              </div>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}

                    <div className="flex items-center gap-2 mt-4 pt-4 border-t">
                      <Button size="sm" variant="outline">
                        <Download className="w-4 h-4 mr-2" />
                        Download
                      </Button>
                      <Button size="sm" variant="outline">
                        <Share className="w-4 h-4 mr-2" />
                        Share
                      </Button>
                      {record.followUp && (
                        <Badge variant="outline" className="ml-auto">
                          Follow-up: {record.followUp}
                        </Badge>
                      )}
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          </TabsContent>

          <TabsContent value="conditions" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Heart className="w-5 h-5" />
                  Chronic Conditions
                </CardTitle>
                <CardDescription>Long-term health conditions requiring ongoing management</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {chronicConditions.map((condition, index) => (
                    <div key={index} className="p-4 border rounded-lg">
                      <div className="flex items-start justify-between mb-2">
                        <h3 className="font-semibold text-lg">{condition.condition}</h3>
                        <Badge variant={condition.status === "Well Controlled" ? "default" : "secondary"}>
                          {condition.status}
                        </Badge>
                      </div>
                      <div className="grid md:grid-cols-3 gap-4 text-sm text-gray-600">
                        <div>
                          <span className="font-medium">Diagnosed:</span> {condition.diagnosedDate}
                        </div>
                        <div>
                          <span className="font-medium">Last Review:</span> {condition.lastReview}
                        </div>
                        <div>
                          <span className="font-medium">Managing Doctor:</span> {condition.managingDoctor}
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="allergies" className="space-y-6">
            <Alert className="border-red-200 bg-red-50">
              <AlertTriangle className="h-4 w-4" />
              <AlertDescription>
                <strong>Important:</strong> Always inform healthcare providers about your allergies before any treatment
                or medication.
              </AlertDescription>
            </Alert>

            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Shield className="w-5 h-5" />
                  Known Allergies
                </CardTitle>
                <CardDescription>Documented allergic reactions and sensitivities</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {allergies.map((allergy, index) => (
                    <div key={index} className="p-4 border-2 border-red-200 rounded-lg bg-red-50">
                      <div className="flex items-start justify-between mb-2">
                        <h3 className="font-semibold text-lg text-red-900">{allergy.name}</h3>
                        <Badge variant="destructive">{allergy.severity}</Badge>
                      </div>
                      <div className="space-y-1 text-sm">
                        <p>
                          <span className="font-medium text-red-800">Reaction:</span> {allergy.reaction}
                        </p>
                        <p>
                          <span className="font-medium text-red-800">Discovered:</span> {allergy.dateDiscovered}
                        </p>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="immunizations" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Shield className="w-5 h-5" />
                  Immunization Record
                </CardTitle>
                <CardDescription>Your vaccination history and upcoming due dates</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {immunizations.map((vaccine, index) => (
                    <div key={index} className="flex items-center justify-between p-4 border rounded-lg">
                      <div>
                        <h3 className="font-semibold">{vaccine.vaccine}</h3>
                        <p className="text-sm text-gray-600">Last dose: {vaccine.date}</p>
                        {vaccine.nextDue !== "N/A" && (
                          <p className="text-sm text-gray-600">Next due: {vaccine.nextDue}</p>
                        )}
                      </div>
                      <Badge
                        variant={
                          vaccine.status === "up-to-date"
                            ? "default"
                            : vaccine.status === "due-soon"
                              ? "destructive"
                              : "secondary"
                        }
                      >
                        {vaccine.status}
                      </Badge>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="privacy" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Lock className="w-5 h-5" />
                  Privacy & Access Control
                </CardTitle>
                <CardDescription>Manage who can access your medical records</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-6">
                  <div>
                    <h3 className="font-semibold mb-3">Current Access Permissions</h3>
                    <div className="space-y-3">
                      <div className="flex items-center justify-between p-3 border rounded-lg">
                        <div>
                          <h4 className="font-medium">Dr. Sarah Johnson</h4>
                          <p className="text-sm text-gray-600">Cardiology - City General Hospital</p>
                        </div>
                        <div className="flex items-center gap-2">
                          <Badge variant="default">Full Access</Badge>
                          <Button size="sm" variant="outline">
                            Revoke
                          </Button>
                        </div>
                      </div>
                      <div className="flex items-center justify-between p-3 border rounded-lg">
                        <div>
                          <h4 className="font-medium">Dr. Michael Chen</h4>
                          <p className="text-sm text-gray-600">General Practice - Community Health Center</p>
                        </div>
                        <div className="flex items-center gap-2">
                          <Badge variant="secondary">Limited Access</Badge>
                          <Button size="sm" variant="outline">
                            Modify
                          </Button>
                        </div>
                      </div>
                    </div>
                  </div>

                  <div>
                    <h3 className="font-semibold mb-3">Emergency Access</h3>
                    <div className="p-4 border rounded-lg">
                      <div className="flex items-center justify-between mb-2">
                        <span className="font-medium">Allow emergency access to critical information</span>
                        <Badge variant="default">Enabled</Badge>
                      </div>
                      <p className="text-sm text-gray-600 mb-3">
                        In emergency situations, healthcare providers can access your allergies, chronic conditions, and
                        current medications.
                      </p>
                      <Button size="sm" variant="outline">
                        Configure Emergency Access
                      </Button>
                    </div>
                  </div>

                  <div>
                    <h3 className="font-semibold mb-3">Data Sharing Preferences</h3>
                    <div className="space-y-3">
                      <div className="flex items-center justify-between p-3 border rounded-lg">
                        <div>
                          <h4 className="font-medium">Research Participation</h4>
                          <p className="text-sm text-gray-600">Allow anonymized data for medical research</p>
                        </div>
                        <Badge variant="secondary">Disabled</Badge>
                      </div>
                      <div className="flex items-center justify-between p-3 border rounded-lg">
                        <div>
                          <h4 className="font-medium">Health Analytics</h4>
                          <p className="text-sm text-gray-600">Share data for population health insights</p>
                        </div>
                        <Badge variant="default">Enabled</Badge>
                      </div>
                    </div>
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
