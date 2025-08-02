'use client'

import { useState } from 'react'
import { Copy, Check, Lock, Unlock, Loader2 } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from '@/components/ui/tooltip'
import { useEmedId } from '@/hooks/useEmedId'
import { cn } from '@/lib/utils'

interface EmedIdDisplayProps {
  variant?: 'header' | 'profile' | 'compact'
  showPinStatus?: boolean
  showCopyButton?: boolean
  className?: string
}

export const EmedIdDisplay = ({
  variant = 'header',
  showPinStatus = true,
  showCopyButton = true,
  className,
}: EmedIdDisplayProps) => {
  const { emedIdData, loading, error, copyToClipboard } = useEmedId()
  const [copied, setCopied] = useState(false)

  const handleCopy = async () => {
    const success = await copyToClipboard()
    if (success) {
      setCopied(true)
      setTimeout(() => setCopied(false), 2000)
    }
  }

  if (loading) {
    return (
      <div className={cn('flex items-center gap-2', className)}>
        <Loader2 className="w-4 h-4 animate-spin" />
        <span className="text-sm text-gray-500">Loading eMedID...</span>
      </div>
    )
  }

  if (error || !emedIdData) {
    return (
      <div className={cn('flex items-center gap-2', className)}>
        <span className="text-sm text-red-500">Failed to load eMedID</span>
      </div>
    )
  }

  const formatDate = (dateString: string) => {
    if (!dateString) return 'Unknown'
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
    })
  }

  const getPinStatusIcon = () => {
    return emedIdData.pin_set ? (
      <Lock className="w-3 h-3 text-green-600" />
    ) : (
      <Unlock className="w-3 h-3 text-yellow-600" />
    )
  }

  const getPinStatusText = () => {
    return emedIdData.pin_set ? 'PIN Set' : 'PIN Not Set'
  }

  const getPinStatusColor = () => {
    return emedIdData.pin_set ? 'bg-green-100 text-green-800' : 'bg-yellow-100 text-yellow-800'
  }

  // Header variant - compact display
  if (variant === 'header') {
    return (
      <TooltipProvider>
        <Tooltip>
          <TooltipTrigger asChild>
            <div className={cn('flex items-center gap-2', className)}>
              <Badge variant="outline" className="font-mono text-sm">
                eMedID: {emedIdData.emed_id}
              </Badge>
              {showPinStatus && (
                <Badge variant="outline" className={cn('flex items-center gap-1', getPinStatusColor())}>
                  {getPinStatusIcon()}
                  <span className="text-xs">{getPinStatusText()}</span>
                </Badge>
              )}
              {showCopyButton && (
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={handleCopy}
                  className="h-6 w-6 p-0"
                  title="Copy eMedID"
                >
                  {copied ? (
                    <Check className="w-3 h-3 text-green-600" />
                  ) : (
                    <Copy className="w-3 h-3" />
                  )}
                </Button>
              )}
            </div>
          </TooltipTrigger>
          <TooltipContent>
            <div className="text-xs">
              <p><strong>eMedID:</strong> {emedIdData.emed_id}</p>
              <p><strong>Status:</strong> {emedIdData.status}</p>
              <p><strong>Generated:</strong> {formatDate(emedIdData.generated_at)}</p>
              <p><strong>PIN:</strong> {getPinStatusText()}</p>
              {showCopyButton && <p>Click to copy eMedID</p>}
            </div>
          </TooltipContent>
        </Tooltip>
      </TooltipProvider>
    )
  }

  // Profile variant - detailed display
  if (variant === 'profile') {
    return (
      <div className={cn('space-y-4', className)}>
        <div className="flex items-center justify-between">
          <h3 className="text-lg font-semibold">eMedID Information</h3>
          {showCopyButton && (
            <Button variant="outline" size="sm" onClick={handleCopy}>
              {copied ? (
                <>
                  <Check className="w-4 h-4 mr-2" />
                  Copied!
                </>
              ) : (
                <>
                  <Copy className="w-4 h-4 mr-2" />
                  Copy
                </>
              )}
            </Button>
          )}
        </div>
        
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div className="space-y-2">
            <label className="text-sm font-medium text-gray-700">eMedID</label>
            <div className="font-mono text-lg bg-gray-50 p-3 rounded-lg border">
              {emedIdData.emed_id}
            </div>
          </div>
          
          <div className="space-y-2">
            <label className="text-sm font-medium text-gray-700">Status</label>
            <Badge variant={emedIdData.status === 'active' ? 'default' : 'secondary'}>
              {emedIdData.status}
            </Badge>
          </div>
          
          <div className="space-y-2">
            <label className="text-sm font-medium text-gray-700">Generated Date</label>
            <p className="text-sm text-gray-600">{formatDate(emedIdData.generated_at)}</p>
          </div>
          
          <div className="space-y-2">
            <label className="text-sm font-medium text-gray-700">PIN Status</label>
            <div className="flex items-center gap-2">
              {getPinStatusIcon()}
              <span className="text-sm">{getPinStatusText()}</span>
              {emedIdData.pin_set_at && (
                <span className="text-xs text-gray-500">
                  (Set on {formatDate(emedIdData.pin_set_at)})
                </span>
              )}
            </div>
          </div>
        </div>
      </div>
    )
  }

  // Compact variant - minimal display
  return (
    <div className={cn('flex items-center gap-2', className)}>
      <span className="font-mono text-sm">eMedID: {emedIdData.emed_id}</span>
      {showPinStatus && getPinStatusIcon()}
      {showCopyButton && (
        <Button
          variant="ghost"
          size="sm"
          onClick={handleCopy}
          className="h-6 w-6 p-0"
        >
          {copied ? (
            <Check className="w-3 h-3 text-green-600" />
          ) : (
            <Copy className="w-3 h-3" />
          )}
        </Button>
      )}
    </div>
  )
} 