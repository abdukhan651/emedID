"use client"

import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { 
  Heart, 
  AlertTriangle, 
  Phone, 
  User, 
  Pill, 
  Activity, 
  Clock, 
  Shield,
  PhoneCall,
  Printer,
  Share2
} from 'lucide-react'

interface EmergencyContact {
  name: string
  relationship: string
  phone_number: string
  email: string
  is_primary: boolean
}

interface EmergencyPatientInfo {
  fayda_id: string
  patient_name: string
  blood_type: string
  allergies: string[]
  chronic_conditions: string[]
  current_medications: string[]
  emergency_contacts: EmergencyContact[]
  emergency_instructions: string
  do_not_resuscitate: boolean
  organ_donor: boolean
  recent_surgeries: string[]
  consent_granted: boolean
  access_timestamp: string
}

interface EmergencyPatientInfoProps {
  patientInfo: EmergencyPatientInfo
  onCallContact: (contact: EmergencyContact) => void
  onPrintInfo: () => void
  onShareInfo: () => void
}

export default function EmergencyPatientInfo({ 
  patientInfo, 
  onCallContact, 
  onPrintInfo, 
  onShareInfo 
}: EmergencyPatientInfoProps) {
  const primaryContact = patientInfo.emergency_contacts.find(c => c.is_primary)
  const secondaryContacts = patientInfo.emergency_contacts.filter(c => !c.is_primary)

  return (
    <div className="space-y-6">
      {/* Emergency Access Alert */}
      <Alert className="border-red-200 bg-red-50">
        <Shield className="h-4 w-4" />
        <AlertDescription className="text-red-800">
          <strong>🚨 EMERGENCY ACCESS GRANTED</strong> - This session is being monitored and will expire in 24 hours.
        </AlertDescription>
      </Alert>

      {/* Patient Basic Info */}
      <Card className="border-blue-200">
        <CardHeader>
          <CardTitle className="flex items-center gap-2 text-blue-700">
            <User className="w-5 h-5" />
            Patient Information
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid md:grid-cols-2 gap-4">
            <div>
              <strong>Name:</strong> {patientInfo.patient_name}
            </div>

            <div>
              <strong>Blood Type:</strong> {patientInfo.blood_type || 'Not specified'}
            </div>
            <div>
              <strong>Access Time:</strong> {new Date(patientInfo.access_timestamp).toLocaleString()}
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Critical Alerts */}
      <div className="grid md:grid-cols-2 gap-6">
        <Card className="border-red-200">
          <CardHeader className="pb-2">
            <CardTitle className="text-lg text-red-700 flex items-center gap-2">
              <AlertTriangle className="w-5 h-5" />
              CRITICAL ALERTS
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {patientInfo.allergies.length > 0 && (
                <div>
                  <div className="font-semibold mb-2">Allergies:</div>
                  <div className="flex flex-wrap gap-1">
                    {patientInfo.allergies.map((allergy, index) => (
                      <Badge key={index} variant="destructive">
                        {allergy}
                      </Badge>
                    ))}
                  </div>
                </div>
              )}
              
              {patientInfo.do_not_resuscitate && (
                <Alert variant="destructive">
                  <AlertTriangle className="h-4 w-4" />
                  <AlertDescription>
                    <strong>DO NOT RESUSCITATE (DNR)</strong> - Patient has requested no resuscitation
                  </AlertDescription>
                </Alert>
              )}
            </div>
          </CardContent>
        </Card>

        {/* Emergency Contacts */}
        <Card className="border-green-200">
          <CardHeader className="pb-2">
            <CardTitle className="text-lg text-green-700 flex items-center gap-2">
              <Phone className="w-5 h-5" />
              EMERGENCY CONTACTS
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {primaryContact && (
                <div className="border border-green-200 rounded-lg p-3 bg-green-50">
                  <div className="flex items-center justify-between">
                    <div>
                      <div className="font-semibold">{primaryContact.name}</div>
                      <div className="text-sm text-gray-600">{primaryContact.relationship}</div>
                      <div className="text-sm">{primaryContact.phone_number}</div>
                    </div>
                    <Button 
                      size="sm" 
                      onClick={() => onCallContact(primaryContact)}
                      className="bg-green-600 hover:bg-green-700"
                    >
                      <PhoneCall className="w-4 h-4 mr-1" />
                      Call
                    </Button>
                  </div>
                </div>
              )}
              
              {secondaryContacts.map((contact, index) => (
                <div key={index} className="border rounded-lg p-3">
                  <div className="flex items-center justify-between">
                    <div>
                      <div className="font-semibold">{contact.name}</div>
                      <div className="text-sm text-gray-600">{contact.relationship}</div>
                      <div className="text-sm">{contact.phone_number}</div>
                    </div>
                    <Button 
                      size="sm" 
                      variant="outline"
                      onClick={() => onCallContact(contact)}
                    >
                      <PhoneCall className="w-4 h-4 mr-1" />
                      Call
                    </Button>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Medical Information */}
      <div className="grid md:grid-cols-2 gap-6">
        {/* Chronic Conditions */}
        <Card className="border-blue-200">
          <CardHeader className="pb-2">
            <CardTitle className="text-lg text-blue-700 flex items-center gap-2">
              <Activity className="w-5 h-5" />
              CHRONIC CONDITIONS
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-2">
              {patientInfo.chronic_conditions.length > 0 ? (
                patientInfo.chronic_conditions.map((condition, index) => (
                  <div key={index} className="flex items-center gap-2">
                    <Heart className="w-4 h-4 text-blue-600" />
                    <span className="text-sm">{condition}</span>
                  </div>
                ))
              ) : (
                <p className="text-sm text-gray-500">No chronic conditions recorded</p>
              )}
            </div>
          </CardContent>
        </Card>

        {/* Current Medications */}
        <Card className="border-purple-200">
          <CardHeader className="pb-2">
            <CardTitle className="text-lg text-purple-700 flex items-center gap-2">
              <Pill className="w-5 h-5" />
              CURRENT MEDICATIONS
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-2">
              {patientInfo.current_medications.length > 0 ? (
                patientInfo.current_medications.map((medication, index) => (
                  <div key={index} className="flex items-center gap-2">
                    <Pill className="w-4 h-4 text-purple-600" />
                    <span className="text-sm">{medication}</span>
                  </div>
                ))
              ) : (
                <p className="text-sm text-gray-500">No current medications recorded</p>
              )}
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Emergency Instructions */}
      {patientInfo.emergency_instructions && (
        <Card className="border-orange-200">
          <CardHeader>
            <CardTitle className="text-lg text-orange-700 flex items-center gap-2">
              <AlertTriangle className="w-5 h-5" />
              EMERGENCY INSTRUCTIONS
            </CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-gray-700">{patientInfo.emergency_instructions}</p>
          </CardContent>
        </Card>
      )}

      {/* Recent Surgeries */}
      {patientInfo.recent_surgeries.length > 0 && (
        <Card className="border-indigo-200">
          <CardHeader>
            <CardTitle className="text-lg text-indigo-700 flex items-center gap-2">
              <Heart className="w-5 h-5" />
              RECENT SURGERIES
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-2">
              {patientInfo.recent_surgeries.map((surgery, index) => (
                <div key={index} className="flex items-center gap-2">
                  <Heart className="w-4 h-4 text-indigo-600" />
                  <span className="text-sm">{surgery}</span>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}

      {/* Quick Actions */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Clock className="w-5 h-5" />
            Quick Actions
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex gap-2">
            <Button onClick={onPrintInfo} variant="outline">
              <Printer className="w-4 h-4 mr-2" />
              Print Info
            </Button>
            <Button onClick={onShareInfo} variant="outline">
              <Share2 className="w-4 h-4 mr-2" />
              Share Info
            </Button>
            {primaryContact && (
              <Button 
                onClick={() => onCallContact(primaryContact)}
                className="bg-green-600 hover:bg-green-700"
              >
                <PhoneCall className="w-4 h-4 mr-2" />
                Call Primary Contact
              </Button>
            )}
          </div>
        </CardContent>
      </Card>

      {/* Session Info */}
      <Card className="border-orange-200">
        <CardHeader>
          <CardTitle className="text-lg text-orange-700 flex items-center gap-2">
            <Clock className="w-5 h-5" />
            Emergency Session Information
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid md:grid-cols-2 gap-4 text-sm">
            <div>
              <strong>Patient:</strong> {patientInfo.patient_name}
            </div>

            <div>
              <strong>Access Method:</strong> QR Code Scan
            </div>
            <div>
              <strong>Session Started:</strong> {new Date(patientInfo.access_timestamp).toLocaleString()}
            </div>
            <div>
              <strong>Consent Status:</strong> 
              <Badge variant={patientInfo.consent_granted ? "default" : "destructive"} className="ml-2">
                {patientInfo.consent_granted ? "Granted" : "Denied"}
              </Badge>
            </div>
            <div>
              <strong>Organ Donor:</strong> 
              <Badge variant={patientInfo.organ_donor ? "default" : "secondary"} className="ml-2">
                {patientInfo.organ_donor ? "Yes" : "No"}
              </Badge>
            </div>
          </div>
          <Alert className="mt-4">
            <Clock className="h-4 w-4" />
            <AlertDescription>
              This emergency access session will automatically expire in 24 hours.
            </AlertDescription>
          </Alert>
        </CardContent>
      </Card>
    </div>
  )
} 