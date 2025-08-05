"use client"

import { useState, useEffect, useRef } from 'react'
import { Html5Qrcode, Html5QrcodeScanner } from 'html5-qrcode'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { QrCode, Camera, X, CheckCircle, AlertTriangle, Upload } from 'lucide-react'

interface QRScannerProps {
  onScan: (data: string) => void
  onError: (error: string) => void
  onClose: () => void
}

export default function QRScanner({ onScan, onError, onClose }: QRScannerProps) {
  const [scanMode, setScanMode] = useState<'idle' | 'camera' | 'file'>('idle');
  const [scanResult, setScanResult] = useState<string | null>(null)
  const [error, setError] = useState<string | null>(null)
  const scannerRef = useRef<Html5QrcodeScanner | null>(null)
  const fileInputRef = useRef<HTMLInputElement>(null)

  useEffect(() => {
    return () => {
      if (scannerRef.current) {
        scannerRef.current.clear().catch(err => {
          console.error("Failed to clear scanner on unmount", err);
        });
      }
    }
  }, [])

  const startCameraScanner = () => {
    setScanMode('camera');
    setError(null);

    setTimeout(() => {
      try {
        const newScanner = new Html5QrcodeScanner(
          "qr-reader-camera",
          {
            fps: 10,
            qrbox: { width: 250, height: 250 },
            videoConstraints: {
                facingMode: "environment",
                width: { ideal: 1280 },
                height: { ideal: 720 }
            }
          },
          true // Verbose logging
        );
        scannerRef.current = newScanner;
        newScanner.render(handleQRCodeSuccess, handleScannerError);
      } catch (err) {
        const errorMessage = err instanceof Error ? err.message : String(err);
        setError(`Failed to start camera scanner: ${errorMessage}`);
        setScanMode('idle');
      }
    }, 100);
  }

  const handleScannerError = (errorMessage: string) => {
    // Verbose logging is on, so we will see all messages in the console.
    // We don't need to display them all to the user.
    console.log(`QR Scanner Message: ${errorMessage}`);
  }

  const stopCameraScanner = () => {
    if (scannerRef.current) {
      scannerRef.current.clear()
        .then(() => {
          setScanMode('idle');
          scannerRef.current = null;
        })
        .catch(err => {
          console.error("Failed to clear scanner", err);
          setScanMode('idle');
        });
    }
  }

  const handleQRCodeSuccess = (qrData: string) => {
    if (qrData && qrData !== scanResult) {
      setScanResult(qrData);
      if(scannerRef.current) {
        stopCameraScanner();
      }
      onScan(qrData)
    }
  }

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setScanMode('file');
    setError(null);

    const fileScanner = new Html5Qrcode("qr-reader-file", { verbose: false });
    fileScanner.scanFile(file, false)
      .then(decodedText => {
        handleQRCodeSuccess(decodedText);
      })
      .catch(err => {
        const errorMessage = err instanceof Error ? err.message : String(err);
        setError(`Error scanning file: ${errorMessage}`);
        setScanMode('idle');
      });
  };

  const triggerFileSelect = () => fileInputRef.current?.click();

  const handleReset = () => {
    setScanResult(null)
    setError(null)
    setScanMode('idle');
  }

  const renderIdleState = () => (
    <div className="space-y-4">
        <p className='text-center text-sm text-gray-600'>Choose a scanning method.</p>
        <div className="flex flex-col sm:flex-row gap-4">
            <Button onClick={startCameraScanner} className="flex-1">
                <Camera className="w-4 h-4 mr-2" />
                Scan with Camera
            </Button>
            <Button onClick={triggerFileSelect} variant="secondary" className="flex-1">
                <Upload className="w-4 h-4 mr-2" />
                Scan from File
            </Button>
        </div>
        <Button onClick={onClose} variant="outline" className="w-full">Cancel</Button>
    </div>
  );

  const renderCameraState = () => (
    <div className="space-y-4 text-center">
        <div id="qr-reader-camera" className="w-full rounded-lg border-4 border-dashed border-blue-500 p-2" />
        <p className="text-sm text-gray-700 font-medium">Place the QR code inside the box.</p>
        <p className="text-xs text-gray-500">Ensure the image is clear and well-lit.</p>
        <Button onClick={stopCameraScanner} variant="outline" className="w-full">Cancel Scan</Button>
    </div>
  );

  const renderFileState = () => (
    <div className="text-center space-y-4 p-4">
        <p>Processing file...</p>
    </div>
  );

  const renderResultState = () => (
    <div className="space-y-4">
      <Alert variant={error ? "destructive" : "default"}>
        {error ? <AlertTriangle className="h-4 w-4" /> : <CheckCircle className="h-4 w-4" />}
        <AlertDescription>
          {error ? error : "QR Code scanned successfully. Processing..."}
        </AlertDescription>
      </Alert>
      <div className="flex gap-2">
        <Button onClick={handleReset} variant="outline" className="w-full">
          Scan Again
        </Button>
      </div>
    </div>
  );

  return (
    <Card className="w-full max-w-md mx-auto">
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <QrCode className="w-5 h-5" />
          Emergency QR Code Scanner
        </CardTitle>
      </CardHeader>
      <CardContent>
        {scanResult || error ? renderResultState() :
            scanMode === 'idle' ? renderIdleState() :
            scanMode === 'camera' ? renderCameraState() :
            renderFileState()
        }
        <div id="qr-reader-file" style={{ display: 'none' }} />
        <input
            type="file"
            ref={fileInputRef}
            onChange={handleFileChange}
            style={{ display: 'none' }}
            accept="image/*"
        />
      </CardContent>
    </Card>
  )
}