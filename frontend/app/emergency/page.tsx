"use client"

import { useState } from "react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Badge } from "@/components/ui/badge"
import { Alert, AlertDescription } from "@/components/ui/alert"
import { Breadcrumb } from "@/components/ui/breadcrumb"
import { AlertTriangle, QrCode, Fingerprint, Heart, Activity, Clock, Shield, Phone } from "lucide-react"
import { getBreadcrumbs } from "@/lib/breadcrumbs"

export default function EmergencyAccess() {
  const [accessMethod, setAccessMethod] = useState<"qr" | "biometric" | null>(null)
  const [patientData, setPatientData] = useState<any>(null)
  const [emergencyCode, setEmergencyCode] = useState("")

  const mockPatientData = {
    name: "John Doe",
    age: 45,
    bloodType: "O+",
    allergies: ["Penicillin", "Shellfish"],
    conditions: ["Hypertension", "Type 2 Diabetes"],
    medications: ["Lisinopril 10mg", "Metformin 500mg"],
    emergencyContact: "+251-911-123456",
    lastUpdated: "2024-01-15",
  }

  const handleEmergencyAccess = (method: "qr" | "biometric") => {
    setAccessMethod(method)
    // Simulate emergency access
    setTimeout(() => {
      setPatientData(mockPatientData)
    }, 2000)
  }

  return (
    <div className="min-h-screen bg-red-50">
      {/* Breadcrumb */}
      <div className="bg-white/80 backdrop-blur-sm border-b">
        <div className="container mx-auto px-4 py-2">
          <Breadcrumb items={getBreadcrumbs('emergency')} />
        </div>
      </div>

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
              <div className="text-lg font-bold">911</div>
            </div>
          </div>
        </div>
      </div>

      <div className="container mx-auto px-4 py-6 max-w-4xl">
        {!patientData ? (
          <div className="space-y-6">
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
                    disabled={accessMethod !== null}
                  >
                    <QrCode className="w-12 h-12" />
                    <div className="text-center">
                      <div className="font-semibold">QR Code Access</div>
                      <div className="text-sm opacity-70">Scan patient's emergency QR</div>
                    </div>
                  </Button>

                  <Button
                    variant={accessMethod === "biometric" ? "default" : "outline"}
                    className="h-32 flex-col gap-4"
                    onClick={() => handleEmergencyAccess("biometric")}
                    disabled={accessMethod !== null}
                  >
                    <Fingerprint className="w-12 h-12" />
                    <div className="text-center">
                      <div className="font-semibold">Biometric Fallback</div>
                      <div className="text-sm opacity-70">Fingerprint or facial recognition</div>
                    </div>
                  </Button>
                </div>

                {accessMethod && (
                  <div className="mt-6 text-center">
                    <div className="animate-pulse text-blue-600 mb-2">Accessing emergency medical records...</div>
                    <div className="text-sm text-gray-600">This access is being logged for security purposes</div>
                  </div>
                )}
              </CardContent>
            </Card>

            {/* Manual Emergency Code */}
            <Card className="border-orange-200">
              <CardHeader>
                <CardTitle className="text-orange-700">Manual Emergency Code</CardTitle>
                <CardDescription>Enter emergency access code if available</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="flex gap-4">
                  <Input
                    placeholder="Enter emergency access code"
                    value={emergencyCode}
                    onChange={(e) => setEmergencyCode(e.target.value)}
                    className="flex-1"
                  />
                  <Button variant="outline">Access</Button>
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
                        <li>• Patient consent assumed in emergencies</li>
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
          </div>
        ) : (
          <div className="space-y-6">
            {/* Patient Critical Information */}
            <Alert className="border-red-200 bg-red-50">
              <AlertTriangle className="h-4 w-4" />
              <AlertDescription className="text-red-800">
                <strong>EMERGENCY ACCESS GRANTED</strong> - This session is being monitored and will expire in 24 hours.
              </AlertDescription>
            </Alert>

            {/* Critical Info Cards */}
            <div className="grid md:grid-cols-3 gap-6">
              <Card className="border-red-200">
                <CardHeader className="pb-2">
                  <CardTitle className="text-lg text-red-700">CRITICAL ALERTS</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-2">
                    <div className="flex items-center gap-2">
                      <AlertTriangle className="w-4 h-4 text-red-600" />
                      <span className="font-semibold">Allergies:</span>
                    </div>
                    {patientData.allergies.map((allergy: string, index: number) => (
                      <Badge key={index} variant="destructive" className="mr-1">
                        {allergy}
                      </Badge>
                    ))}
                  </div>
                </CardContent>
              </Card>

              <Card className="border-blue-200">
                <CardHeader className="pb-2">
                  <CardTitle className="text-lg text-blue-700">VITAL INFO</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-2">
                    <div>
                      <strong>Blood Type:</strong> {patientData.bloodType}
                    </div>
                    <div>
                      <strong>Age:</strong> {patientData.age}
                    </div>
                    <div className="flex items-center gap-2">
                      <Phone className="w-4 h-4" />
                      <span>{patientData.emergencyContact}</span>
                    </div>
                  </div>
                </CardContent>
              </Card>

              <Card className="border-green-200">
                <CardHeader className="pb-2">
                  <CardTitle className="text-lg text-green-700">CONDITIONS</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-1">
                    {patientData.conditions.map((condition: string, index: number) => (
                      <div key={index} className="flex items-center gap-2">
                        <Heart className="w-4 h-4 text-green-600" />
                        <span className="text-sm">{condition}</span>
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>
            </div>

            {/* Current Medications */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Activity className="w-5 h-5" />
                  Current Medications
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="grid md:grid-cols-2 gap-4">
                  {patientData.medications.map((medication: string, index: number) => (
                    <div key={index} className="border rounded-lg p-3 bg-blue-50">
                      <div className="font-medium">{medication}</div>
                      <div className="text-sm text-gray-600">Active prescription</div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>

            {/* Session Info */}
            <Card className="border-orange-200">
              <CardHeader>
                <CardTitle className="flex items-center gap-2 text-orange-700">
                  <Clock className="w-5 h-5" />
                  Emergency Session Information
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="grid md:grid-cols-2 gap-4 text-sm">
                  <div>
                    <strong>Patient:</strong> {patientData.name}
                  </div>
                  <div>
                    <strong>Access Method:</strong> {accessMethod === "qr" ? "QR Code" : "Biometric"}
                  </div>
                  <div>
                    <strong>Session Started:</strong> {new Date().toLocaleString()}
                  </div>
                  <div>
                    <strong>Data Last Updated:</strong> {patientData.lastUpdated}
                  </div>
                </div>
                <Alert className="mt-4">
                  <Clock className="h-4 w-4" />
                  <AlertDescription>
                    This emergency access session will automatically expire in 23 hours and 58 minutes.
                  </AlertDescription>
                </Alert>
              </CardContent>
            </Card>
          </div>
        )}
      </div>
    </div>
  )
}
