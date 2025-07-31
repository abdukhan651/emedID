// Offline Status Component
// Shows network status, sync information, and pending changes

import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Progress } from "@/components/ui/progress"
import { WifiOff, Wifi, Upload, Download, RefreshCw, CheckCircle, AlertCircle } from "lucide-react"
import { useOffline } from "@/hooks/useOffline"
import { useState } from "react"

export function OfflineStatus() {
  const [offlineState, offlineActions] = useOffline()
  const [syncMessage, setSyncMessage] = useState("")

  const handleManualSync = async () => {
    try {
      setSyncMessage("Syncing...")
      const result = await offlineActions.manualSync()
      setSyncMessage(result.success ? "Sync successful!" : "Sync failed")
      setTimeout(() => setSyncMessage(""), 3000)
    } catch (error) {
      setSyncMessage("Sync failed")
      setTimeout(() => setSyncMessage(""), 3000)
    }
  }

  const getStatusColor = () => {
    if (offlineState.isOffline) return "destructive"
    if (offlineState.pendingChanges > 0) return "secondary"
    return "default"
  }

  const getStatusIcon = () => {
    if (offlineState.isOffline) return <WifiOff className="w-3 h-3" />
    if (offlineState.pendingChanges > 0) return <Upload className="w-3 h-3" />
    return <Wifi className="w-3 h-3" />
  }

  const getStatusText = () => {
    if (offlineState.isOffline) return "Offline"
    if (offlineState.pendingChanges > 0) return `${offlineState.pendingChanges} Pending`
    return "Online"
  }

  return (
    <div className="space-y-2">
      {/* Status Badge */}
      <div className="flex items-center gap-2">
        <Badge variant={getStatusColor()} className="flex items-center gap-1">
          {getStatusIcon()}
          {getStatusText()}
        </Badge>
        
        {offlineState.pendingChanges > 0 && !offlineState.isOffline && (
          <Button 
            size="sm" 
            variant="outline"
            onClick={handleManualSync}
            disabled={offlineState.isSyncing}
            className="h-6 px-2"
          >
            {offlineState.isSyncing ? (
              <RefreshCw className="w-3 h-3 animate-spin" />
            ) : (
              <Upload className="w-3 h-3" />
            )}
            Sync
          </Button>
        )}
      </div>

      {/* Sync Message */}
      {syncMessage && (
        <div className="text-sm text-gray-600 flex items-center gap-1">
          {syncMessage.includes("successful") ? (
            <CheckCircle className="w-3 h-3 text-green-500" />
          ) : (
            <AlertCircle className="w-3 h-3 text-red-500" />
          )}
          {syncMessage}
        </div>
      )}

      {/* Detailed Status Card (for settings/advanced view) */}
      {offlineState.pendingChanges > 0 && (
        <Card className="border-orange-200 bg-orange-50">
          <CardHeader className="pb-2">
            <CardTitle className="text-sm flex items-center gap-2">
              <Upload className="w-4 h-4 text-orange-600" />
              Pending Changes
            </CardTitle>
          </CardHeader>
          <CardContent className="pt-0">
            <div className="space-y-2">
              <div className="flex justify-between text-sm">
                <span>Changes waiting to sync:</span>
                <span className="font-medium">{offlineState.pendingChanges}</span>
              </div>
              
              {offlineState.lastSync && (
                <div className="flex justify-between text-sm">
                  <span>Last sync:</span>
                  <span className="text-gray-600">
                    {new Date(offlineState.lastSync).toLocaleString()}
                  </span>
                </div>
              )}
              
              {!offlineState.isOffline && (
                <Button 
                  size="sm" 
                  onClick={handleManualSync}
                  disabled={offlineState.isSyncing}
                  className="w-full"
                >
                  {offlineState.isSyncing ? (
                    <>
                      <RefreshCw className="w-3 h-3 animate-spin mr-1" />
                      Syncing...
                    </>
                  ) : (
                    <>
                      <Upload className="w-3 h-3 mr-1" />
                      Sync Now
                    </>
                  )}
                </Button>
              )}
            </div>
          </CardContent>
        </Card>
      )}

      {/* Offline Mode Info */}
      {offlineState.isOffline && (
        <Card className="border-red-200 bg-red-50">
          <CardHeader className="pb-2">
            <CardTitle className="text-sm flex items-center gap-2">
              <WifiOff className="w-4 h-4 text-red-600" />
              Offline Mode
            </CardTitle>
          </CardHeader>
          <CardContent className="pt-0">
            <p className="text-sm text-gray-700">
              You're currently offline. Changes will be saved locally and synced when connection is restored.
            </p>
            {offlineState.pendingChanges > 0 && (
              <div className="mt-2 text-sm text-gray-600">
                {offlineState.pendingChanges} changes waiting to sync
              </div>
            )}
          </CardContent>
        </Card>
      )}
    </div>
  )
} 