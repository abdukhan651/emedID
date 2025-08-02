"use client"

import { useEffect, useState } from "react"
import { useRouter, useSearchParams } from "next/navigation"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Alert, AlertDescription } from "@/components/ui/alert"
import { Button } from "@/components/ui/button"
import { Loader2, CheckCircle, XCircle, Shield } from "lucide-react"
import { FaydaAuth } from "@/lib/fayda-auth"

export default function CallbackPage() {
  const router = useRouter()
  const searchParams = useSearchParams()
  const [status, setStatus] = useState<'loading' | 'success' | 'error'>('loading')
  const [error, setError] = useState<string>('')

  useEffect(() => {
    handleCallback()
  }, [])

  const handleCallback = async () => {
    try {
      const code = searchParams.get('code')
      const state = searchParams.get('state')
      const error = searchParams.get('error')

      if (error) {
        setError(`Authentication error: ${error}`)
        setStatus('error')
        return
      }

      if (!code || !state) {
        setError('Missing authorization code or state')
        setStatus('error')
        return
      }

      // Handle the callback with our backend
      const result = await FaydaAuth.handleCallback(code, state)

      // Store tokens
      FaydaAuth.storeTokens(result.access_token, result.refresh_token)

      setStatus('success')

      // Check if user needs to set up PIN before redirecting
      setTimeout(async () => {
        try {
          const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8000'
          const pinCheckResponse = await fetch(`${API_BASE_URL}/api/users/my-emed-id/`, {
            headers: {
              'Authorization': `Bearer ${result.access_token}`,
              'Content-Type': 'application/json',
            },
          })
          
          if (pinCheckResponse.ok) {
            const pinData = await pinCheckResponse.json()
            console.log('PIN check after Fayda login:', pinData) // Debug log
            
            // If user doesn't have a PIN set, redirect to PIN setup
            if (pinData.success && pinData.data && !pinData.data.pin_set) {
              console.log('No PIN set after Fayda login, redirecting to PIN setup') // Debug log
              router.push('/auth/pin-setup')
            } else {
              router.push('/auth/role-selection')
            }
          } else {
            // If PIN check fails, go to role selection (it will handle PIN check there)
            router.push('/auth/role-selection')
          }
        } catch (error) {
          console.error('Error checking PIN after Fayda login:', error)
          // If error, go to role selection (it will handle PIN check there)
          router.push('/auth/role-selection')
        }
      }, 2000)

    } catch (err) {
      console.error('Callback error:', err)
      setError(err instanceof Error ? err.message : 'Authentication failed')
      setStatus('error')
    }
  }

  const handleRetry = () => {
    setStatus('loading')
    setError('')
    router.push('/auth/login')
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-green-50 flex items-center justify-center p-4">
      <Card className="w-full max-w-md">
        <CardHeader className="text-center">
          <div className="w-16 h-16 bg-blue-600 rounded-full flex items-center justify-center mx-auto mb-4">
            <Shield className="w-8 h-8 text-white" />
          </div>
          <CardTitle>Authentication</CardTitle>
          <CardDescription>Processing your Fayda login</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          {status === 'loading' && (
            <div className="text-center py-8">
              <Loader2 className="w-12 h-12 text-blue-600 mx-auto mb-4 animate-spin" />
              <p className="text-gray-600">Verifying your identity...</p>
            </div>
          )}

          {status === 'success' && (
            <div className="text-center py-8">
              <CheckCircle className="w-12 h-12 text-green-600 mx-auto mb-4" />
              <p className="text-green-600 font-semibold mb-2">Authentication Successful!</p>
              <p className="text-gray-600">Redirecting to role selection...</p>
            </div>
          )}

          {status === 'error' && (
            <div className="text-center py-8">
              <XCircle className="w-12 h-12 text-red-600 mx-auto mb-4" />
              <Alert>
                <AlertDescription className="text-red-600">
                  {error}
                </AlertDescription>
              </Alert>
              <Button onClick={handleRetry} className="mt-4">
                Try Again
              </Button>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  )
} 