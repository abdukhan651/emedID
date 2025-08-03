import { useState, useEffect } from 'react'

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8000'

export interface EmedIdData {
  emed_id: string
  status: string
  generated_at: string
  pin_set: boolean
  pin_set_at?: string
}

export interface UseEmedIdReturn {
  emedIdData: EmedIdData | null
  loading: boolean
  error: string | null
  copyToClipboard: () => Promise<boolean>
  refresh: () => void
}

export const useEmedId = (): UseEmedIdReturn => {
  const [emedIdData, setEmedIdData] = useState<EmedIdData | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const fetchEmedId = async () => {
    try {
      setLoading(true)
      setError(null)

      // Check if we're in a browser environment
      if (typeof window === 'undefined') {
        throw new Error('Cannot access localStorage on server side')
      }

      const token = localStorage.getItem('access_token')
      if (!token) {
        throw new Error('No access token found')
      }

      const response = await fetch(`${API_BASE_URL}/api/users/my-emed-id/`, {
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json',
        },
      })

      if (!response.ok) {
        throw new Error(`Failed to fetch eMedID: ${response.status}`)
      }

      const data = await response.json()
      
      if (data.success && data.data) {
        setEmedIdData(data.data)
      } else {
        throw new Error(data.error || 'Failed to fetch eMedID data')
      }
    } catch (err) {
      console.error('Error fetching eMedID:', err)
      setError(err instanceof Error ? err.message : 'Failed to fetch eMedID')
    } finally {
      setLoading(false)
    }
  }

  const copyToClipboard = async (): Promise<boolean> => {
    if (!emedIdData?.emed_id) {
      return false
    }

    try {
      await navigator.clipboard.writeText(emedIdData.emed_id)
      return true
    } catch (err) {
      console.error('Failed to copy to clipboard:', err)
      return false
    }
  }

  const refresh = () => {
    fetchEmedId()
  }

  useEffect(() => {
    fetchEmedId()
  }, [])

  return {
    emedIdData,
    loading,
    error,
    copyToClipboard,
    refresh,
  }
} 