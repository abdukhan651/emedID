"use client"

import { useState, useEffect } from "react"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Alert, AlertDescription } from "@/components/ui/alert"
import { Badge } from "@/components/ui/badge"
import { Breadcrumb } from "@/components/ui/breadcrumb"
import { Fingerprint, Smartphone, Shield, ArrowLeft, AlertCircle, CheckCircle } from "lucide-react"
import Link from "next/link"
import { useRouter, useSearchParams } from "next/navigation"
import { FaydaAuth } from "@/lib/fayda-auth"
import { getBreadcrumbs } from "@/lib/breadcrumbs"

export default function LoginPage() {
  const [isLoading, setIsLoading] = useState(false)
  const [isDemoMode, setIsDemoMode] = useState(false)
  const [defaultTab, setDefaultTab] = useState("biometric")
  const [showDemoAlert, setShowDemoAlert] = useState(false)
  const router = useRouter()
  const searchParams = useSearchParams()

  useEffect(() => {
    // Check if we're in demo mode
    const isLocalhost = window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1'
    setIsDemoMode(isLocalhost)

    // Get mode from URL params
    const mode = searchParams.get('mode')
    if (mode === 'fayda') {
      setDefaultTab("fayda")
      // Auto-trigger Fayda login in production
      if (!isLocalhost) {
        handleFaydaLogin()
      } else {
        setShowDemoAlert(true)
      }
    } else if (mode === 'biometric') {
      setDefaultTab("biometric")
      setShowDemoAlert(true)
    }
  }, [searchParams])

  const handleBiometricLogin = async () => {
    setIsLoading(true)
    // Simulate biometric authentication
    setTimeout(() => {
      setIsLoading(false)
      router.push("/auth/role-selection")
    }, 2000)
  }

  const handleFaydaLogin = async () => {
    setIsLoading(true)
    try {
      if (isDemoMode) {
        // In demo mode, show alert and fallback to biometric
        setShowDemoAlert(true)
        setTimeout(() => {
          setIsLoading(false)
          setDefaultTab("biometric")
        }, 1000)
      } else {
        // In production, redirect to Fayda OIDC
        FaydaAuth.redirectToFayda()
      }
    } catch (error) {
      console.error('Fayda login error:', error)
      setIsLoading(false)
      setShowDemoAlert(true)
      setDefaultTab("biometric")
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-green-50">
      {/* Breadcrumb */}
      <div className="bg-white/80 backdrop-blur-sm border-b">
        <div className="container mx-auto px-4 py-2">
          <Breadcrumb items={getBreadcrumbs('login')} />
        </div>
      </div>

      <div className="flex flex-col items-center justify-center p-4 min-h-[calc(100vh-60px)]">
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
          
          {isDemoMode && (
            <Badge variant="secondary" className="mt-2">
              Demo Mode
            </Badge>
          )}
        </div>

        {/* Demo Alert */}
        {showDemoAlert && isDemoMode && (
          <Alert className="mb-6">
            <AlertCircle className="h-4 w-4" />
            <AlertDescription>
              <strong>Demo Mode:</strong> Fayda OIDC is not available in demo. Using biometric authentication for demonstration.
            </AlertDescription>
          </Alert>
        )}

        <Card>
          <CardHeader>
            <CardTitle>Authentication</CardTitle>
            <CardDescription>Choose your preferred login method</CardDescription>
          </CardHeader>
          <CardContent>
            <Tabs defaultValue={defaultTab} className="space-y-4">
              <TabsList className="grid w-full grid-cols-2">
                <TabsTrigger value="biometric" className="flex items-center gap-2">
                  <Fingerprint className="w-4 h-4" />
                  Biometric
                </TabsTrigger>
                <TabsTrigger value="fayda" className="flex items-center gap-2">
                  <Shield className="w-4 h-4" />
                  Fayda ID
                </TabsTrigger>
              </TabsList>

              <TabsContent value="biometric" className="space-y-4">
                <div className="text-center py-8">
                  <Fingerprint className="w-24 h-24 text-blue-600 mx-auto mb-4" />
                  <h3 className="text-lg font-semibold mb-2">Biometric Login</h3>
                  <p className="text-gray-600 mb-6">Use your fingerprint or face recognition</p>
                  
                  <div className="space-y-3 mb-6">
                    <div className="flex items-center justify-center gap-2 text-sm text-gray-500">
                      <CheckCircle className="w-4 h-4 text-green-500" />
                      <span>Secure biometric verification</span>
                    </div>
                    <div className="flex items-center justify-center gap-2 text-sm text-gray-500">
                      <CheckCircle className="w-4 h-4 text-green-500" />
                      <span>Works offline</span>
                    </div>
                    <div className="flex items-center justify-center gap-2 text-sm text-gray-500">
                      <CheckCircle className="w-4 h-4 text-green-500" />
                      <span>Instant access</span>
                    </div>
                  </div>
                  
                  <Button onClick={handleBiometricLogin} disabled={isLoading} className="w-full">
                    {isLoading ? (
                      <div className="flex items-center gap-2">
                        <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                        Authenticating...
                      </div>
                    ) : (
                      "Authenticate with Biometric"
                    )}
                  </Button>
                </div>
              </TabsContent>

              <TabsContent value="fayda" className="space-y-4">
                <div className="text-center py-8">
                  <Shield className="w-24 h-24 text-blue-600 mx-auto mb-4" />
                  <h3 className="text-lg font-semibold mb-2">Fayda OIDC Login</h3>
                  <p className="text-gray-600 mb-6">Authenticate securely with your Fayda ID</p>
                  
                  <div className="space-y-3 mb-6">
                    <div className="flex items-center justify-center gap-2 text-sm text-gray-500">
                      <CheckCircle className="w-4 h-4 text-green-500" />
                      <span>Government-verified identity</span>
                    </div>
                    <div className="flex items-center justify-center gap-2 text-sm text-gray-500">
                      <CheckCircle className="w-4 h-4 text-green-500" />
                      <span>Secure OIDC protocol</span>
                    </div>
                    <div className="flex items-center justify-center gap-2 text-sm text-gray-500">
                      <CheckCircle className="w-4 h-4 text-green-500" />
                      <span>Real-time verification</span>
                    </div>
                  </div>
                  
                  <Button onClick={handleFaydaLogin} disabled={isLoading} className="w-full">
                    {isLoading ? (
                      <div className="flex items-center gap-2">
                        <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                        {isDemoMode ? "Demo Mode - Redirecting..." : "Connecting to Fayda..."}
                      </div>
                    ) : (
                      isDemoMode ? "Demo: Try Fayda (Fallback to Biometric)" : "Login with Fayda"
                    )}
                  </Button>
                  
                  {isDemoMode && (
                    <p className="text-xs text-gray-500 mt-2">
                      In demo mode, this will fallback to biometric authentication
                    </p>
                  )}
                </div>
              </TabsContent>
            </Tabs>
          </CardContent>
        </Card>
      </div>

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
