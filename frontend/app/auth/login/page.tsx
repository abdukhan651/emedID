"use client"

import { useState } from "react"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Alert, AlertDescription } from "@/components/ui/alert"
import { Fingerprint, Smartphone, Shield, ArrowLeft } from "lucide-react"
import Link from "next/link"
import { useRouter } from "next/navigation"

export default function LoginPage() {
  const [faydaId, setFaydaId] = useState("")
  const [otp, setOtp] = useState("")
  const [isLoading, setIsLoading] = useState(false)
  const [showOtp, setShowOtp] = useState(false)
  const router = useRouter()

  const handleBiometricLogin = async () => {
    setIsLoading(true)
    // Simulate biometric authentication
    setTimeout(() => {
      setIsLoading(false)
      router.push("/dashboard/patient")
    }, 2000)
  }

  const handleFaydaLogin = async () => {
    if (!faydaId) return
    setIsLoading(true)
    // Simulate Fayda ID verification
    setTimeout(() => {
      setIsLoading(false)
      setShowOtp(true)
    }, 1500)
  }

  const handleOtpVerification = async () => {
    if (!otp) return
    setIsLoading(true)
    setTimeout(() => {
      setIsLoading(false)
      router.push("/auth/role-selection")
    }, 1000)
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-green-50 flex items-center justify-center p-4">
      <div className="w-full max-w-md">
        <div className="text-center mb-8">
          <Link href="/" className="inline-flex items-center text-blue-600 hover:text-blue-700 mb-4">
            <ArrowLeft className="w-4 h-4 mr-2" />
            Back to Home
          </Link>
          <div className="w-16 h-16 bg-blue-600 rounded-full flex items-center justify-center mx-auto mb-4">
            <Shield className="w-8 h-8 text-white" />
          </div>
          <h1 className="text-2xl font-bold text-gray-900">Login to eMedID</h1>
          <p className="text-gray-600">Secure access to your health records</p>
        </div>

        <Card>
          <CardHeader>
            <CardTitle>Authentication</CardTitle>
            <CardDescription>Choose your preferred login method</CardDescription>
          </CardHeader>
          <CardContent>
            <Tabs defaultValue="biometric" className="space-y-4">
              <TabsList className="grid w-full grid-cols-2">
                <TabsTrigger value="biometric">Biometric</TabsTrigger>
                <TabsTrigger value="fayda">Fayda ID</TabsTrigger>
              </TabsList>

              <TabsContent value="biometric" className="space-y-4">
                <div className="text-center py-8">
                  <Fingerprint className="w-24 h-24 text-blue-600 mx-auto mb-4" />
                  <h3 className="text-lg font-semibold mb-2">Biometric Login</h3>
                  <p className="text-gray-600 mb-6">Use your fingerprint or face recognition</p>
                  <Button onClick={handleBiometricLogin} disabled={isLoading} className="w-full">
                    {isLoading ? "Authenticating..." : "Authenticate with Biometric"}
                  </Button>
                </div>
              </TabsContent>

              <TabsContent value="fayda" className="space-y-4">
                {!showOtp ? (
                  <div className="space-y-4">
                    <div>
                      <Label htmlFor="fayda-id">Fayda ID</Label>
                      <Input
                        id="fayda-id"
                        placeholder="Enter your Fayda ID"
                        value={faydaId}
                        onChange={(e) => setFaydaId(e.target.value)}
                      />
                    </div>
                    <Button onClick={handleFaydaLogin} disabled={isLoading || !faydaId} className="w-full">
                      {isLoading ? "Verifying..." : "Send OTP"}
                    </Button>
                  </div>
                ) : (
                  <div className="space-y-4">
                    <Alert>
                      <Smartphone className="h-4 w-4" />
                      <AlertDescription>OTP sent to your registered mobile number</AlertDescription>
                    </Alert>
                    <div>
                      <Label htmlFor="otp">Enter OTP</Label>
                      <Input
                        id="otp"
                        placeholder="6-digit OTP"
                        value={otp}
                        onChange={(e) => setOtp(e.target.value)}
                        maxLength={6}
                      />
                    </div>
                    <Button onClick={handleOtpVerification} disabled={isLoading || otp.length !== 6} className="w-full">
                      {isLoading ? "Verifying..." : "Verify OTP"}
                    </Button>
                    <Button variant="outline" onClick={() => setShowOtp(false)} className="w-full">
                      Back to Fayda ID
                    </Button>
                  </div>
                )}
              </TabsContent>
            </Tabs>
          </CardContent>
        </Card>

        <div className="text-center mt-6">
          <p className="text-sm text-gray-600">
            Don't have an account?{" "}
            <Link href="/auth/register" className="text-blue-600 hover:underline">
              Register here
            </Link>
          </p>
        </div>
      </div>
    </div>
  )
}
