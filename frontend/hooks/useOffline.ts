// Offline Hook for eMedID
// Provides offline functionality and sync status to React components

import { useState, useEffect, useCallback } from 'react';
import { offlineStorage } from '@/lib/offlineStorage';
import { syncService, SyncStatus, SyncResult } from '@/lib/syncService';

export interface OfflineState {
  isOffline: boolean;
  syncStatus: SyncStatus;
  pendingChanges: number;
  lastSync: string | null;
  isSyncing: boolean;
}

export interface OfflineActions {
  manualSync: () => Promise<SyncResult>;
  downloadOfflineData: (userId: string) => Promise<void>;
  clearOfflineData: () => Promise<void>;
  getOfflineData: (patientId: string) => Promise<any>;
  storeOfflineData: (resourceType: string, data: any) => Promise<void>;
  addToSyncQueue: (change: any) => Promise<void>;
}

export function useOffline(): [OfflineState, OfflineActions] {
  const [isOffline, setIsOffline] = useState(false);
  const [syncStatus, setSyncStatus] = useState<SyncStatus>({
    isOnline: true,
    lastSync: null,
    pendingChanges: 0,
    isSyncing: false
  });

  // Network detection
  useEffect(() => {
    const updateOnlineStatus = () => {
      const online = navigator.onLine;
      setIsOffline(!online);
      
      if (online) {
        // Trigger sync when coming back online
        syncService.syncWhenOnline().then(result => {
          if (result.success) {
            console.log(`Synced ${result.syncedItems} items successfully`);
          } else {
            console.error('Sync failed:', result.errors);
          }
        });
      }
    };

    // Initial check
    updateOnlineStatus();

    // Listen for network changes
    window.addEventListener('online', updateOnlineStatus);
    window.addEventListener('offline', updateOnlineStatus);

    return () => {
      window.removeEventListener('online', updateOnlineStatus);
      window.removeEventListener('offline', updateOnlineStatus);
    };
  }, []);

  // Sync status updates
  useEffect(() => {
    const updateSyncStatus = async () => {
      try {
        const status = await syncService.getSyncStatus();
        setSyncStatus(status);
      } catch (error) {
        console.error('Failed to get sync status:', error);
      }
    };

    // Update immediately
    updateSyncStatus();

    // Update every 30 seconds
    const interval = setInterval(updateSyncStatus, 30000);

    return () => clearInterval(interval);
  }, []);

  // Manual sync action
  const manualSync = useCallback(async (): Promise<SyncResult> => {
    try {
      const result = await syncService.manualSync();
      
      // Update sync status after manual sync
      const newStatus = await syncService.getSyncStatus();
      setSyncStatus(newStatus);
      
      return result;
    } catch (error) {
      console.error('Manual sync failed:', error);
      throw error;
    }
  }, []);

  // Download data for offline use
  const downloadOfflineData = useCallback(async (userId: string): Promise<void> => {
    try {
      await syncService.downloadDataForOffline(userId);
      console.log('Offline data downloaded successfully');
    } catch (error) {
      console.error('Failed to download offline data:', error);
      throw error;
    }
  }, []);

  // Clear all offline data
  const clearOfflineData = useCallback(async (): Promise<void> => {
    try {
      await offlineStorage.clearAllData();
      console.log('Offline data cleared successfully');
      
      // Update sync status
      const newStatus = await syncService.getSyncStatus();
      setSyncStatus(newStatus);
    } catch (error) {
      console.error('Failed to clear offline data:', error);
      throw error;
    }
  }, []);

  // Get offline data for a patient
  const getOfflineData = useCallback(async (patientId: string): Promise<any> => {
    try {
      const patient = await offlineStorage.getPatientData(patientId);
      const records = await offlineStorage.getMedicalRecords(patientId);
      
      return {
        patient,
        records,
        offline: true,
        timestamp: new Date().toISOString()
      };
    } catch (error) {
      console.error('Failed to get offline data:', error);
      throw error;
    }
  }, []);

  // Store data offline
  const storeOfflineData = useCallback(async (resourceType: string, data: any): Promise<void> => {
    try {
      switch (resourceType) {
        case 'patients':
          await offlineStorage.storePatientData(data);
          break;
        case 'medicalRecords':
          await offlineStorage.storeMedicalRecord(data);
          break;
        default:
          throw new Error(`Unsupported resource type: ${resourceType}`);
      }
      
      // Update sync status
      const newStatus = await syncService.getSyncStatus();
      setSyncStatus(newStatus);
    } catch (error) {
      console.error('Failed to store offline data:', error);
      throw error;
    }
  }, []);

  // Add change to sync queue
  const addToSyncQueue = useCallback(async (change: any): Promise<void> => {
    try {
      await offlineStorage.addToSyncQueue(change);
      
      // Update sync status
      const newStatus = await syncService.getSyncStatus();
      setSyncStatus(newStatus);
    } catch (error) {
      console.error('Failed to add to sync queue:', error);
      throw error;
    }
  }, []);

  const offlineState: OfflineState = {
    isOffline,
    syncStatus,
    pendingChanges: syncStatus.pendingChanges,
    lastSync: syncStatus.lastSync,
    isSyncing: syncStatus.isSyncing
  };

  const offlineActions: OfflineActions = {
    manualSync,
    downloadOfflineData,
    clearOfflineData,
    getOfflineData,
    storeOfflineData,
    addToSyncQueue
  };

  return [offlineState, offlineActions];
} 