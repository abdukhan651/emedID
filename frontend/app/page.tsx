"use client"

import { useState, useEffect } from "react"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Badge } from "@/components/ui/badge"
import { Breadcrumb } from "@/components/ui/breadcrumb"
import { Globe, Shield, Users, Activity, Fingerprint, AlertCircle, CheckCircle, ArrowRight } from "lucide-react"
import Link from "next/link"
import { useRouter } from "next/navigation"
import { getBreadcrumbs } from "@/lib/breadcrumbs"

export default function WelcomePage() {
  const [selectedLanguage, setSelectedLanguage] = useState("english")
  const [isDemoMode, setIsDemoMode] = useState(false)
  const [isLoading, setIsLoading] = useState(false)
  const router = useRouter()

  // Detect demo mode (for hackathon)
  useEffect(() => {
    // Check if we're in demo mode (localhost or specific environment)
    const isLocalhost = window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1'
    setIsDemoMode(isLocalhost)
  }, [])

  const languages = [
    { value: "english", label: "English", flag: "🇺🇸" },
    { value: "amharic", label: "አማርኛ", flag: "🇪🇹" },
    { value: "oromo", label: "Afaan Oromo", flag: "🇪🇹" },
  ]

  const features = [
    {
      icon: Shield,
      title: "Government-Verified Identity",
      description: "Secure authentication with Fayda OIDC and biometric verification",
      highlight: true,
    },
    {
      icon: Users,
      title: "Multi-Role Healthcare Access",
      description: "Patients, doctors, nurses, and administrators with role-based permissions",
    },
    {
      icon: Activity,
      title: "AI-Powered Health Insights",
      description: "Smart symptom checking, medication alerts, and predictive analytics",
    },
    {
      icon: Globe,
      title: "Offline-First Design",
      description: "Works in rural areas with sync capabilities and low connectivity",
    },
  ]

  const handleFaydaLogin = async () => {
    setIsLoading(true)
    try {
      // Try Fayda OIDC first
      if (isDemoMode) {
        // In demo mode, show a message and fallback to biometric
        setTimeout(() => {
          setIsLoading(false)
          router.push("/auth/login?mode=biometric")
        }, 1000)
      } else {
        // In production, redirect to Fayda OIDC
        router.push("/auth/login?mode=fayda")
      }
    } catch (error) {
      console.error('Fayda login error:', error)
      setIsLoading(false)
      // Fallback to biometric
      router.push("/auth/login?mode=biometric")
    }
  }

  const handleDemoLogin = () => {
    setIsLoading(true)
    setTimeout(() => {
      setIsLoading(false)
      router.push("/auth/login?mode=biometric")
    }, 500)
  }

  const handleEmergencyAccess = () => {
    router.push("/emergency")
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-green-50">
      {/* Breadcrumb */}
      <div className="bg-white/80 backdrop-blur-sm border-b">
        <div className="container mx-auto px-4 py-2">
          <Breadcrumb items={getBreadcrumbs('home')} />
        </div>
      </div>

      {/* Demo Mode Banner */}
      {isDemoMode && (
        <div className="bg-yellow-100 border-b border-yellow-200">
          <div className="container mx-auto px-4 py-2">
            <div className="flex items-center justify-center gap-2 text-yellow-800">
              <AlertCircle className="w-4 h-4" />
              <span className="text-sm font-medium">Demo Mode - Using Biometric Authentication</span>
            </div>
          </div>
        </div>
      )}

      <div className="container mx-auto px-4 py-8">
        {/* Header */}
        <div className="text-center mb-12">
          <div className="flex items-center justify-center mb-6">
            <div className="w-20 h-20 bg-gradient-to-br from-blue-600 to-blue-700 rounded-full flex items-center justify-center shadow-lg">
              <Shield className="w-10 h-10 text-white" />
            </div>
          </div>
          <h1 className="text-5xl font-bold text-gray-900 mb-4">eMedID</h1>
          <p className="text-xl text-gray-600 mb-4">Secure Digital Health Identity System</p>
          <p className="text-sm text-gray-500 mb-8">Powered by VeriFayda & Government of Ethiopia</p>

          {/* Language Selector */}
          <div className="flex items-center justify-center gap-2 mb-8">
            <Globe className="w-5 h-5 text-gray-500" />
            <Select value={selectedLanguage} onValueChange={setSelectedLanguage}>
              <SelectTrigger className="w-48">
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                {languages.map((lang) => (
                  <SelectItem key={lang.value} value={lang.value}>
                    <span className="flex items-center gap-2">
                      <span>{lang.flag}</span>
                      <span>{lang.label}</span>
                    </span>
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>
        </div>

        {/* Features Grid */}
        <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6 mb-12">
          {features.map((feature, index) => (
            <Card key={index} className={`text-center transition-all duration-200 hover:shadow-lg ${feature.highlight ? 'ring-2 ring-blue-200 bg-blue-50' : ''}`}>
              <CardHeader>
                <div className={`w-12 h-12 ${feature.highlight ? 'bg-blue-600' : 'bg-gray-100'} rounded-full flex items-center justify-center mx-auto mb-4`}>
                  <feature.icon className={`w-6 h-6 ${feature.highlight ? 'text-white' : 'text-gray-600'}`} />
                </div>
                <CardTitle className="text-lg flex items-center justify-center gap-2">
                  {feature.title}
                  {feature.highlight && <Badge variant="secondary" className="text-xs">New</Badge>}
                </CardTitle>
              </CardHeader>
              <CardContent>
                <CardDescription className="text-sm leading-relaxed">{feature.description}</CardDescription>
              </CardContent>
            </Card>
          ))}
        </div>

        {/* Primary Action Buttons */}
        <div className="text-center space-y-6 mb-12">
          <div className="space-y-4">
            <div className="space-x-4">
              <Button 
                size="lg" 
                className="bg-blue-600 hover:bg-blue-700 px-8 py-3 text-lg font-semibold shadow-lg"
                onClick={handleFaydaLogin}
                disabled={isLoading}
              >
                {isLoading ? (
                  <div className="flex items-center gap-2">
                    <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                    {isDemoMode ? "Starting Demo..." : "Connecting to Fayda..."}
                  </div>
                ) : (
                  <div className="flex items-center gap-2">
                    <Shield className="w-5 h-5" />
                    {isDemoMode ? "Start Demo Login" : "Login with Fayda ID"}
                    <ArrowRight className="w-4 h-4" />
                  </div>
                )}
              </Button>
              
              {isDemoMode && (
                <Button 
                  size="lg" 
                  variant="outline" 
                  className="px-8 py-3 text-lg"
                  onClick={handleDemoLogin}
                  disabled={isLoading}
                >
                  <Fingerprint className="w-5 h-5 mr-2" />
                  Quick Demo
                </Button>
              )}
            </div>
            
            <div className="flex items-center justify-center gap-4 text-sm text-gray-500">
              <div className="flex items-center gap-1">
                <CheckCircle className="w-4 h-4 text-green-500" />
                <span>Government Verified</span>
              </div>
              <div className="flex items-center gap-1">
                <CheckCircle className="w-4 h-4 text-green-500" />
                <span>Biometric Secure</span>
              </div>
              <div className="flex items-center gap-1">
                <CheckCircle className="w-4 h-4 text-green-500" />
                <span>HIPAA Compliant</span>
              </div>
            </div>
          </div>
        </div>

        {/* Quick Access */}
        <div className="text-center space-y-6">
          <div>
            <h3 className="text-lg font-semibold mb-4">Quick Access</h3>
            <div className="flex justify-center gap-4 flex-wrap">
              <Button 
                variant="destructive" 
                size="lg"
                onClick={handleEmergencyAccess}
                className="px-6"
              >
                🚨 Emergency Access
              </Button>
              <Link href="/pharmacy">
                <Button variant="secondary" size="lg" className="px-6">
                  💊 Pharmacy Portal
                </Button>
              </Link>
            </div>
          </div>
        </div>

        {/* Footer */}
        <footer className="mt-16 pt-8 border-t border-gray-200">
          <div className="text-center space-y-4">
            <div className="flex justify-center gap-6 text-sm text-gray-500">
              <Link href="/privacy" className="hover:text-blue-600">Privacy Policy</Link>
              <Link href="/terms" className="hover:text-blue-600">Terms of Service</Link>
              <Link href="/contact" className="hover:text-blue-600">Contact Support</Link>
              <Link href="/about" className="hover:text-blue-600">About eMedID</Link>
            </div>
            <p className="text-xs text-gray-400">
              © 2024 eMedID - Ethiopian Digital Health Identity System. 
              Developed for the Government of Ethiopia.
            </p>
          </div>
        </footer>
      </div>
    </div>
  )
}
