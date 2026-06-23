"use client"

import { useState } from "react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Badge } from "@/components/ui/badge"
import { Alert, AlertDescription } from "@/components/ui/alert"
import { AlertTriangle, QrCode, Fingerprint, Heart, Activity, Clock, Shield, Phone, Loader2 } from "lucide-react"
import QRScanner from "@/components/QRScanner"
import EmergencyPatientInfo from "@/components/EmergencyPatientInfo"
import { apiService } from "@/lib/api"
import { toast } from "@/hooks/use-toast"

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

export default function EmergencyAccess() {
  const [accessMethod, setAccessMethod] = useState<"qr" | "biometric" | null>(null)
  const [showScanner, setShowScanner] = useState(false)
  const [patientData, setPatientData] = useState<EmergencyPatientInfo | null>(null)
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [manualFaydaId, setManualFaydaId] = useState("")

  const handleQRScan = async (qrData: string) => {
    try {
      setIsLoading(true)
      setError(null)
      setShowScanner(false)

      // Parse the QR data to extract Fayda ID
      const faydaId = extractFaydaIdFromQR(qrData)
      
      if (!faydaId) {
        throw new Error("Invalid Fayda ID QR code")
      }

      // Get emergency patient info
      const response = await apiService.getEmergencyAccessByFayda(faydaId)
      
      if (response.success && (response as any).patient_info) {
        setPatientData((response as any).patient_info)
        toast({
          title: "Emergency Access Granted",
          description: `Access granted for ${(response as any).patient_info.patient_name}`,
        })
      } else {
        throw new Error((response as any).error || "Failed to access emergency information")
      }
    } catch (error) {
      console.error('Emergency access error:', error)
      setError(error instanceof Error ? error.message : "Failed to access emergency information")
      toast({
        title: "Access Denied",
        description: error instanceof Error ? error.message : "Failed to access emergency information",
        variant: "destructive",
      })
    } finally {
      setIsLoading(false)
    }
  }

  const handleManualFaydaId = async () => {
    if (!manualFaydaId.trim()) {
      setError("Please enter a Fayda ID")
      return
    }

    try {
      setIsLoading(true)
      setError(null)

      // Validate Fayda ID first
      const validateResponse = await apiService.validateFaydaId({
        fayda_id: manualFaydaId.trim(),
        accessor_id: "emergency_personnel",
        location: "Emergency Room",
        reason: "Manual emergency access"
      })

      console.log("Validate Fayda ID Response:", validateResponse);

      if (!validateResponse || !validateResponse.success) {
        throw new new Error((validateResponse && (validateResponse as any).error) || "Invalid Fayda ID or no response from server");
      }

      if (!validateResponse.data.consent_granted) {
        throw new Error("Emergency access not enabled by patient")
      }

      // Get emergency patient info
      const response = await apiService.getEmergencyAccessByFayda(manualFaydaId.trim())
      
      if (response.success && (response as any).data && (response as any).data.patient_info) {
        setPatientData((response as any).data.patient_info)
        toast({
          title: "Emergency Access Granted",
          description: `Access granted for ${(response as any).patient_info.patient_name}`,
        })
      } else {
        throw new Error((response as any).error || "Failed to access emergency information")
      }
    } catch (error) {
      console.error('Emergency access error:', error)
      setError(error instanceof Error ? error.message : "Failed to access emergency information")
      toast({
        title: "Access Denied",
        description: error instanceof Error ? error.message : "Failed to access emergency information",
        variant: "destructive",
      })
    } finally {
      setIsLoading(false)
    }
  }

  const extractFaydaIdFromQR = (qrData: string): string | null => {
    try {
      // Split the string by colons
      const parts = qrData.split(':');
  
      // Find the index of the part that starts with 'A'
      const faydaIdIndex = parts.findIndex(part => part.startsWith('A'));
  
      // If 'A' is found, and there's a value after it
      if (faydaIdIndex !== -1 && faydaIdIndex + 1 < parts.length) {
        // The Fayda ID is the part following 'A'
        let faydaId = parts[faydaIdIndex + 1];
        
        // Find the index of 'D' to correctly slice the ID
        const dIndex = parts.findIndex(part => part.startsWith('D'));
        if (dIndex !== -1) {
          faydaId = parts.slice(faydaIdIndex + 1, dIndex).join(':');
        }
        
        return faydaId;
      }
  
      return null;
    } catch {
      return null;
    }
  }

  const handleCallContact = (contact: EmergencyContact) => {
    // In a real app, this would initiate a phone call
    // For now, we'll just show a toast
    toast({
      title: "Calling Contact",
      description: `Initiating call to ${contact.name} at ${contact.phone_number}`,
    })
  }

  const handlePrintInfo = () => {
    if (patientData) {
      window.print()
      toast({
        title: "Printing",
        description: "Printing emergency patient information",
      })
    }
  }

  const handleShareInfo = () => {
    if (patientData) {
      // In a real app, this would share the information
      toast({
        title: "Sharing",
        description: "Sharing emergency patient information",
      })
    }
  }

  const handleEmergencyAccess = (method: "qr" | "biometric") => {
    setAccessMethod(method)
    if (method === "qr") {
      setShowScanner(true)
    } else {
      // Biometric access would be implemented here
      toast({
        title: "Biometric Access",
        description: "Biometric access not implemented yet",
      })
    }
  }

  const resetAccess = () => {
    setAccessMethod(null)
    setPatientData(null)
    setError(null)
    setManualFaydaId("")
    setShowScanner(false)
  }

  return (
    <div className="min-h-screen bg-red-50">
      {/* Emergency Header */}
      <div className="bg-red-600 text-white shadow-lg">
        <div className="container mx-auto px-4 py-6">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <div className="w-12 h-12 bg-white rounded-full flex items-center justify-center">
                <AlertTriangle className="w-6 h-6 text-red-600" />
              </div>
              <div>
                <h1 className="text-2xl font-bold">EMERGENCY ACCESS</h1>
                <p className="text-red-100">Critical Care Medical Records Access</p>
              </div>
            </div>
            <div className="text-right">
              <div className="text-sm text-red-100">Emergency Hotline</div>
              <div className="text-lg font-bold">939</div>
            </div>
          </div>
        </div>
      </div>

      <div className="container mx-auto px-4 py-6 max-w-4xl">
        {!patientData ? (
          <div className="space-y-6">
            {/* Error Display */}
            {error && (
              <Alert variant="destructive">
                <AlertTriangle className="h-4 w-4" />
                <AlertDescription>{error}</AlertDescription>
              </Alert>
            )}

            {/* QR Scanner */}
            {showScanner ? (
              <QRScanner
                onScan={handleQRScan}
                onError={(error) => setError(error)}
                onClose={() => setShowScanner(false)}
              />
            ) : (
              <>
                {/* Emergency Access Methods */}
                <Card className="border-red-200">
                  <CardHeader>
                    <CardTitle className="text-red-700">Emergency Patient Access</CardTitle>
                    <CardDescription>Select access method for critical care situations</CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div className="grid md:grid-cols-2 gap-6">
                      <Button
                        variant={accessMethod === "qr" ? "default" : "outline"}
                        className="h-32 flex-col gap-4"
                        onClick={() => handleEmergencyAccess("qr")}
                        disabled={isLoading}
                      >
                        <QrCode className="w-12 h-12" />
                        <div className="text-center">
                          <div className="font-semibold">QR Code Access</div>
                          <div className="text-sm opacity-70">Scan patient's Fayda ID card</div>
                        </div>
                      </Button>

                      <Button
                        variant={accessMethod === "biometric" ? "default" : "outline"}
                        className="h-32 flex-col gap-4"
                        onClick={() => handleEmergencyAccess("biometric")}
                        disabled={isLoading}
                      >
                        <Fingerprint className="w-12 h-12" />
                        <div className="text-center">
                          <div className="font-semibold">Biometric Fallback</div>
                          <div className="text-sm opacity-70">Fingerprint or facial recognition</div>
                        </div>
                      </Button>
                    </div>

                    {isLoading && (
                      <div className="mt-6 text-center">
                        <Loader2 className="w-8 h-8 animate-spin mx-auto mb-2 text-blue-600" />
                        <div className="text-blue-600 mb-2">Accessing emergency medical records...</div>
                        <div className="text-sm text-gray-600">This access is being logged for security purposes</div>
                      </div>
                    )}
                  </CardContent>
                </Card>

                {/* Manual Fayda ID Entry */}
                <Card className="border-orange-200">
                  <CardHeader>
                    <CardTitle className="text-orange-700">Manual Fayda ID Entry</CardTitle>
                    <CardDescription>Enter Fayda ID manually if QR scanning is not available</CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div className="flex gap-4">
                      <Input
                        placeholder="Enter Fayda ID"
                        value={manualFaydaId}
                        onChange={(e) => setManualFaydaId(e.target.value)}
                        className="flex-1"
                        disabled={isLoading}
                      />
                      <Button 
                        onClick={handleManualFaydaId} 
                        disabled={isLoading || !manualFaydaId.trim()}
                      >
                        {isLoading ? (
                          <>
                            <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                            Accessing...
                          </>
                        ) : (
                          'Access'
                        )}
                      </Button>
                    </div>
                  </CardContent>
                </Card>

                {/* Emergency Protocols */}
                <Card>
                  <CardHeader>
                    <CardTitle>Emergency Protocols</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-4">
                      <Alert>
                        <Shield className="h-4 w-4" />
                        <AlertDescription>
                          All emergency access attempts are logged and monitored for security compliance.
                        </AlertDescription>
                      </Alert>

                      <div className="grid md:grid-cols-2 gap-4 text-sm">
                        <div>
                          <h4 className="font-semibold mb-2">Access Guidelines:</h4>
                          <ul className="space-y-1 text-gray-600">
                            <li>• Only for life-threatening situations</li>
                            <li>• Healthcare provider verification required</li>
                            <li>• Patient consent required for access</li>
                            <li>• Access automatically expires in 24 hours</li>
                          </ul>
                        </div>
                        <div>
                          <h4 className="font-semibold mb-2">Available Information:</h4>
                          <ul className="space-y-1 text-gray-600">
                            <li>• Critical allergies and conditions</li>
                            <li>• Current medications</li>
                            <li>• Blood type and vital information</li>
                            <li>• Emergency contact details</li>
                          </ul>
                        </div>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              </>
            )}
          </div>
        ) : (
          <div className="space-y-6">
            {/* Emergency Patient Information */}
            <EmergencyPatientInfo
              patientInfo={patientData}
              onCallContact={handleCallContact}
              onPrintInfo={handlePrintInfo}
              onShareInfo={handleShareInfo}
            />

            {/* Reset Button */}
            <div className="text-center">
              <Button onClick={resetAccess} variant="outline">
                New Emergency Access
              </Button>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
