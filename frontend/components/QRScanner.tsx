"use client"

import { useState, useEffect, useRef } from 'react'
import { Html5QrcodeScanner } from 'html5-qrcode'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { QrCode, Camera, X, CheckCircle, AlertTriangle } from 'lucide-react'

interface QRScannerProps {
  onScan: (data: string) => void
  onError: (error: string) => void
  onClose: () => void
}

interface FaydaQRData {
  fayda_id: string
  name: string
  other_info: string
  timestamp: string
}

export default function QRScanner({ onScan, onError, onClose }: QRScannerProps) {
  const [isScanning, setIsScanning] = useState(false)
  const [scanResult, setScanResult] = useState<FaydaQRData | null>(null)
  const [error, setError] = useState<string | null>(null)
  const scannerRef = useRef<Html5QrcodeScanner | null>(null)
  const containerRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    if (containerRef.current) {
      startScanner()
    }

    return () => {
      if (scannerRef.current) {
        scannerRef.current.clear()
      }
    }
  }, [])

  const startScanner = () => {
    try {
      setIsScanning(true)
      setError(null)

      scannerRef.current = new Html5QrcodeScanner(
        "qr-reader",
        {
          fps: 10,
          qrbox: { width: 250, height: 250 },
          aspectRatio: 1.0,
        },
        false
      )

      scannerRef.current.render(
        (decodedText: string) => {
          handleQRCodeSuccess(decodedText)
        },
        (errorMessage: string) => {
          // Ignore scanning errors, they're normal
        }
      )
    } catch (err) {
      setError('Failed to start camera scanner')
      setIsScanning(false)
    }
  }

  const handleQRCodeSuccess = (qrData: string) => {
    try {
      // Parse Fayda QR code
      const parsedData = parseFaydaQR(qrData)
      setScanResult(parsedData)
      setIsScanning(false)
      
      // Stop scanner
      if (scannerRef.current) {
        scannerRef.current.clear()
      }
      
      // Call parent callback
      onScan(qrData)
    } catch (err) {
      setError('Invalid Fayda ID QR code')
      setIsScanning(false)
    }
  }

  const parseFaydaQR = (qrData: string): FaydaQRData => {
    // Remove whitespace and validate format
    const cleanData = qrData.trim()
    
    if (!cleanData.startsWith('Fayda://')) {
      throw new Error('Invalid Fayda QR code format')
    }
    
    // Parse the QR data
    const parts = cleanData.replace('Fayda://', '').split('/')
    
    if (parts.length < 4) {
      throw new Error('Incomplete Fayda QR code data')
    }
    
    const [fayda_id, name, other_info, timestamp] = parts
    
    // Validate Fayda ID format (allow alphanumeric)
    if (!fayda_id || !fayda_id.trim()) {
      throw new Error('Invalid Fayda ID format')
    }
    
    return {
      fayda_id,
      name: decodeURIComponent(name),
      other_info: decodeURIComponent(other_info),
      timestamp
    }
  }

  const handleManualEntry = () => {
    const faydaId = prompt('Enter Fayda ID manually:')
    if (faydaId && faydaId.trim()) {
      const mockQRData = `Fayda://${faydaId.trim()}/Manual Entry/Manual/${new Date().toISOString()}`
      handleQRCodeSuccess(mockQRData)
    }
  }

  const handleRetry = () => {
    setScanResult(null)
    setError(null)
    if (containerRef.current) {
      startScanner()
    }
  }

  return (
    <Card className="w-full max-w-md mx-auto">
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <QrCode className="w-5 h-5" />
          Scan Fayda ID Card
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        {error && (
          <Alert variant="destructive">
            <AlertTriangle className="h-4 w-4" />
            <AlertDescription>{error}</AlertDescription>
          </Alert>
        )}

        {scanResult ? (
          <div className="space-y-4">
            <Alert>
              <CheckCircle className="h-4 w-4" />
              <AlertDescription>
                <strong>QR Code Scanned Successfully!</strong>
                <br />
                Fayda ID: {scanResult.fayda_id}
                <br />
                Name: {scanResult.name}
              </AlertDescription>
            </Alert>
            <div className="flex gap-2">
              <Button onClick={handleRetry} variant="outline">
                Scan Again
              </Button>
              <Button onClick={onClose}>
                Continue
              </Button>
            </div>
          </div>
        ) : (
          <div className="space-y-4">
            <div className="text-center">
              <Camera className="w-12 h-12 mx-auto mb-2 text-gray-400" />
              <p className="text-sm text-gray-600 mb-4">
                Position the Fayda ID card QR code within the scanner frame
              </p>
            </div>
            
            <div 
              ref={containerRef}
              id="qr-reader"
              className="w-full"
            />
            
            <div className="flex gap-2">
              <Button onClick={handleManualEntry} variant="outline" className="flex-1">
                Manual Entry
              </Button>
              <Button onClick={onClose} variant="outline">
                <X className="w-4 h-4" />
              </Button>
            </div>
          </div>
        )}
      </CardContent>
    </Card>
  )
} 