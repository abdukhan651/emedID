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
import { Checkbox } from "@/components/ui/checkbox"
import {
  User,
  Calendar,
  Phone,
  Mail,
  MapPin,
  Save,
  ArrowLeft,
  Plus,
  Shield,
  AlertTriangle,
  CheckCircle,
  Heart,
  FileText,
} from "lucide-react"
import Link from "next/link"
import { getBreadcrumbs } from "@/lib/breadcrumbs"

export default function PatientRegistrationPage() {
  const [isLoading, setIsLoading] = useState(false)
  const [patientData, setPatientData] = useState({
    // Personal Information
    firstName: "",
    lastName: "",
    dateOfBirth: "",
    gender: "",
    bloodType: "",
    nationality: "Ethiopian",
    
    // Contact Information
    phone: "",
    email: "",
    address: "",
    city: "",
    region: "",
    emergencyContact: {
      name: "",
      relationship: "",
      phone: "",
      email: "",
    },
    
    // Medical Information
    allergies: [],
    medicalConditions: [],
    currentMedications: [],
    familyHistory: "",
    
    // Insurance & Legal
    insuranceProvider: "",
    insuranceNumber: "",
    consentGiven: false,
    dataSharingConsent: false,
    
    // Additional Information
    occupation: "",
    maritalStatus: "",
    language: "Amharic",
    notes: "",
  })

  const [newAllergy, setNewAllergy] = useState("")
  const [newCondition, setNewCondition] = useState("")
  const [newMedication, setNewMedication] = useState("")

  const bloodTypes = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]
  const genders = ["Male", "Female", "Other"]
  const regions = [
    "Addis Ababa",
    "Amhara",
    "Oromia",
    "Tigray",
    "Somali",
    "Afar",
    "SNNPR",
    "Benishangul-Gumuz",
    "Gambella",
    "Harari",
    "Dire Dawa",
  ]
  const languages = ["Amharic", "Oromo", "Tigrinya", "Somali", "English", "French", "Arabic"]
  const maritalStatuses = ["Single", "Married", "Divorced", "Widowed", "Separated"]

  const handleSave = async () => {
    setIsLoading(true)
    // Simulate saving
    setTimeout(() => {
      setIsLoading(false)
      alert("Patient registered successfully!")
    }, 2000)
  }

  const addAllergy = () => {
    if (newAllergy.trim()) {
      setPatientData(prev => ({
        ...prev,
        allergies: [...prev.allergies, newAllergy.trim()]
      }))
      setNewAllergy("")
    }
  }

  const removeAllergy = (index: number) => {
    setPatientData(prev => ({
      ...prev,
      allergies: prev.allergies.filter((_, i) => i !== index)
    }))
  }

  const addCondition = () => {
    if (newCondition.trim()) {
      setPatientData(prev => ({
        ...prev,
        medicalConditions: [...prev.medicalConditions, newCondition.trim()]
      }))
      setNewCondition("")
    }
  }

  const removeCondition = (index: number) => {
    setPatientData(prev => ({
      ...prev,
      medicalConditions: prev.medicalConditions.filter((_, i) => i !== index)
    }))
  }

  const addMedication = () => {
    if (newMedication.trim()) {
      setPatientData(prev => ({
        ...prev,
        currentMedications: [...prev.currentMedications, newMedication.trim()]
      }))
      setNewMedication("")
    }
  }

  const removeMedication = (index: number) => {
    setPatientData(prev => ({
      ...prev,
      currentMedications: prev.currentMedications.filter((_, i) => i !== index)
    }))
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Breadcrumb */}
      <div className="bg-white/80 backdrop-blur-sm border-b">
        <div className="container mx-auto px-4 py-2">
          <Breadcrumb items={getBreadcrumbs('providerPatientRegistration')} />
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
                <h1 className="text-2xl font-semibold">Patient Registration</h1>
                <p className="text-gray-600">Register a new patient in the system</p>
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
                    Register Patient
                  </>
                )}
              </Button>
            </div>
          </div>
        </div>
      </div>

      <div className="container mx-auto px-4 py-6">
        <Tabs defaultValue="personal" className="space-y-6">
          <TabsList className="grid w-full grid-cols-5">
            <TabsTrigger value="personal">Personal Info</TabsTrigger>
            <TabsTrigger value="contact">Contact</TabsTrigger>
            <TabsTrigger value="medical">Medical</TabsTrigger>
            <TabsTrigger value="insurance">Insurance</TabsTrigger>
            <TabsTrigger value="additional">Additional</TabsTrigger>
          </TabsList>

          <TabsContent value="personal" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle>Personal Information</CardTitle>
                <CardDescription>Basic personal details of the patient</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="grid md:grid-cols-2 gap-4">
                  <div>
                    <Label htmlFor="firstName">First Name *</Label>
                    <Input
                      id="firstName"
                      value={patientData.firstName}
                      onChange={(e) => setPatientData(prev => ({ ...prev, firstName: e.target.value }))}
                      placeholder="Enter first name"
                    />
                  </div>
                  <div>
                    <Label htmlFor="lastName">Last Name *</Label>
                    <Input
                      id="lastName"
                      value={patientData.lastName}
                      onChange={(e) => setPatientData(prev => ({ ...prev, lastName: e.target.value }))}
                      placeholder="Enter last name"
                    />
                  </div>
                </div>
                <div className="grid md:grid-cols-2 gap-4">
                  <div>
                    <Label htmlFor="dateOfBirth">Date of Birth *</Label>
                    <Input
                      id="dateOfBirth"
                      type="date"
                      value={patientData.dateOfBirth}
                      onChange={(e) => setPatientData(prev => ({ ...prev, dateOfBirth: e.target.value }))}
                    />
                  </div>
                  <div>
                    <Label htmlFor="gender">Gender *</Label>
                    <Select value={patientData.gender} onValueChange={(value) => setPatientData(prev => ({ ...prev, gender: value }))}>
                      <SelectTrigger>
                        <SelectValue placeholder="Select gender" />
                      </SelectTrigger>
                      <SelectContent>
                        {genders.map((gender) => (
                          <SelectItem key={gender} value={gender}>{gender}</SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>
                </div>
                <div className="grid md:grid-cols-2 gap-4">
                  <div>
                    <Label htmlFor="bloodType">Blood Type</Label>
                    <Select value={patientData.bloodType} onValueChange={(value) => setPatientData(prev => ({ ...prev, bloodType: value }))}>
                      <SelectTrigger>
                        <SelectValue placeholder="Select blood type" />
                      </SelectTrigger>
                      <SelectContent>
                        {bloodTypes.map((type) => (
                          <SelectItem key={type} value={type}>{type}</SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>
                  <div>
                    <Label htmlFor="nationality">Nationality</Label>
                    <Input
                      id="nationality"
                      value={patientData.nationality}
                      onChange={(e) => setPatientData(prev => ({ ...prev, nationality: e.target.value }))}
                      placeholder="Enter nationality"
                    />
                  </div>
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="contact" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle>Contact Information</CardTitle>
                <CardDescription>Patient's contact details and address</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="grid md:grid-cols-2 gap-4">
                  <div>
                    <Label htmlFor="phone">Phone Number *</Label>
                    <Input
                      id="phone"
                      value={patientData.phone}
                      onChange={(e) => setPatientData(prev => ({ ...prev, phone: e.target.value }))}
                      placeholder="+251 911 123 456"
                    />
                  </div>
                  <div>
                    <Label htmlFor="email">Email Address</Label>
                    <Input
                      id="email"
                      type="email"
                      value={patientData.email}
                      onChange={(e) => setPatientData(prev => ({ ...prev, email: e.target.value }))}
                      placeholder="patient@email.com"
                    />
                  </div>
                </div>
                <div>
                  <Label htmlFor="address">Address</Label>
                  <Textarea
                    id="address"
                    value={patientData.address}
                    onChange={(e) => setPatientData(prev => ({ ...prev, address: e.target.value }))}
                    placeholder="Enter full address"
                  />
                </div>
                <div className="grid md:grid-cols-2 gap-4">
                  <div>
                    <Label htmlFor="city">City</Label>
                    <Input
                      id="city"
                      value={patientData.city}
                      onChange={(e) => setPatientData(prev => ({ ...prev, city: e.target.value }))}
                      placeholder="Enter city"
                    />
                  </div>
                  <div>
                    <Label htmlFor="region">Region</Label>
                    <Select value={patientData.region} onValueChange={(value) => setPatientData(prev => ({ ...prev, region: value }))}>
                      <SelectTrigger>
                        <SelectValue placeholder="Select region" />
                      </SelectTrigger>
                      <SelectContent>
                        {regions.map((region) => (
                          <SelectItem key={region} value={region}>{region}</SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Emergency Contact</CardTitle>
                <CardDescription>Primary emergency contact information</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="grid md:grid-cols-2 gap-4">
                  <div>
                    <Label htmlFor="emergencyName">Emergency Contact Name</Label>
                    <Input
                      id="emergencyName"
                      value={patientData.emergencyContact.name}
                      onChange={(e) => setPatientData(prev => ({
                        ...prev,
                        emergencyContact: { ...prev.emergencyContact, name: e.target.value }
                      }))}
                      placeholder="Enter emergency contact name"
                    />
                  </div>
                  <div>
                    <Label htmlFor="emergencyRelationship">Relationship</Label>
                    <Input
                      id="emergencyRelationship"
                      value={patientData.emergencyContact.relationship}
                      onChange={(e) => setPatientData(prev => ({
                        ...prev,
                        emergencyContact: { ...prev.emergencyContact, relationship: e.target.value }
                      }))}
                      placeholder="e.g., Spouse, Parent, Sibling"
                    />
                  </div>
                </div>
                <div className="grid md:grid-cols-2 gap-4">
                  <div>
                    <Label htmlFor="emergencyPhone">Emergency Contact Phone</Label>
                    <Input
                      id="emergencyPhone"
                      value={patientData.emergencyContact.phone}
                      onChange={(e) => setPatientData(prev => ({
                        ...prev,
                        emergencyContact: { ...prev.emergencyContact, phone: e.target.value }
                      }))}
                      placeholder="+251 922 234 567"
                    />
                  </div>
                  <div>
                    <Label htmlFor="emergencyEmail">Emergency Contact Email</Label>
                    <Input
                      id="emergencyEmail"
                      type="email"
                      value={patientData.emergencyContact.email}
                      onChange={(e) => setPatientData(prev => ({
                        ...prev,
                        emergencyContact: { ...prev.emergencyContact, email: e.target.value }
                      }))}
                      placeholder="emergency@email.com"
                    />
                  </div>
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="medical" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle>Medical Information</CardTitle>
                <CardDescription>Patient's medical history and current conditions</CardDescription>
              </CardHeader>
              <CardContent className="space-y-6">
                {/* Allergies */}
                <div>
                  <Label>Allergies</Label>
                  <div className="flex gap-2 mt-2">
                    <Input
                      placeholder="Add allergy (e.g., Penicillin)"
                      value={newAllergy}
                      onChange={(e) => setNewAllergy(e.target.value)}
                      onKeyPress={(e) => e.key === 'Enter' && addAllergy()}
                    />
                    <Button onClick={addAllergy} size="sm">
                      <Plus className="w-4 h-4" />
                    </Button>
                  </div>
                  {patientData.allergies.length > 0 && (
                    <div className="flex flex-wrap gap-2 mt-2">
                      {patientData.allergies.map((allergy, index) => (
                        <Badge key={index} variant="destructive" className="flex items-center gap-1">
                          {allergy}
                          <button
                            onClick={() => removeAllergy(index)}
                            className="ml-1 hover:bg-red-700 rounded-full w-4 h-4 flex items-center justify-center"
                          >
                            ×
                          </button>
                        </Badge>
                      ))}
                    </div>
                  )}
                </div>

                {/* Medical Conditions */}
                <div>
                  <Label>Medical Conditions</Label>
                  <div className="flex gap-2 mt-2">
                    <Input
                      placeholder="Add medical condition (e.g., Hypertension)"
                      value={newCondition}
                      onChange={(e) => setNewCondition(e.target.value)}
                      onKeyPress={(e) => e.key === 'Enter' && addCondition()}
                    />
                    <Button onClick={addCondition} size="sm">
                      <Plus className="w-4 h-4" />
                    </Button>
                  </div>
                  {patientData.medicalConditions.length > 0 && (
                    <div className="flex flex-wrap gap-2 mt-2">
                      {patientData.medicalConditions.map((condition, index) => (
                        <Badge key={index} variant="secondary" className="flex items-center gap-1">
                          {condition}
                          <button
                            onClick={() => removeCondition(index)}
                            className="ml-1 hover:bg-gray-700 rounded-full w-4 h-4 flex items-center justify-center"
                          >
                            ×
                          </button>
                        </Badge>
                      ))}
                    </div>
                  )}
                </div>

                {/* Current Medications */}
                <div>
                  <Label>Current Medications</Label>
                  <div className="flex gap-2 mt-2">
                    <Input
                      placeholder="Add medication (e.g., Lisinopril 10mg daily)"
                      value={newMedication}
                      onChange={(e) => setNewMedication(e.target.value)}
                      onKeyPress={(e) => e.key === 'Enter' && addMedication()}
                    />
                    <Button onClick={addMedication} size="sm">
                      <Plus className="w-4 h-4" />
                    </Button>
                  </div>
                  {patientData.currentMedications.length > 0 && (
                    <div className="flex flex-wrap gap-2 mt-2">
                      {patientData.currentMedications.map((medication, index) => (
                        <Badge key={index} variant="outline" className="flex items-center gap-1">
                          {medication}
                          <button
                            onClick={() => removeMedication(index)}
                            className="ml-1 hover:bg-gray-700 rounded-full w-4 h-4 flex items-center justify-center"
                          >
                            ×
                          </button>
                        </Badge>
                      ))}
                    </div>
                  )}
                </div>

                <div>
                  <Label htmlFor="familyHistory">Family Medical History</Label>
                  <Textarea
                    id="familyHistory"
                    value={patientData.familyHistory}
                    onChange={(e) => setPatientData(prev => ({ ...prev, familyHistory: e.target.value }))}
                    placeholder="Enter family medical history..."
                    className="min-h-[100px]"
                  />
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="insurance" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle>Insurance Information</CardTitle>
                <CardDescription>Patient's insurance details</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="grid md:grid-cols-2 gap-4">
                  <div>
                    <Label htmlFor="insuranceProvider">Insurance Provider</Label>
                    <Input
                      id="insuranceProvider"
                      value={patientData.insuranceProvider}
                      onChange={(e) => setPatientData(prev => ({ ...prev, insuranceProvider: e.target.value }))}
                      placeholder="Enter insurance provider"
                    />
                  </div>
                  <div>
                    <Label htmlFor="insuranceNumber">Insurance Number</Label>
                    <Input
                      id="insuranceNumber"
                      value={patientData.insuranceNumber}
                      onChange={(e) => setPatientData(prev => ({ ...prev, insuranceNumber: e.target.value }))}
                      placeholder="Enter insurance number"
                    />
                  </div>
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Shield className="w-5 h-5" />
                  Consent & Privacy
                </CardTitle>
                <CardDescription>Patient consent and data sharing preferences</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="flex items-center space-x-2">
                  <Checkbox
                    id="consent"
                    checked={patientData.consentGiven}
                    onCheckedChange={(checked) => setPatientData(prev => ({ ...prev, consentGiven: checked as boolean }))}
                  />
                  <Label htmlFor="consent" className="text-sm">
                    I consent to receive medical care and treatment
                  </Label>
                </div>
                <div className="flex items-center space-x-2">
                  <Checkbox
                    id="dataSharing"
                    checked={patientData.dataSharingConsent}
                    onCheckedChange={(checked) => setPatientData(prev => ({ ...prev, dataSharingConsent: checked as boolean }))}
                  />
                  <Label htmlFor="dataSharing" className="text-sm">
                    I consent to share my health data with authorized healthcare providers
                  </Label>
                </div>
                <Alert>
                  <Shield className="h-4 w-4" />
                  <AlertDescription>
                    Patient data will be protected according to Ethiopian health data protection regulations.
                    Consent can be modified at any time through the patient portal.
                  </AlertDescription>
                </Alert>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="additional" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle>Additional Information</CardTitle>
                <CardDescription>Additional patient details and preferences</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="grid md:grid-cols-2 gap-4">
                  <div>
                    <Label htmlFor="occupation">Occupation</Label>
                    <Input
                      id="occupation"
                      value={patientData.occupation}
                      onChange={(e) => setPatientData(prev => ({ ...prev, occupation: e.target.value }))}
                      placeholder="Enter occupation"
                    />
                  </div>
                  <div>
                    <Label htmlFor="maritalStatus">Marital Status</Label>
                    <Select value={patientData.maritalStatus} onValueChange={(value) => setPatientData(prev => ({ ...prev, maritalStatus: value }))}>
                      <SelectTrigger>
                        <SelectValue placeholder="Select marital status" />
                      </SelectTrigger>
                      <SelectContent>
                        {maritalStatuses.map((status) => (
                          <SelectItem key={status} value={status}>{status}</SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>
                </div>
                <div className="grid md:grid-cols-2 gap-4">
                  <div>
                    <Label htmlFor="language">Preferred Language</Label>
                    <Select value={patientData.language} onValueChange={(value) => setPatientData(prev => ({ ...prev, language: value }))}>
                      <SelectTrigger>
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        {languages.map((lang) => (
                          <SelectItem key={lang} value={lang}>{lang}</SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>
                </div>
                <div>
                  <Label htmlFor="notes">Additional Notes</Label>
                  <Textarea
                    id="notes"
                    value={patientData.notes}
                    onChange={(e) => setPatientData(prev => ({ ...prev, notes: e.target.value }))}
                    placeholder="Any additional notes or special requirements..."
                    className="min-h-[100px]"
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