"use client"

import { useState, useEffect, Suspense } from "react"
import { useSearchParams } from "next/navigation"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Textarea } from "@/components/ui/textarea"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Badge } from "@/components/ui/badge"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Alert, AlertDescription } from "@/components/ui/alert"
import { Breadcrumb } from "@/components/ui/breadcrumb"
import {
  Stethoscope,
  User,
  Calendar,
  Clock,
  FileText,
  Pill,
  Activity,
  AlertTriangle,
  Save,
  ArrowLeft,
  Plus,
  CheckCircle,
} from "lucide-react"
import Link from "next/link"
import { getBreadcrumbs } from "@/lib/breadcrumbs"
import { apiService } from "@/lib/api"

interface MedicationItem {
  name: string;
  dosage: string;
  frequency: string;
  duration: string;
}

function VisitRecordPageContent() {
  const searchParams = useSearchParams()
  const patientParam = searchParams.get('patient')
  
  const [isLoading, setIsLoading] = useState(false)
  const [patientData, setPatientData] = useState({
    name: "Patient Name",
    age: 0,
    id: patientParam || "P-2024-001",
    bloodType: "--",
    allergies: [] as string[],
  })

  const [visitData, setVisitData] = useState({
    date: new Date().toISOString().split('T')[0],
    time: new Date().toLocaleTimeString('en-US', { hour12: false, hour: '2-digit', minute: '2-digit' }),
    type: "",
    chiefComplaint: "",
    symptoms: "",
    vitalSigns: {
      bloodPressure: "",
      heartRate: "",
      temperature: "",
      weight: "",
      height: "",
    },
    examination: "",
    diagnosis: "",
    treatment: "",
    medications: [] as MedicationItem[],
    followUp: "",
    notes: "",
  })

  const visitTypes = [
    "New Patient Consultation",
    "Follow-up Visit",
    "Emergency Visit",
    "Routine Checkup",
    "Specialist Consultation",
    "Pre-operative Assessment",
    "Post-operative Follow-up",
  ]

  const handleSave = async () => {
    setIsLoading(true)
    try {
      const response = await apiService.createVisitRecord({
        patient_identifier: patientParam || "0",
        visit_type: visitData.type,
        chief_complaint: visitData.chiefComplaint,
        symptoms: visitData.symptoms,
        vital_signs: visitData.vitalSigns,
        examination: visitData.examination,
        diagnosis: visitData.diagnosis,
        treatment: visitData.treatment,
        medications: visitData.medications,
        follow_up: visitData.followUp,
        notes: visitData.notes,
        facility_name: "Current Facility" // This should come from user's facility
      })
      
      if (response.success) {
        alert("Visit record saved successfully!")
        // Optionally redirect back to dashboard
        // window.location.href = '/dashboard/provider'
      } else {
        alert(`Error: ${response.error}`)
      }
    } catch (error) {
      alert("Failed to save visit record")
    } finally {
      setIsLoading(false)
    }
  }

  const addMedication = () => {
    setVisitData(prev => ({
      ...prev,
      medications: [...prev.medications, { name: "", dosage: "", frequency: "", duration: "" }]
    }))
  }

  const updateMedication = (index: number, field: string, value: string) => {
    setVisitData(prev => ({
      ...prev,
      medications: prev.medications.map((med, i) => 
        i === index ? { ...med, [field]: value } : med
      )
    }))
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Breadcrumb */}
      <div className="bg-white/80 backdrop-blur-sm border-b">
        <div className="container mx-auto px-4 py-2">
          <Breadcrumb items={getBreadcrumbs('providerVisitRecord')} />
        </div>
      </div>

      {/* Header */}
      <div className="bg-white shadow-sm border-b">
        <div className="container mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <Link href="/dashboard/provider">
                <Button variant="ghost" size="sm">
                  <ArrowLeft className="w-4 h-4 mr-2" />
                  Back to Dashboard
                </Button>
              </Link>
              <div>
                <h1 className="text-2xl font-semibold">Create Visit Record</h1>
                <p className="text-gray-600">Document patient consultation and treatment</p>
              </div>
            </div>
            <div className="flex items-center gap-2">
              <Button variant="outline" size="sm">
                <FileText className="w-4 h-4 mr-2" />
                Save Draft
              </Button>
              <Button onClick={handleSave} disabled={isLoading}>
                {isLoading ? (
                  <div className="flex items-center gap-2">
                    <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                    Saving...
                  </div>
                ) : (
                  <>
                    <Save className="w-4 h-4 mr-2" />
                    Save Record
                  </>
                )}
              </Button>
            </div>
          </div>
        </div>
      </div>

      <div className="container mx-auto px-4 py-6">
        <div className="grid lg:grid-cols-3 gap-6">
          {/* Patient Info Sidebar */}
          <div className="lg:col-span-1">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <User className="w-5 h-5" />
                  Patient Information
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div>
                  <Label className="text-sm font-medium">Patient ID</Label>
                  <p className="text-lg font-semibold">{patientData.id}</p>
                </div>
                <div>
                  <Label className="text-sm font-medium">Patient Name</Label>
                  <p className="text-sm text-gray-600">{patientData.name}</p>
                </div>
                <div>
                  <Label className="text-sm font-medium">Age</Label>
                  <p className="text-sm text-gray-600">{patientData.age} years</p>
                </div>
                <div>
                  <Label className="text-sm font-medium">Blood Type</Label>
                  <p className="text-sm text-gray-600">{patientData.bloodType}</p>
                </div>
                <div>
                  <Label className="text-sm font-medium">Allergies</Label>
                  <div className="flex flex-wrap gap-1 mt-1">
                    {patientData.allergies.map((allergy, index) => (
                      <Badge key={index} variant="destructive" className="text-xs">
                        {allergy}
                      </Badge>
                    ))}
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Visit Record Form */}
          <div className="lg:col-span-2">
            <Tabs defaultValue="basic" className="space-y-6">
              <TabsList className="grid w-full grid-cols-4">
                <TabsTrigger value="basic">Basic Info</TabsTrigger>
                <TabsTrigger value="examination">Examination</TabsTrigger>
                <TabsTrigger value="treatment">Treatment</TabsTrigger>
                <TabsTrigger value="medications">Medications</TabsTrigger>
              </TabsList>

              <TabsContent value="basic" className="space-y-6">
                <Card>
                  <CardHeader>
                    <CardTitle>Visit Information</CardTitle>
                    <CardDescription>Basic visit details and patient complaints</CardDescription>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    <div className="grid md:grid-cols-2 gap-4">
                      <div>
                        <Label htmlFor="date">Visit Date</Label>
                        <Input
                          id="date"
                          type="date"
                          value={visitData.date}
                          onChange={(e) => setVisitData(prev => ({ ...prev, date: e.target.value }))}
                        />
                      </div>
                      <div>
                        <Label htmlFor="time">Visit Time</Label>
                        <Input
                          id="time"
                          type="time"
                          value={visitData.time}
                          onChange={(e) => setVisitData(prev => ({ ...prev, time: e.target.value }))}
                        />
                      </div>
                    </div>
                    <div>
                      <Label htmlFor="type">Visit Type</Label>
                      <Select value={visitData.type} onValueChange={(value) => setVisitData(prev => ({ ...prev, type: value }))}>
                        <SelectTrigger>
                          <SelectValue placeholder="Select visit type" />
                        </SelectTrigger>
                        <SelectContent>
                          {visitTypes.map((type) => (
                            <SelectItem key={type} value={type}>{type}</SelectItem>
                          ))}
                        </SelectContent>
                      </Select>
                    </div>
                    <div>
                      <Label htmlFor="complaint">Chief Complaint</Label>
                      <Textarea
                        id="complaint"
                        placeholder="Patient's main complaint..."
                        value={visitData.chiefComplaint}
                        onChange={(e) => setVisitData(prev => ({ ...prev, chiefComplaint: e.target.value }))}
                      />
                    </div>
                    <div>
                      <Label htmlFor="symptoms">Symptoms</Label>
                      <Textarea
                        id="symptoms"
                        placeholder="Detailed symptoms description..."
                        value={visitData.symptoms}
                        onChange={(e) => setVisitData(prev => ({ ...prev, symptoms: e.target.value }))}
                      />
                    </div>
                  </CardContent>
                </Card>

                <Card>
                  <CardHeader>
                    <CardTitle>Vital Signs</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
                      <div>
                        <Label htmlFor="bp">Blood Pressure</Label>
                        <Input
                          id="bp"
                          placeholder="120/80"
                          value={visitData.vitalSigns.bloodPressure}
                          onChange={(e) => setVisitData(prev => ({
                            ...prev,
                            vitalSigns: { ...prev.vitalSigns, bloodPressure: e.target.value }
                          }))}
                        />
                      </div>
                      <div>
                        <Label htmlFor="hr">Heart Rate</Label>
                        <Input
                          id="hr"
                          placeholder="72 bpm"
                          value={visitData.vitalSigns.heartRate}
                          onChange={(e) => setVisitData(prev => ({
                            ...prev,
                            vitalSigns: { ...prev.vitalSigns, heartRate: e.target.value }
                          }))}
                        />
                      </div>
                      <div>
                        <Label htmlFor="temp">Temperature</Label>
                        <Input
                          id="temp"
                          placeholder="36.5°C"
                          value={visitData.vitalSigns.temperature}
                          onChange={(e) => setVisitData(prev => ({
                            ...prev,
                            vitalSigns: { ...prev.vitalSigns, temperature: e.target.value }
                          }))}
                        />
                      </div>
                      <div>
                        <Label htmlFor="weight">Weight</Label>
                        <Input
                          id="weight"
                          placeholder="70 kg"
                          value={visitData.vitalSigns.weight}
                          onChange={(e) => setVisitData(prev => ({
                            ...prev,
                            vitalSigns: { ...prev.vitalSigns, weight: e.target.value }
                          }))}
                        />
                      </div>
                      <div>
                        <Label htmlFor="height">Height</Label>
                        <Input
                          id="height"
                          placeholder="170 cm"
                          value={visitData.vitalSigns.height}
                          onChange={(e) => setVisitData(prev => ({
                            ...prev,
                            vitalSigns: { ...prev.vitalSigns, height: e.target.value }
                          }))}
                        />
                      </div>
                    </div>
                  </CardContent>
                </Card>
              </TabsContent>

              <TabsContent value="examination" className="space-y-6">
                <Card>
                  <CardHeader>
                    <CardTitle>Physical Examination</CardTitle>
                    <CardDescription>Document findings from physical examination</CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div>
                      <Label htmlFor="examination">Examination Findings</Label>
                      <Textarea
                        id="examination"
                        placeholder="Detailed physical examination findings..."
                        className="min-h-[200px]"
                        value={visitData.examination}
                        onChange={(e) => setVisitData(prev => ({ ...prev, examination: e.target.value }))}
                      />
                    </div>
                  </CardContent>
                </Card>

                <Card>
                  <CardHeader>
                    <CardTitle>Diagnosis</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div>
                      <Label htmlFor="diagnosis">Diagnosis</Label>
                      <Textarea
                        id="diagnosis"
                        placeholder="Primary and secondary diagnoses..."
                        value={visitData.diagnosis}
                        onChange={(e) => setVisitData(prev => ({ ...prev, diagnosis: e.target.value }))}
                      />
                    </div>
                  </CardContent>
                </Card>
              </TabsContent>

              <TabsContent value="treatment" className="space-y-6">
                <Card>
                  <CardHeader>
                    <CardTitle>Treatment Plan</CardTitle>
                    <CardDescription>Document treatment recommendations and follow-up</CardDescription>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    <div>
                      <Label htmlFor="treatment">Treatment Plan</Label>
                      <Textarea
                        id="treatment"
                        placeholder="Detailed treatment plan..."
                        className="min-h-[150px]"
                        value={visitData.treatment}
                        onChange={(e) => setVisitData(prev => ({ ...prev, treatment: e.target.value }))}
                      />
                    </div>
                    <div>
                      <Label htmlFor="followup">Follow-up Instructions</Label>
                      <Textarea
                        id="followup"
                        placeholder="Follow-up schedule and instructions..."
                        value={visitData.followUp}
                        onChange={(e) => setVisitData(prev => ({ ...prev, followUp: e.target.value }))}
                      />
                    </div>
                    <div>
                      <Label htmlFor="notes">Additional Notes</Label>
                      <Textarea
                        id="notes"
                        placeholder="Any additional notes or recommendations..."
                        value={visitData.notes}
                        onChange={(e) => setVisitData(prev => ({ ...prev, notes: e.target.value }))}
                      />
                    </div>
                  </CardContent>
                </Card>
              </TabsContent>

              <TabsContent value="medications" className="space-y-6">
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center justify-between">
                      <span>Medications</span>
                      <Button onClick={addMedication} size="sm">
                        <Plus className="w-4 h-4 mr-2" />
                        Add Medication
                      </Button>
                    </CardTitle>
                    <CardDescription>Prescribe medications for the patient</CardDescription>
                  </CardHeader>
                  <CardContent>
                    {visitData.medications.length === 0 ? (
                      <div className="text-center py-8 text-gray-500">
                        No medications added yet. Click "Add Medication" to start.
                      </div>
                    ) : (
                      <div className="space-y-4">
                        {visitData.medications.map((medication, index) => (
                          <div key={index} className="p-4 border rounded-lg space-y-4">
                            <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-4">
                              <div>
                                <Label>Medication Name</Label>
                                <Input
                                  placeholder="e.g., Amoxicillin"
                                  value={medication.name}
                                  onChange={(e) => updateMedication(index, 'name', e.target.value)}
                                />
                              </div>
                              <div>
                                <Label>Dosage</Label>
                                <Input
                                  placeholder="e.g., 500mg"
                                  value={medication.dosage}
                                  onChange={(e) => updateMedication(index, 'dosage', e.target.value)}
                                />
                              </div>
                              <div>
                                <Label>Frequency</Label>
                                <Input
                                  placeholder="e.g., Twice daily"
                                  value={medication.frequency}
                                  onChange={(e) => updateMedication(index, 'frequency', e.target.value)}
                                />
                              </div>
                              <div>
                                <Label>Duration</Label>
                                <Input
                                  placeholder="e.g., 7 days"
                                  value={medication.duration}
                                  onChange={(e) => updateMedication(index, 'duration', e.target.value)}
                                />
                              </div>
                            </div>
                          </div>
                        ))}
                      </div>
                    )}
                  </CardContent>
                </Card>
              </TabsContent>
            </Tabs>
          </div>
        </div>
      </div>
    </div>
  )
}

export default function VisitRecordPage() {
  return (
    <Suspense fallback={<div className="min-h-screen flex items-center justify-center">Loading visit record...</div>}>
      <VisitRecordPageContent />
    </Suspense>
  )
}
 