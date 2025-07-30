"use client"

import { useState } from "react"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Globe, Shield, Users, Activity } from "lucide-react"
import Link from "next/link"

export default function WelcomePage() {
  const [selectedLanguage, setSelectedLanguage] = useState("english")

  const languages = [
    { value: "english", label: "English", flag: "🇺🇸" },
    { value: "amharic", label: "አማርኛ", flag: "🇪🇹" },
    { value: "oromo", label: "Afaan Oromo", flag: "🇪🇹" },
  ]

  const features = [
    {
      icon: Shield,
      title: "Secure Health Records",
      description: "Biometric authentication and encrypted data storage",
    },
    {
      icon: Users,
      title: "Multi-Role Access",
      description: "Patients, doctors, nurses, and administrators",
    },
    {
      icon: Activity,
      title: "AI-Powered Insights",
      description: "Smart symptom checking and medication alerts",
    },
    {
      icon: Globe,
      title: "Offline Support",
      description: "Works in rural areas with sync capabilities",
    },
  ]

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-green-50">
      <div className="container mx-auto px-4 py-8">
        {/* Header */}
        <div className="text-center mb-12">
          <div className="flex items-center justify-center mb-6">
            <div className="w-16 h-16 bg-blue-600 rounded-full flex items-center justify-center">
              <Shield className="w-8 h-8 text-white" />
            </div>
          </div>
          <h1 className="text-4xl font-bold text-gray-900 mb-4">eMedID</h1>
          <p className="text-xl text-gray-600 mb-8">Secure Digital Health Identity System</p>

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
            <Card key={index} className="text-center">
              <CardHeader>
                <feature.icon className="w-12 h-12 text-blue-600 mx-auto mb-4" />
                <CardTitle className="text-lg">{feature.title}</CardTitle>
              </CardHeader>
              <CardContent>
                <CardDescription>{feature.description}</CardDescription>
              </CardContent>
            </Card>
          ))}
        </div>

        {/* Action Buttons */}
        <div className="text-center space-y-4">
          <div className="space-x-4">
            <Link href="/auth/login">
              <Button size="lg" className="bg-blue-600 hover:bg-blue-700">
                Login with Fayda ID
              </Button>
            </Link>
            <Link href="/auth/register">
              <Button size="lg" variant="outline">
                Register New Account
              </Button>
            </Link>
          </div>
          <p className="text-sm text-gray-500">Secure biometric authentication powered by VeriFayda</p>
        </div>

        {/* Quick Access */}
        <div className="mt-16 text-center">
          <h3 className="text-lg font-semibold mb-4">Quick Access</h3>
          <div className="flex justify-center gap-4 flex-wrap">
            <Link href="/emergency">
              <Button variant="destructive">Emergency Access</Button>
            </Link>
            <Link href="/pharmacy">
              <Button variant="secondary">Pharmacy Portal</Button>
            </Link>
            <Link href="/admin">
              <Button variant="outline">Admin Dashboard</Button>
            </Link>
          </div>
        </div>
      </div>
    </div>
  )
}
