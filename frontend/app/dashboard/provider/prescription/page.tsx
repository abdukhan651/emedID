"use client"

import { useState } from "react"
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
  Pill,
  User,
  Calendar,
  Clock,
  FileText,
  AlertTriangle,
  Save,
  ArrowLeft,
  Plus,
  CheckCircle,
  Bot,
  Shield,
  Activity,
} from "lucide-react"
import Link from "next/link"
import { getBreadcrumbs } from "@/lib/breadcrumbs"

interface PrescriptionMedicationItem {
  name: string;
  dosage: string;
  form: string;
  frequency: string;
  instructions: string;
  quantity: string;
  duration: string;
}

export default function PrescriptionPage() {
  const [isLoading, setIsLoading] = useState(false)
  const [showAIAlert, setShowAIAlert] = useState(false)
  const [patientData, setPatientData] = useState({
    name: "John Doe",
    age: 45,
    id: "P-2024-001",
    bloodType: "O+",
    allergies: ["Penicillin", "Shellfish"],
    currentMedications: ["Lisinopril 10mg daily", "Amlodipine 5mg daily"],
  })

  const [prescriptionData, setPrescriptionData] = useState({
    date: new Date().toISOString().split('T')[0],
    diagnosis: "",
    medications: [] as PrescriptionMedicationItem[],
    instructions: "",
    duration: "",
    refills: 0,
    notes: "",
    aiChecked: false,
  })

  const commonMedications = [
    "Amoxicillin",
    "Ibuprofen",
    "Paracetamol",
    "Omeprazole",
    "Metformin",
    "Amlodipine",
    "Lisinopril",
    "Atorvastatin",
    "Albuterol",
    "Cetirizine",
  ]

  const dosageForms = [
    "Tablet",
    "Capsule",
    "Syrup",
    "Injection",
    "Inhaler",
    "Cream",
    "Ointment",
    "Drops",
  ]

  const frequencies = [
    "Once daily",
    "Twice daily",
    "Three times daily",
    "Four times daily",
    "Every 6 hours",
    "Every 8 hours",
    "Every 12 hours",
    "As needed",
    "Before meals",
    "After meals",
  ]

  const handleSave = async () => {
    setIsLoading(true)
    // Simulate saving
    setTimeout(() => {
      setIsLoading(false)
      alert("Prescription saved successfully!")
    }, 2000)
  }

  const addMedication = () => {
    setPrescriptionData(prev => ({
      ...prev,
      medications: [...prev.medications, {
        name: "",
        dosage: "",
        form: "",
        frequency: "",
        instructions: "",
        quantity: "",
        duration: "",
      }]
    }))
  }

  const updateMedication = (index: number, field: string, value: string) => {
    setPrescriptionData(prev => ({
      ...prev,
      medications: prev.medications.map((med, i) => 
        i === index ? { ...med, [field]: value } : med
      )
    }))
  }

  const checkDrugInteractions = () => {
    setShowAIAlert(true)
    setPrescriptionData(prev => ({ ...prev, aiChecked: true }))
    // Simulate AI checking
    setTimeout(() => {
      alert("AI Drug Interaction Check Complete: No significant interactions found.")
    }, 1500)
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Breadcrumb */}
      <div className="bg-white/80 backdrop-blur-sm border-b">
        <div className="container mx-auto px-4 py-2">
          <Breadcrumb items={getBreadcrumbs('providerPrescription')} />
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
                <h1 className="text-2xl font-semibold">Write Prescription</h1>
                <p className="text-gray-600">Create and manage patient prescriptions</p>
              </div>
            </div>
            <div className="flex items-center gap-2">
              <Button variant="outline" size="sm" onClick={checkDrugInteractions}>
                <Bot className="w-4 h-4 mr-2" />
                AI Check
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
                    Save Prescription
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
                  <Label className="text-sm font-medium">Patient Name</Label>
                  <p className="text-lg font-semibold">{patientData.name}</p>
                </div>
                <div>
                  <Label className="text-sm font-medium">Patient ID</Label>
                  <p className="text-sm text-gray-600">{patientData.id}</p>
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
                <div>
                  <Label className="text-sm font-medium">Current Medications</Label>
                  <div className="space-y-1 mt-1">
                    {patientData.currentMedications.map((med, index) => (
                      <p key={index} className="text-sm text-gray-600">{med}</p>
                    ))}
                  </div>
                </div>
              </CardContent>
            </Card>

            {/* AI Drug Interaction Alert */}
            {showAIAlert && (
              <Card className="mt-4">
                <CardHeader>
                  <CardTitle className="flex items-center gap-2 text-green-600">
                    <CheckCircle className="w-5 h-5" />
                    AI Check Complete
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <Alert className="border-green-200 bg-green-50">
                    <CheckCircle className="h-4 w-4 text-green-600" />
                    <AlertDescription className="text-green-800">
                      No significant drug interactions detected. Prescription is safe to proceed.
                    </AlertDescription>
                  </Alert>
                </CardContent>
              </Card>
            )}
          </div>

          {/* Prescription Form */}
          <div className="lg:col-span-2">
            <Tabs defaultValue="medications" className="space-y-6">
              <TabsList className="grid w-full grid-cols-3">
                <TabsTrigger value="medications">Medications</TabsTrigger>
                <TabsTrigger value="details">Prescription Details</TabsTrigger>
                <TabsTrigger value="instructions">Instructions</TabsTrigger>
              </TabsList>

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
                    {prescriptionData.medications.length === 0 ? (
                      <div className="text-center py-8 text-gray-500">
                        No medications added yet. Click "Add Medication" to start.
                      </div>
                    ) : (
                      <div className="space-y-6">
                        {prescriptionData.medications.map((medication, index) => (
                          <div key={index} className="p-6 border rounded-lg space-y-4">
                            <div className="flex items-center justify-between">
                              <h4 className="font-medium">Medication #{index + 1}</h4>
                              <Badge variant="outline">Active</Badge>
                            </div>
                            
                            <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
                              <div>
                                <Label>Medication Name</Label>
                                <Select 
                                  value={medication.name} 
                                  onValueChange={(value) => updateMedication(index, 'name', value)}
                                >
                                  <SelectTrigger>
                                    <SelectValue placeholder="Select medication" />
                                  </SelectTrigger>
                                  <SelectContent>
                                    {commonMedications.map((med) => (
                                      <SelectItem key={med} value={med}>{med}</SelectItem>
                                    ))}
                                  </SelectContent>
                                </Select>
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
                                <Label>Form</Label>
                                <Select 
                                  value={medication.form} 
                                  onValueChange={(value) => updateMedication(index, 'form', value)}
                                >
                                  <SelectTrigger>
                                    <SelectValue placeholder="Select form" />
                                  </SelectTrigger>
                                  <SelectContent>
                                    {dosageForms.map((form) => (
                                      <SelectItem key={form} value={form}>{form}</SelectItem>
                                    ))}
                                  </SelectContent>
                                </Select>
                              </div>
                              <div>
                                <Label>Frequency</Label>
                                <Select 
                                  value={medication.frequency} 
                                  onValueChange={(value) => updateMedication(index, 'frequency', value)}
                                >
                                  <SelectTrigger>
                                    <SelectValue placeholder="Select frequency" />
                                  </SelectTrigger>
                                  <SelectContent>
                                    {frequencies.map((freq) => (
                                      <SelectItem key={freq} value={freq}>{freq}</SelectItem>
                                    ))}
                                  </SelectContent>
                                </Select>
                              </div>
                              <div>
                                <Label>Quantity</Label>
                                <Input
                                  placeholder="e.g., 30 tablets"
                                  value={medication.quantity}
                                  onChange={(e) => updateMedication(index, 'quantity', e.target.value)}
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
                            
                            <div>
                              <Label>Special Instructions</Label>
                              <Textarea
                                placeholder="Any special instructions for this medication..."
                                value={medication.instructions}
                                onChange={(e) => updateMedication(index, 'instructions', e.target.value)}
                              />
                            </div>
                          </div>
                        ))}
                      </div>
                    )}
                  </CardContent>
                </Card>
              </TabsContent>

              <TabsContent value="details" className="space-y-6">
                <Card>
                  <CardHeader>
                    <CardTitle>Prescription Details</CardTitle>
                    <CardDescription>Basic prescription information</CardDescription>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    <div className="grid md:grid-cols-2 gap-4">
                      <div>
                        <Label htmlFor="date">Prescription Date</Label>
                        <Input
                          id="date"
                          type="date"
                          value={prescriptionData.date}
                          onChange={(e) => setPrescriptionData(prev => ({ ...prev, date: e.target.value }))}
                        />
                      </div>
                      <div>
                        <Label htmlFor="refills">Number of Refills</Label>
                        <Input
                          id="refills"
                          type="number"
                          min="0"
                          max="12"
                          value={prescriptionData.refills}
                          onChange={(e) => setPrescriptionData(prev => ({ ...prev, refills: parseInt(e.target.value) || 0 }))}
                        />
                      </div>
                    </div>
                    <div>
                      <Label htmlFor="diagnosis">Diagnosis</Label>
                      <Textarea
                        id="diagnosis"
                        placeholder="Diagnosis for this prescription..."
                        value={prescriptionData.diagnosis}
                        onChange={(e) => setPrescriptionData(prev => ({ ...prev, diagnosis: e.target.value }))}
                      />
                    </div>
                    <div>
                      <Label htmlFor="duration">Overall Duration</Label>
                      <Input
                        id="duration"
                        placeholder="e.g., 30 days"
                        value={prescriptionData.duration}
                        onChange={(e) => setPrescriptionData(prev => ({ ...prev, duration: e.target.value }))}
                      />
                    </div>
                  </CardContent>
                </Card>
              </TabsContent>

              <TabsContent value="instructions" className="space-y-6">
                <Card>
                  <CardHeader>
                    <CardTitle>Patient Instructions</CardTitle>
                    <CardDescription>General instructions and notes for the patient</CardDescription>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    <div>
                      <Label htmlFor="instructions">General Instructions</Label>
                      <Textarea
                        id="instructions"
                        placeholder="General instructions for taking medications..."
                        className="min-h-[150px]"
                        value={prescriptionData.instructions}
                        onChange={(e) => setPrescriptionData(prev => ({ ...prev, instructions: e.target.value }))}
                      />
                    </div>
                    <div>
                      <Label htmlFor="notes">Additional Notes</Label>
                      <Textarea
                        id="notes"
                        placeholder="Any additional notes or warnings..."
                        value={prescriptionData.notes}
                        onChange={(e) => setPrescriptionData(prev => ({ ...prev, notes: e.target.value }))}
                      />
                    </div>
                  </CardContent>
                </Card>

                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                      <Shield className="w-5 h-5" />
                      Safety Information
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <Alert className="border-yellow-200 bg-yellow-50">
                      <AlertTriangle className="h-4 w-4 text-yellow-600" />
                      <AlertDescription className="text-yellow-800">
                        <strong>Important:</strong> Always verify patient allergies before prescribing. 
                        Use the AI Drug Interaction Check to ensure medication safety.
                      </AlertDescription>
                    </Alert>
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