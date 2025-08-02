'use client'

import { useState } from 'react'
import { useRouter } from 'next/navigation'
import Link from 'next/link'
import { ArrowLeft, Shield, CheckCircle, AlertCircle } from 'lucide-react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'
import { Breadcrumb } from '@/components/ui/breadcrumb'
import { getBreadcrumbs } from '@/lib/breadcrumbs'

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8000'

export default function PinSetupPage() {
  const [pin, setPin] = useState('')
  const [confirmPin, setConfirmPin] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState(false)
  const router = useRouter()

  const handlePinChange = (value: string) => {
    // Only allow 6 digits
    const numericValue = value.replace(/\D/g, '')
    if (numericValue.length <= 6) {
      setPin(numericValue)
    }
  }

  const handleConfirmPinChange = (value: string) => {
    // Only allow 6 digits
    const numericValue = value.replace(/\D/g, '')
    if (numericValue.length <= 6) {
      setConfirmPin(numericValue)
    }
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setIsLoading(true)
    setError('')

    // Validate PIN
    if (pin.length !== 6) {
      setError('PIN must be exactly 6 digits')
      setIsLoading(false)
      return
    }

    if (pin !== confirmPin) {
      setError('PINs do not match')
      setIsLoading(false)
      return
    }

    // Check for common patterns
    if (pin === '000000' || pin === '111111' || pin === '123456') {
      setError('Please choose a more secure PIN')
      setIsLoading(false)
      return
    }

    try {
      const response = await fetch(`${API_BASE_URL}/api/users/set-pin/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
        },
        body: JSON.stringify({ pin }),
      })

      const data = await response.json()

      if (data.success) {
        setSuccess(true)
        setTimeout(() => {
          router.push('/auth/role-selection')
        }, 2000)
      } else {
        setError(data.error || 'Failed to set PIN')
      }
    } catch (error) {
      setError('Network error. Please try again.')
    } finally {
      setIsLoading(false)
    }
  }

  if (success) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 to-green-50">
        <div className="flex flex-col items-center justify-center p-4 min-h-screen">
          <div className="w-full max-w-md text-center">
            <div className="w-16 h-16 bg-green-600 rounded-full flex items-center justify-center mx-auto mb-4">
              <CheckCircle className="w-8 h-8 text-white" />
            </div>
            <h1 className="text-2xl font-bold text-gray-900 mb-2">PIN Set Successfully!</h1>
            <p className="text-gray-600 mb-4">
              Your 6-digit PIN has been set up. You can now use your eMedID + PIN for daily logins.
            </p>
            <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-6">
              <h3 className="font-semibold text-blue-900 mb-2">Next Steps:</h3>
              <ul className="text-sm text-blue-800 space-y-1">
                <li>• You'll be redirected to role selection</li>
                <li>• Choose your primary role to continue</li>
                <li>• Access your dashboard</li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-green-50">
      {/* Breadcrumb */}
      <div className="bg-white/80 backdrop-blur-sm border-b">
        <div className="container mx-auto px-4 py-2">
          <Breadcrumb items={getBreadcrumbs('pinSetup')} />
        </div>
      </div>

      <div className="flex flex-col items-center justify-center p-4 min-h-[calc(100vh-60px)]">
        <div className="w-full max-w-md">
          <div className="text-center mb-8">
            <Link href="/auth/login" className="inline-flex items-center text-blue-600 hover:text-blue-700 mb-4">
              <ArrowLeft className="w-4 h-4 mr-2" />
              Back to Login
            </Link>
            <div className="w-16 h-16 bg-blue-600 rounded-full flex items-center justify-center mx-auto mb-4">
              <Shield className="w-8 h-8 text-white" />
            </div>
            <h1 className="text-2xl font-bold text-gray-900">Set Up Your PIN</h1>
            <p className="text-gray-600">Create a 6-digit PIN for secure daily access</p>
            
            <Badge variant="secondary" className="mt-2">
              Security Setup
            </Badge>
          </div>

          {/* Security Info */}
          <Alert className="mb-6">
            <Shield className="h-4 w-4" />
            <AlertDescription>
              <strong>Security Note:</strong> Your PIN will be used for daily logins with your eMedID. 
              Choose a memorable but secure 6-digit number.
            </AlertDescription>
          </Alert>

          {/* Error Alert */}
          {error && (
            <Alert className="mb-6" variant="destructive">
              <AlertCircle className="h-4 w-4" />
              <AlertDescription>{error}</AlertDescription>
            </Alert>
          )}

          <Card>
            <CardHeader>
              <CardTitle>PIN Setup</CardTitle>
              <CardDescription>
                Create a 6-digit PIN for secure access to your health records
              </CardDescription>
            </CardHeader>
            <CardContent>
              <form onSubmit={handleSubmit} className="space-y-4">
                <div>
                  <label htmlFor="pin" className="block text-sm font-medium text-gray-700 mb-2">
                    Enter 6-digit PIN
                  </label>
                  <Input
                    id="pin"
                    type="password"
                    value={pin}
                    onChange={(e) => handlePinChange(e.target.value)}
                    placeholder="Enter 6 digits"
                    maxLength={6}
                    className="text-center text-lg tracking-widest"
                    required
                  />
                  <p className="text-xs text-gray-500 mt-1">
                    Use only numbers (0-9)
                  </p>
                </div>

                <div>
                  <label htmlFor="confirmPin" className="block text-sm font-medium text-gray-700 mb-2">
                    Confirm PIN
                  </label>
                  <Input
                    id="confirmPin"
                    type="password"
                    value={confirmPin}
                    onChange={(e) => handleConfirmPinChange(e.target.value)}
                    placeholder="Re-enter 6 digits"
                    maxLength={6}
                    className="text-center text-lg tracking-widest"
                    required
                  />
                </div>

                {/* PIN Strength Indicator */}
                {pin.length === 6 && (
                  <div className="p-3 bg-gray-50 rounded-lg">
                    <h4 className="text-sm font-medium text-gray-700 mb-2">PIN Strength:</h4>
                    <div className="flex space-x-1">
                      {[...Array(6)].map((_, i) => (
                        <div
                          key={i}
                          className={`h-2 flex-1 rounded ${
                            i < pin.length
                              ? pin === confirmPin && confirmPin.length === 6
                                ? 'bg-green-500'
                                : 'bg-yellow-500'
                              : 'bg-gray-200'
                          }`}
                        />
                      ))}
                    </div>
                    <p className="text-xs text-gray-500 mt-1">
                      {pin === confirmPin && confirmPin.length === 6
                        ? '✅ PINs match'
                        : pin.length === 6
                        ? '⚠️ PINs do not match'
                        : 'Enter 6 digits'}
                    </p>
                  </div>
                )}

                <Button
                  type="submit"
                  className="w-full"
                  disabled={isLoading || pin.length !== 6 || confirmPin.length !== 6 || pin !== confirmPin}
                >
                  {isLoading ? 'Setting PIN...' : 'Set PIN'}
                </Button>
              </form>

              <div className="mt-6 p-4 bg-blue-50 border border-blue-200 rounded-lg">
                <h4 className="font-medium text-blue-900 mb-2">PIN Security Tips:</h4>
                <ul className="text-sm text-blue-800 space-y-1">
                  <li>• Avoid sequential numbers (123456)</li>
                  <li>• Don't use repeated digits (000000)</li>
                  <li>• Choose something memorable but not obvious</li>
                  <li>• Keep your PIN private and secure</li>
                </ul>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  )
} 