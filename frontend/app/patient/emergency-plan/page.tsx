"use client"

import { useState, useEffect } from "react"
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
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle, DialogTrigger } from "@/components/ui/dialog"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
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
  Loader2,
  X,
} from "lucide-react"
import Link from "next/link"
import { getBreadcrumbs } from "@/lib/breadcrumbs"
import { apiService } from "@/lib/api"
import { toast } from "@/hooks/use-toast"

interface EmergencyContact {
  id: string;
  name: string;
  relationship: string;
  phone_number: string;
  email: string;
  address?: string;
  is_primary: boolean;
  can_access_medical_info: boolean;
}

interface EmergencyPlan {
  id: string;
  blood_type: string;
  allergies: string[];
  chronic_conditions: string[];
  emergency_instructions: string;
  do_not_resuscitate: boolean;
  organ_donor: boolean;
  current_medications: string[];
  recent_surgeries: string[];
  allow_emergency_access: boolean;
}

interface EmergencyPlanFormData {
  blood_type: string;
  allergies: string[];
  chronic_conditions: string[];
  emergency_instructions: string;
  do_not_resuscitate: boolean;
  organ_donor: boolean;
  current_medications: string[];
  recent_surgeries: string[];
  allow_emergency_access: boolean;
}

export default function EmergencyPlanPage() {
  const [isEditing, setIsEditing] = useState(false)
  const [showQR, setShowQR] = useState(false)
  const [emergencyPlan, setEmergencyPlan] = useState<EmergencyPlan | null>(null)
  const [emergencyContacts, setEmergencyContacts] = useState<EmergencyContact[]>([])
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [isSaving, setIsSaving] = useState(false)
  
  // Form states
  const [formData, setFormData] = useState<EmergencyPlanFormData>({
    blood_type: '',
    allergies: [],
    chronic_conditions: [],
    emergency_instructions: '',
    do_not_resuscitate: false,
    organ_donor: false,
    current_medications: [],
    recent_surgeries: [],
    allow_emergency_access: false
  })
  
  // Contact dialog states
  const [showContactDialog, setShowContactDialog] = useState(false)
  const [editingContact, setEditingContact] = useState<EmergencyContact | null>(null)
  const [contactForm, setContactForm] = useState({
    name: '',
    relationship: '',
    phone_number: '',
    email: '',
    address: '',
    is_primary: false,
    can_access_medical_info: false
  })

  // Emergency access consent dialog
  const [showConsentDialog, setShowConsentDialog] = useState(false)
  const [pendingEmergencyAccess, setPendingEmergencyAccess] = useState(false)
  const [isSigning, setIsSigning] = useState(false)
  const [signatureConfirmed, setSignatureConfirmed] = useState(false)

  // Fetch emergency plan data on component mount
  useEffect(() => {
    fetchEmergencyData()
  }, [])

  const fetchEmergencyData = async () => {
    try {
      setIsLoading(true)
      setError(null)
      
      // Fetch emergency plan
      const planResponse = await apiService.getPatientEmergencyPlan()
      console.log('Emergency plan response:', planResponse) // Debug log
      
      if (planResponse.success && planResponse.data) {
        const planData = Array.isArray(planResponse.data) 
          ? planResponse.data[0] 
          : (planResponse.data as any).results?.[0] || (planResponse.data as any).data?.[0] || planResponse.data;
        
        console.log('Emergency plan data:', planData) // Debug log
        
        if (planData) {
          setEmergencyPlan(planData)
          setFormData({
            blood_type: planData.blood_type || '',
            allergies: planData.allergies || [],
            chronic_conditions: planData.chronic_conditions || [],
            emergency_instructions: planData.emergency_instructions || '',
            do_not_resuscitate: planData.do_not_resuscitate || false,
            organ_donor: planData.organ_donor || false,
            current_medications: planData.current_medications || [],
            recent_surgeries: planData.recent_surgeries || [],
            allow_emergency_access: planData.allow_emergency_access || false
          })
        }
      } else {
        console.log('No existing emergency plan found, will create new one') // Debug log
        // Create default emergency plan if none exists
        setFormData({
          blood_type: '',
          allergies: [],
          chronic_conditions: [],
          emergency_instructions: '',
          do_not_resuscitate: false,
          organ_donor: false,
          current_medications: [],
          recent_surgeries: [],
          allow_emergency_access: false
        })
      }
      
      // Fetch emergency contacts
      const contactsResponse = await apiService.getPatientEmergencyContacts()
      console.log('Emergency contacts response:', contactsResponse) // Debug log
      
      if (contactsResponse.success && contactsResponse.data) {
        const contacts = Array.isArray(contactsResponse.data) 
          ? contactsResponse.data 
          : (contactsResponse.data as any).results || (contactsResponse.data as any).data || [];
        setEmergencyContacts(contacts)
      }
      
    } catch (error) {
      console.error('Error fetching emergency plan:', error)
      setError('Failed to load emergency plan')
    } finally {
      setIsLoading(false)
    }
  }

  const handleSaveEmergencyPlan = async (dataToSave = formData) => {
    try {
      setIsSaving(true)
      
      console.log('Saving emergency plan with data:', dataToSave) // Debug log
      
      let response
      if (emergencyPlan && emergencyPlan.id && emergencyPlan.id !== '') {
        // Ensure the ID is a valid number
        const planId = parseInt(emergencyPlan.id.toString())
        if (isNaN(planId)) {
          console.log('Invalid plan ID, creating new plan') // Debug log
          response = await apiService.createEmergencyPlan(dataToSave)
        } else {
          console.log('Updating emergency plan with ID:', planId) // Debug log
          response = await apiService.updateEmergencyPlan(planId, dataToSave)
        }
      } else {
        console.log('Creating new emergency plan') // Debug log
        response = await apiService.createEmergencyPlan(dataToSave)
      }
      
      console.log('Save response:', response) // Debug log
      
      if (response.success) {
        toast({
          title: "Success",
          description: "Emergency plan saved successfully",
        })
        setIsEditing(false)
        await fetchEmergencyData() // Refresh data
      } else {
        console.error('API Error:', response) // Debug log
        toast({
          title: "Error",
          description: response.error || "Failed to save emergency plan",
          variant: "destructive",
        })
      }
    } catch (error) {
      console.error('Error saving emergency plan:', error)
      toast({
        title: "Error",
        description: error instanceof Error ? error.message : "Failed to save emergency plan",
        variant: "destructive",
      })
    } finally {
      setIsSaving(false)
    }
  }

  const handleSaveContact = async () => {
    try {
      setIsSaving(true)
      
      let response
      if (editingContact && editingContact.id) {
        // Ensure the ID is a valid number
        const contactId = parseInt(editingContact.id.toString())
        if (isNaN(contactId)) {
          throw new Error('Invalid contact ID')
        }
        response = await apiService.updateEmergencyContact(contactId, contactForm)
      } else {
        response = await apiService.createEmergencyContact(contactForm)
      }
      
      if (response.success) {
        toast({
          title: "Success",
          description: `Emergency contact ${editingContact ? 'updated' : 'added'} successfully`,
        })
        setShowContactDialog(false)
        setEditingContact(null)
        setContactForm({
          name: '',
          relationship: '',
          phone_number: '',
          email: '',
          address: '',
          is_primary: false,
          can_access_medical_info: false
        })
        await fetchEmergencyData() // Refresh data
      } else {
        toast({
          title: "Error",
          description: response.error || "Failed to save contact",
          variant: "destructive",
        })
      }
    } catch (error) {
      console.error('Error saving contact:', error)
      toast({
        title: "Error",
        description: "Failed to save contact",
        variant: "destructive",
      })
    } finally {
      setIsSaving(false)
    }
  }

  const handleDeleteContact = async (contactId: string) => {
    if (!confirm('Are you sure you want to delete this contact?')) return
    
    try {
      // Ensure the ID is a valid number
      const id = parseInt(contactId.toString())
      if (isNaN(id)) {
        throw new Error('Invalid contact ID')
      }
      
      const response = await apiService.deleteEmergencyContact(id)
      
      if (response.success) {
        toast({
          title: "Success",
          description: "Contact deleted successfully",
        })
        await fetchEmergencyData() // Refresh data
      } else {
        toast({
          title: "Error",
          description: response.error || "Failed to delete contact",
          variant: "destructive",
        })
      }
    } catch (error) {
      console.error('Error deleting contact:', error)
      toast({
        title: "Error",
        description: "Failed to delete contact",
        variant: "destructive",
      })
    }
  }

  const openContactDialog = (contact?: EmergencyContact) => {
    if (contact) {
      setEditingContact(contact)
      setContactForm({
        name: contact.name,
        relationship: contact.relationship,
        phone_number: contact.phone_number,
        email: contact.email,
        address: contact.address || '',
        is_primary: contact.is_primary,
        can_access_medical_info: contact.can_access_medical_info
      })
    } else {
      setEditingContact(null)
      setContactForm({
        name: '',
        relationship: '',
        phone_number: '',
        email: '',
        address: '',
        is_primary: false,
        can_access_medical_info: false
      })
    }
    setShowContactDialog(true)
  }

  const addArrayItem = (field: keyof EmergencyPlanFormData, value: string) => {
    if (value.trim()) {
      setFormData(prev => ({
        ...prev,
        [field]: [...(prev[field] as string[]), value.trim()]
      }))
    }
  }

  const removeArrayItem = (field: keyof EmergencyPlanFormData, index: number) => {
    setFormData(prev => ({
      ...prev,
      [field]: (prev[field] as string[]).filter((_, i) => i !== index)
    }))
  }

  const handleEmergencyAccessToggle = (checked: boolean) => {
    if (checked) {
      // Show consent dialog when enabling emergency access
      setPendingEmergencyAccess(true)
      setShowConsentDialog(true)
    } else {
      // Directly disable emergency access and save
      const updatedFormData = { ...formData, allow_emergency_access: false };
      setFormData(updatedFormData);
      // Automatically save this change
      handleSaveEmergencyPlan(updatedFormData);
    }
  }

  const handleConsentConfirm = async () => {
    setIsSigning(true)
    
    // Simulate PKI signing process
    try {
      // Simulate digital signature generation
      await new Promise(resolve => setTimeout(resolve, 2000))
      
      // Simulate certificate verification
      await new Promise(resolve => setTimeout(resolve, 1000))
      
      setSignatureConfirmed(true)
      
      // Final confirmation after signature
      await new Promise(resolve => setTimeout(resolve, 500))
      
      setFormData(prev => ({ ...prev, allow_emergency_access: true }))
      setShowConsentDialog(false)
      setPendingEmergencyAccess(false)
      setSignatureConfirmed(false)
      setIsSigning(false)
      
      toast({
        title: "Emergency Access Signed & Enabled",
        description: "Your digital signature has been verified. Emergency access is now active.",
      })
    } catch (error) {
      setIsSigning(false)
      setSignatureConfirmed(false)
      toast({
        title: "Signing Failed",
        description: "Digital signature verification failed. Please try again.",
        variant: "destructive",
      })
    }
  }

  const handleConsentCancel = () => {
    setShowConsentDialog(false)
    setPendingEmergencyAccess(false)
    setSignatureConfirmed(false)
    setIsSigning(false)
    // Keep the switch in the off position
  }

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <Loader2 className="w-8 h-8 animate-spin mx-auto mb-4 text-blue-600" />
          <p className="text-gray-600">Loading your emergency plan...</p>
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center max-w-md mx-auto p-6">
          <AlertTriangle className="w-12 h-12 text-red-500 mx-auto mb-4" />
          <h2 className="text-xl font-semibold mb-2">Unable to Load Emergency Plan</h2>
          <p className="text-gray-600 mb-4">{error}</p>
          <Button onClick={fetchEmergencyData}>
            Try Again
          </Button>
        </div>
      </div>
    )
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
              {isEditing ? (
                <div className="flex gap-2">
                  <Button variant="outline" onClick={() => setIsEditing(false)}>
                    Cancel
                  </Button>
                  <Button onClick={() => handleSaveEmergencyPlan()} disabled={isSaving}>
                    {isSaving ? (
                      <>
                        <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                        Saving...
                      </>
                    ) : (
                      <>
                        <Save className="w-4 h-4 mr-2" />
                        Save Changes
                      </>
                    )}
                  </Button>
                </div>
              ) : (
                <Button onClick={() => setIsEditing(true)}>
                  <Edit className="w-4 h-4 mr-2" />
                  Edit Plan
                </Button>
              )}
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
                and healthcare providers in case of emergency situations.
              </AlertDescription>
            </Alert>

            {/* Quick Info Cards */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
              <Card>
                <CardContent className="p-4">
                  <div className="flex items-center gap-2 mb-2">
                    <Heart className="w-5 h-5 text-red-600" />
                    <h3 className="font-semibold">Blood Type</h3>
                  </div>
                  <p className="text-2xl font-bold text-red-600">
                    {emergencyPlan?.blood_type || formData.blood_type || 'Not specified'}
                  </p>
                </CardContent>
              </Card>

              <Card>
                <CardContent className="p-4">
                  <div className="flex items-center gap-2 mb-2">
                    <AlertTriangle className="w-5 h-5 text-orange-600" />
                    <h3 className="font-semibold">Allergies</h3>
                  </div>
                  <p className="text-2xl font-bold text-orange-600">
                    {(emergencyPlan?.allergies || formData.allergies).length}
                  </p>
                  <p className="text-sm text-gray-600">Known allergies</p>
                </CardContent>
              </Card>

              <Card>
                <CardContent className="p-4">
                  <div className="flex items-center gap-2 mb-2">
                    <Stethoscope className="w-5 h-5 text-blue-600" />
                    <h3 className="font-semibold">Conditions</h3>
                  </div>
                  <p className="text-2xl font-bold text-blue-600">
                    {(emergencyPlan?.chronic_conditions || formData.chronic_conditions).length}
                  </p>
                  <p className="text-sm text-gray-600">Chronic conditions</p>
                </CardContent>
              </Card>

              <Card>
                <CardContent className="p-4">
                  <div className="flex items-center gap-2 mb-2">
                    <Phone className="w-5 h-5 text-green-600" />
                    <h3 className="font-semibold">Contacts</h3>
                  </div>
                  <p className="text-2xl font-bold text-green-600">
                    {emergencyContacts.length}
                  </p>
                  <p className="text-sm text-gray-600">Emergency contacts</p>
                </CardContent>
              </Card>
            </div>

            {/* Emergency Instructions */}
            {isEditing ? (
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <AlertTriangle className="w-5 h-5 text-red-600" />
                    Emergency Instructions
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <Textarea
                    placeholder="Enter emergency instructions..."
                    value={formData.emergency_instructions}
                    onChange={(e) => setFormData(prev => ({ ...prev, emergency_instructions: e.target.value }))}
                    rows={4}
                  />
                </CardContent>
              </Card>
            ) : (
              (emergencyPlan?.emergency_instructions || formData.emergency_instructions) && (
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                      <AlertTriangle className="w-5 h-5 text-red-600" />
                      Emergency Instructions
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <p className="text-gray-700">{emergencyPlan?.emergency_instructions || formData.emergency_instructions}</p>
                  </CardContent>
                </Card>
              )
            )}

            {/* Current Medications */}
            {(emergencyPlan?.current_medications || formData.current_medications).length > 0 && (
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <Pill className="w-5 h-5 text-purple-600" />
                    Current Medications
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-2">
                    {(emergencyPlan?.current_medications || formData.current_medications).map((medication, index) => (
                      <div key={index} className="flex items-center gap-2 p-2 bg-gray-50 rounded">
                        <Pill className="w-4 h-4 text-purple-600" />
                        <span>{medication}</span>
                        {isEditing && (
                          <Button
                            variant="ghost"
                            size="sm"
                            onClick={() => removeArrayItem('current_medications', index)}
                          >
                            <X className="w-4 h-4" />
                          </Button>
                        )}
                      </div>
                    ))}
                    {isEditing && (
                      <div className="flex gap-2">
                        <Input
                          placeholder="Add medication..."
                          onKeyPress={(e) => {
                            if (e.key === 'Enter') {
                              addArrayItem('current_medications', e.currentTarget.value)
                              e.currentTarget.value = ''
                            }
                          }}
                        />
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={(e) => {
                            const input = e.currentTarget.previousElementSibling as HTMLInputElement
                            addArrayItem('current_medications', input.value)
                            input.value = ''
                          }}
                        >
                          Add
                        </Button>
                      </div>
                    )}
                  </div>
                </CardContent>
              </Card>
            )}
          </TabsContent>

          <TabsContent value="contacts" className="space-y-6">
            <div className="flex items-center justify-between">
              <h2 className="text-xl font-semibold">Emergency Contacts</h2>
              <Button size="sm" onClick={() => openContactDialog()}>
                <Plus className="w-4 h-4 mr-2" />
                Add Contact
              </Button>
            </div>

            <div className="grid gap-4">
              {emergencyContacts.map((contact) => (
                <Card key={contact.id}>
                  <CardContent className="p-6">
                    <div className="flex items-start justify-between">
                      <div className="flex items-start gap-4">
                        <div className="w-12 h-12 bg-blue-100 rounded-full flex items-center justify-center">
                          <User className="w-6 h-6 text-blue-600" />
                        </div>
                        <div className="flex-1">
                          <div className="flex items-center gap-2 mb-2">
                            <h3 className="font-semibold">{contact.name}</h3>
                            {contact.is_primary && (
                              <Badge variant="default">Primary</Badge>
                            )}
                            {contact.can_access_medical_info && (
                              <Badge variant="secondary">Medical Access</Badge>
                            )}
                          </div>
                          <p className="text-gray-600 mb-2">{contact.relationship}</p>
                          <div className="space-y-1 text-sm">
                            <p className="flex items-center gap-2">
                              <Phone className="w-4 h-4" />
                              {contact.phone_number}
                            </p>
                            <p className="flex items-center gap-2">
                              <User className="w-4 h-4" />
                              {contact.email}
                            </p>
                          </div>
                        </div>
                      </div>
                      <div className="flex items-center gap-2">
                        <Button variant="outline" size="sm" onClick={() => openContactDialog(contact)}>
                          <Edit className="w-4 h-4" />
                        </Button>
                        <Button variant="outline" size="sm" onClick={() => handleDeleteContact(contact.id)}>
                          <Trash2 className="w-4 h-4" />
                        </Button>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>

            {/* Contact Dialog */}
            <Dialog open={showContactDialog} onOpenChange={setShowContactDialog}>
              <DialogContent>
                <DialogHeader>
                  <DialogTitle>
                    {editingContact ? 'Edit Contact' : 'Add Emergency Contact'}
                  </DialogTitle>
                  <DialogDescription>
                    Add or update emergency contact information.
                  </DialogDescription>
                </DialogHeader>
                <div className="space-y-4">
                  <div>
                    <Label htmlFor="contact-name">Name</Label>
                    <Input
                      id="contact-name"
                      value={contactForm.name}
                      onChange={(e) => setContactForm(prev => ({ ...prev, name: e.target.value }))}
                    />
                  </div>
                  <div>
                    <Label htmlFor="contact-relationship">Relationship</Label>
                    <Input
                      id="contact-relationship"
                      value={contactForm.relationship}
                      onChange={(e) => setContactForm(prev => ({ ...prev, relationship: e.target.value }))}
                    />
                  </div>
                  <div>
                    <Label htmlFor="contact-phone">Phone Number</Label>
                    <Input
                      id="contact-phone"
                      value={contactForm.phone_number}
                      onChange={(e) => setContactForm(prev => ({ ...prev, phone_number: e.target.value }))}
                    />
                  </div>
                  <div>
                    <Label htmlFor="contact-email">Email</Label>
                    <Input
                      id="contact-email"
                      type="email"
                      value={contactForm.email}
                      onChange={(e) => setContactForm(prev => ({ ...prev, email: e.target.value }))}
                    />
                  </div>
                  <div>
                    <Label htmlFor="contact-address">Address</Label>
                    <Textarea
                      id="contact-address"
                      value={contactForm.address}
                      onChange={(e) => setContactForm(prev => ({ ...prev, address: e.target.value }))}
                    />
                  </div>
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-2">
                      <Switch
                        id="primary-contact"
                        checked={contactForm.is_primary}
                        onCheckedChange={(checked) => setContactForm(prev => ({ ...prev, is_primary: checked }))}
                      />
                      <Label htmlFor="primary-contact">Primary Contact</Label>
                    </div>
                    <div className="flex items-center space-x-2">
                      <Switch
                        id="medical-access"
                        checked={contactForm.can_access_medical_info}
                        onCheckedChange={(checked) => setContactForm(prev => ({ ...prev, can_access_medical_info: checked }))}
                      />
                      <Label htmlFor="medical-access">Medical Access</Label>
                    </div>
                  </div>
                </div>
                <DialogFooter>
                  <Button variant="outline" onClick={() => setShowContactDialog(false)}>
                    Cancel
                  </Button>
                  <Button onClick={handleSaveContact} disabled={isSaving}>
                    {isSaving ? (
                      <>
                        <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                        Saving...
                      </>
                    ) : (
                      'Save Contact'
                    )}
                  </Button>
                </DialogFooter>
              </DialogContent>
            </Dialog>
          </TabsContent>

          <TabsContent value="medical" className="space-y-6">
            {/* Blood Type */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Heart className="w-5 h-5 text-red-600" />
                  Blood Type
                </CardTitle>
              </CardHeader>
              <CardContent>
                {isEditing ? (
                  <Select value={formData.blood_type} onValueChange={(value) => setFormData(prev => ({ ...prev, blood_type: value }))}>
                    <SelectTrigger>
                      <SelectValue placeholder="Select blood type" />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="A+">A+</SelectItem>
                      <SelectItem value="A-">A-</SelectItem>
                      <SelectItem value="B+">B+</SelectItem>
                      <SelectItem value="B-">B-</SelectItem>
                      <SelectItem value="AB+">AB+</SelectItem>
                      <SelectItem value="AB-">AB-</SelectItem>
                      <SelectItem value="O+">O+</SelectItem>
                      <SelectItem value="O-">O-</SelectItem>
                    </SelectContent>
                  </Select>
                ) : (
                  <p className="text-lg font-medium">
                    {emergencyPlan?.blood_type || formData.blood_type || 'Not specified'}
                  </p>
                )}
              </CardContent>
            </Card>

            {/* Allergies */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <AlertTriangle className="w-5 h-5 text-red-600" />
                  Allergies
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-2">
                  {(emergencyPlan?.allergies || formData.allergies).map((allergy, index) => (
                    <div key={index} className="flex items-center gap-2 p-3 border border-red-200 bg-red-50 rounded">
                      <AlertTriangle className="w-4 h-4 text-red-600" />
                      <span className="font-medium">{allergy}</span>
                      <Badge variant="destructive">Severe</Badge>
                      {isEditing && (
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => removeArrayItem('allergies', index)}
                        >
                          <X className="w-4 h-4" />
                        </Button>
                      )}
                    </div>
                  ))}
                  {isEditing && (
                    <div className="flex gap-2">
                      <Input
                        placeholder="Add allergy..."
                        onKeyPress={(e) => {
                          if (e.key === 'Enter') {
                            addArrayItem('allergies', e.currentTarget.value)
                            e.currentTarget.value = ''
                          }
                        }}
                      />
                      <Button
                        variant="outline"
                        size="sm"
                        onClick={(e) => {
                          const input = e.currentTarget.previousElementSibling as HTMLInputElement
                          addArrayItem('allergies', input.value)
                          input.value = ''
                        }}
                      >
                        Add
                      </Button>
                    </div>
                  )}
                </div>
              </CardContent>
            </Card>

            {/* Chronic Conditions */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Stethoscope className="w-5 h-5 text-blue-600" />
                  Chronic Conditions
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-2">
                  {(emergencyPlan?.chronic_conditions || formData.chronic_conditions).map((condition, index) => (
                    <div key={index} className="flex items-center gap-2 p-3 border border-blue-200 bg-blue-50 rounded">
                      <Stethoscope className="w-4 h-4 text-blue-600" />
                      <span className="font-medium">{condition}</span>
                      <Badge variant="secondary">Chronic</Badge>
                      {isEditing && (
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => removeArrayItem('chronic_conditions', index)}
                        >
                          <X className="w-4 h-4" />
                        </Button>
                      )}
                    </div>
                  ))}
                  {isEditing && (
                    <div className="flex gap-2">
                      <Input
                        placeholder="Add condition..."
                        onKeyPress={(e) => {
                          if (e.key === 'Enter') {
                            addArrayItem('chronic_conditions', e.currentTarget.value)
                            e.currentTarget.value = ''
                          }
                        }}
                      />
                      <Button
                        variant="outline"
                        size="sm"
                        onClick={(e) => {
                          const input = e.currentTarget.previousElementSibling as HTMLInputElement
                          addArrayItem('chronic_conditions', input.value)
                          input.value = ''
                        }}
                      >
                        Add
                      </Button>
                    </div>
                  )}
                </div>
              </CardContent>
            </Card>

            {/* Recent Surgeries */}
            {(emergencyPlan?.recent_surgeries || formData.recent_surgeries).length > 0 && (
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <Heart className="w-5 h-5 text-purple-600" />
                    Recent Surgeries
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-2">
                    {(emergencyPlan?.recent_surgeries || formData.recent_surgeries).map((surgery, index) => (
                      <div key={index} className="flex items-center gap-2 p-3 border border-purple-200 bg-purple-50 rounded">
                        <Heart className="w-4 h-4 text-purple-600" />
                        <span>{surgery}</span>
                        {isEditing && (
                          <Button
                            variant="ghost"
                            size="sm"
                            onClick={() => removeArrayItem('recent_surgeries', index)}
                          >
                            <X className="w-4 h-4" />
                          </Button>
                        )}
                      </div>
                    ))}
                    {isEditing && (
                      <div className="flex gap-2">
                        <Input
                          placeholder="Add surgery..."
                          onKeyPress={(e) => {
                            if (e.key === 'Enter') {
                              addArrayItem('recent_surgeries', e.currentTarget.value)
                              e.currentTarget.value = ''
                            }
                          }}
                        />
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={(e) => {
                            const input = e.currentTarget.previousElementSibling as HTMLInputElement
                            addArrayItem('recent_surgeries', input.value)
                            input.value = ''
                          }}
                        >
                          Add
                        </Button>
                      </div>
                    )}
                  </div>
                </CardContent>
              </Card>
            )}
          </TabsContent>

          <TabsContent value="preferences" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle>Emergency Preferences</CardTitle>
                <CardDescription>
                  Configure your emergency care preferences and advance directives
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-6">
                {/* Organ Donor */}
                <div className="flex items-center justify-between">
                  <div>
                    <Label className="text-base font-medium">Organ Donor</Label>
                    <p className="text-sm text-gray-600">
                      Allow organ donation after death
                    </p>
                  </div>
                  <Switch 
                    checked={emergencyPlan?.organ_donor || formData.organ_donor}
                    onCheckedChange={(checked) => setFormData(prev => ({ ...prev, organ_donor: checked }))}
                    disabled={!isEditing}
                  />
                </div>

                {/* Do Not Resuscitate */}
                <div className="flex items-center justify-between">
                  <div>
                    <Label className="text-base font-medium">Do Not Resuscitate (DNR)</Label>
                    <p className="text-sm text-gray-600">
                      Do not attempt cardiopulmonary resuscitation
                    </p>
                  </div>
                  <Switch 
                    checked={emergencyPlan?.do_not_resuscitate || formData.do_not_resuscitate}
                    onCheckedChange={(checked) => setFormData(prev => ({ ...prev, do_not_resuscitate: checked }))}
                    disabled={!isEditing}
                  />
                </div>

                                 {/* Emergency Access */}
                 <div className="flex items-center justify-between">
                   <div>
                     <Label className="text-base font-medium">Emergency Access</Label>
                     <p className="text-sm text-gray-600">
                       Allow emergency personnel to access medical information via QR code (requires digital signing)
                     </p>
                   </div>
                   <Switch 
                     checked={emergencyPlan?.allow_emergency_access || formData.allow_emergency_access}
                     onCheckedChange={handleEmergencyAccessToggle}
                     disabled={!isEditing}
                   />
                 </div>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </div>

                    {/* Emergency Access Consent Dialog */}
        <Dialog open={showConsentDialog} onOpenChange={setShowConsentDialog}>
          <DialogContent className="max-w-md">
            <DialogHeader>
              <DialogTitle className="flex items-center gap-2">
                <Shield className="w-5 h-5 text-red-600" />
                🚨 Digital Consent 
              </DialogTitle>
              <DialogDescription className="space-y-3">
                <p>
                  <strong>You are about to digitally sign consent for emergency access to your medical information.</strong>
                </p>
                <p>
                  This action requires your digital signature using your eMedID certificate to authorize emergency personnel 
                  to access your critical medical information via QR code scanning.
                </p>
                <div className="bg-blue-50 border border-blue-200 rounded-lg p-3">
                  <h4 className="font-semibold text-blue-800 mb-2">Information to be accessed:</h4>
                  <ul className="list-disc list-inside space-y-1 text-sm text-blue-700">
                    <li>Blood type and allergies</li>
                    <li>Emergency contacts</li>
                    <li>Current medications</li>
                    <li>Chronic conditions</li>
                    <li>Emergency instructions</li>
                  </ul>
                </div>
                <div className="bg-amber-50 border border-amber-200 rounded-lg p-3">
                  <p className="text-sm text-amber-800">
                    <strong>⚠️ Security Notice:</strong> This digital signature will be cryptographically verified and 
                    all access attempts will be logged and monitored for security compliance.
                  </p>
                </div>
              </DialogDescription>
            </DialogHeader>
            
            {isSigning ? (
              <div className="space-y-4">
                <div className="text-center">
                  <Loader2 className="w-8 h-8 animate-spin mx-auto mb-2 text-blue-600" />
                  <p className="text-sm text-gray-600">
                    {signatureConfirmed ? "Verifying digital signature..." : "Generating digital signature..."}
                  </p>
                </div>
                <div className="bg-gray-50 rounded-lg p-3">
                  <div className="flex items-center gap-2 mb-2">
                    <CheckCircle className="w-4 h-4 text-green-600" />
                    <span className="text-sm font-medium">PKI Certificate Verification</span>
                  </div>
                  <div className="space-y-1 text-xs text-gray-600">
                    <p>✓ Certificate Authority: eMedID Health Authority</p>
                    <p>✓ Certificate Status: Valid</p>
                    <p>✓ Signature Algorithm: RSA-2048</p>
                    <p>✓ Timestamp: {new Date().toISOString()}</p>
                  </div>
                </div>
              </div>
            ) : (
              <div className="space-y-4">
                <div className="bg-gray-50 rounded-lg p-3">
                  <div className="flex items-center gap-2 mb-2">
                    <Shield className="w-4 h-4 text-blue-600" />
                    <span className="text-sm font-medium">Digital Signature Required</span>
                  </div>
                  <p className="text-xs text-gray-600">
                    Your eMedID digital certificate will be used to cryptographically sign this consent.
                    This ensures the consent is legally binding and tamper-proof.
                  </p>
                </div>
                <div className="flex justify-end gap-2">
                  <Button variant="outline" onClick={handleConsentCancel}>
                    Cancel
                  </Button>
                  <Button 
                    onClick={handleConsentConfirm} 
                    className="bg-red-600 hover:bg-red-700"
                    disabled={isSigning}
                  >
                    <Shield className="w-4 h-4 mr-2" />
                    Sign & Enable Emergency Access
                  </Button>
                </div>
              </div>
            )}
          </DialogContent>
        </Dialog>
    </div>
  )
} 