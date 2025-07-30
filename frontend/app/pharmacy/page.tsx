"use client"

import { useState } from "react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Badge } from "@/components/ui/badge"
import { Alert, AlertDescription } from "@/components/ui/alert"
import { Pill, QrCode, Scan, AlertTriangle, CheckCircle, Clock, Shield } from "lucide-react"

export default function PharmacyInterface() {
  const [scanResult, setScanResult] = useState<any>(null)
  const [isScanning, setIsScanning] = useState(false)

  const mockPrescription = {
    id: "RX-2024-001",
    patient: "John Doe",
    doctor: "Dr. Sarah Johnson",
    medications: [
      {
        name: "Lisinopril 10mg",
        quantity: 30,
        instructions: "Take once daily with food",
      },
      {
        name: "Metformin 500mg",
        quantity: 60,
        instructions: "Take twice daily with meals",
      },
    ],
    issueDate: "2024-01-15",
    validUntil: "2024-02-15",
    status: "valid",
  }

  const handleScan = () => {
    setIsScanning(true)
    // Simulate QR code scan
    setTimeout(() => {
      setIsScanning(false)
      setScanResult(mockPrescription)
    }, 2000)
  }

  const handleDispense = () => {
    // Mark as dispensed
    setScanResult({
      ...scanResult,
      status: "dispensed",
      dispensedAt: new Date().toISOString(),
    })
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white shadow-sm border-b">
        <div className="container mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <div className="w-10 h-10 bg-orange-600 rounded-full flex items-center justify-center">
                <Pill className="w-5 h-5 text-white" />
              </div>
              <div>
                <h1 className="text-xl font-semibold">Pharmacy Interface</h1>
                <p className="text-sm text-gray-600">MedCare Pharmacy - License #PH2024001</p>
              </div>
            </div>
            <Badge variant="outline" className="text-green-600">
              <Shield className="w-3 h-3 mr-1" />
              Verified Pharmacy
            </Badge>
          </div>
        </div>
      </div>

      <div className="container mx-auto px-4 py-6 max-w-4xl">
        <div className="space-y-6">
          {/* Scan Prescription */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <QrCode className="w-5 h-5" />
                Scan Prescription
              </CardTitle>
              <CardDescription>Scan QR code or barcode to retrieve secure prescription</CardDescription>
            </CardHeader>
            <CardContent>
              {!scanResult ? (
                <div className="text-center py-12">
                  <div className="w-24 h-24 border-2 border-dashed border-gray-300 rounded-lg flex items-center justify-center mx-auto mb-6">
                    {isScanning ? (
                      <div className="animate-spin">
                        <Scan className="w-8 h-8 text-blue-600" />
                      </div>
                    ) : (
                      <QrCode className="w-8 h-8 text-gray-400" />
                    )}
                  </div>
                  <h3 className="text-lg font-semibold mb-2">{isScanning ? "Scanning..." : "Ready to Scan"}</h3>
                  <p className="text-gray-600 mb-6">
                    {isScanning ? "Processing prescription data" : "Position QR code or barcode in scanner"}
                  </p>
                  <Button onClick={handleScan} disabled={isScanning} size="lg">
                    <Scan className="w-4 h-4 mr-2" />
                    {isScanning ? "Scanning..." : "Start Scan"}
                  </Button>
                </div>
              ) : (
                <div className="space-y-6">
                  {/* Prescription Details */}
                  <div className="border rounded-lg p-6">
                    <div className="flex items-center justify-between mb-4">
                      <h3 className="text-lg font-semibold">Prescription Details</h3>
                      <Badge
                        variant={
                          scanResult.status === "valid"
                            ? "default"
                            : scanResult.status === "dispensed"
                              ? "secondary"
                              : "destructive"
                        }
                      >
                        {scanResult.status}
                      </Badge>
                    </div>

                    <div className="grid md:grid-cols-2 gap-4 mb-6">
                      <div>
                        <p className="text-sm text-gray-600">Prescription ID</p>
                        <p className="font-medium">{scanResult.id}</p>
                      </div>
                      <div>
                        <p className="text-sm text-gray-600">Patient</p>
                        <p className="font-medium">{scanResult.patient}</p>
                      </div>
                      <div>
                        <p className="text-sm text-gray-600">Prescribing Doctor</p>
                        <p className="font-medium">{scanResult.doctor}</p>
                      </div>
                      <div>
                        <p className="text-sm text-gray-600">Issue Date</p>
                        <p className="font-medium">{scanResult.issueDate}</p>
                      </div>
                      <div>
                        <p className="text-sm text-gray-600">Valid Until</p>
                        <p className="font-medium">{scanResult.validUntil}</p>
                      </div>
                    </div>

                    {/* Medications */}
                    <div className="space-y-4">
                      <h4 className="font-semibold">Medications</h4>
                      {scanResult.medications.map((med: any, index: number) => (
                        <div key={index} className="border rounded-lg p-4 bg-gray-50">
                          <div className="flex items-center justify-between mb-2">
                            <h5 className="font-medium">{med.name}</h5>
                            <Badge variant="outline">Qty: {med.quantity}</Badge>
                          </div>
                          <p className="text-sm text-gray-600">{med.instructions}</p>
                        </div>
                      ))}
                    </div>
                  </div>

                  {/* Security Checks */}
                  <Alert>
                    <CheckCircle className="h-4 w-4" />
                    <AlertDescription>
                      Prescription verified successfully. No fraud indicators detected.
                    </AlertDescription>
                  </Alert>

                  {/* Action Buttons */}
                  <div className="flex gap-4">
                    {scanResult.status === "valid" ? (
                      <>
                        <Button onClick={handleDispense} className="flex-1">
                          <CheckCircle className="w-4 h-4 mr-2" />
                          Mark as Dispensed
                        </Button>
                        <Button variant="outline" onClick={() => setScanResult(null)}>
                          Scan Another
                        </Button>
                      </>
                    ) : scanResult.status === "dispensed" ? (
                      <>
                        <Alert className="flex-1">
                          <Clock className="h-4 w-4" />
                          <AlertDescription>
                            Prescription dispensed on {new Date(scanResult.dispensedAt).toLocaleString()}
                          </AlertDescription>
                        </Alert>
                        <Button variant="outline" onClick={() => setScanResult(null)}>
                          Scan Another
                        </Button>
                      </>
                    ) : (
                      <Alert variant="destructive" className="flex-1">
                        <AlertTriangle className="h-4 w-4" />
                        <AlertDescription>Invalid or expired prescription. Cannot dispense.</AlertDescription>
                      </Alert>
                    )}
                  </div>
                </div>
              )}
            </CardContent>
          </Card>

          {/* Fraud Detection */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-red-600">
                <AlertTriangle className="w-5 h-5" />
                Fraud Detection System
              </CardTitle>
              <CardDescription>Automated alerts for suspicious prescription activity</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                <div className="flex items-center justify-between p-4 border rounded-lg bg-green-50">
                  <div className="flex items-center gap-3">
                    <CheckCircle className="w-5 h-5 text-green-600" />
                    <div>
                      <h4 className="font-medium">System Status</h4>
                      <p className="text-sm text-gray-600">All security checks passed</p>
                    </div>
                  </div>
                  <Badge variant="outline" className="text-green-600">
                    Active
                  </Badge>
                </div>

                <div className="grid md:grid-cols-3 gap-4">
                  <div className="text-center p-4 border rounded-lg">
                    <div className="text-2xl font-bold text-green-600">0</div>
                    <p className="text-sm text-gray-600">Fraud Alerts Today</p>
                  </div>
                  <div className="text-center p-4 border rounded-lg">
                    <div className="text-2xl font-bold">47</div>
                    <p className="text-sm text-gray-600">Prescriptions Processed</p>
                  </div>
                  <div className="text-center p-4 border rounded-lg">
                    <div className="text-2xl font-bold text-blue-600">100%</div>
                    <p className="text-sm text-gray-600">Verification Rate</p>
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Manual Entry */}
          <Card>
            <CardHeader>
              <CardTitle>Manual Prescription Entry</CardTitle>
              <CardDescription>For prescriptions without QR codes (backup method)</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                <div className="grid md:grid-cols-2 gap-4">
                  <div>
                    <label className="text-sm font-medium">Prescription ID</label>
                    <Input placeholder="Enter prescription ID" />
                  </div>
                  <div>
                    <label className="text-sm font-medium">Patient Name</label>
                    <Input placeholder="Enter patient name" />
                  </div>
                </div>
                <Button variant="outline" className="w-full bg-transparent">
                  Verify Manual Entry
                </Button>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  )
}
