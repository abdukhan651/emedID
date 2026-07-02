// Sync Service for eMedID
// Handles synchronization between offline storage and backend server

import { offlineStorage, OfflineChange } from './offlineStorage';

export interface SyncResult {
  success: boolean;
  syncedItems: number;
  errors: string[];
  timestamp: string;
}

export interface SyncStatus {
  isOnline: boolean;
  lastSync: string | null;
  pendingChanges: number;
  isSyncing: boolean;
}

class SyncService {
  private isSyncing = false;
  private syncInterval: NodeJS.Timeout | null = null;
  private baseURL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api';
  private isClient = false;

  constructor() {
    // Check if we're in a browser environment
    this.isClient = typeof window !== 'undefined';
    
    if (this.isClient) {
      this.setupNetworkListeners();
      this.startAutoSync();
    }
  }

  private setupNetworkListeners(): void {
    if (!this.isClient) return;
    
    window.addEventListener('online', () => {
      console.log('Network connection restored');
      // Add a small delay to ensure network is stable before syncing
      setTimeout(() => {
        if (this.isOnline() && !this.isSyncing) {
          this.syncWhenOnline();
        }
      }, 2000); // 2 second delay
    });

    window.addEventListener('offline', () => {
      console.log('Network connection lost');
    });
  }

  private startAutoSync(): void {
    if (!this.isClient) return;
    
    // Auto-sync every 5 minutes when online
    this.syncInterval = setInterval(() => {
      if (this.isOnline() && !this.isSyncing) {
        // Add a small delay to prevent rapid successive calls
        setTimeout(() => {
          if (this.isOnline() && !this.isSyncing) {
            this.syncWhenOnline();
          }
        }, 1000); // 1 second delay
      }
    }, 5 * 60 * 1000); // 5 minutes
  }

  isOnline(): boolean {
    if (!this.isClient) return false;
    return navigator.onLine;
  }

  async getSyncStatus(): Promise<SyncStatus> {
    if (!this.isClient) {
      return {
        isOnline: false,
        lastSync: null,
        pendingChanges: 0,
        isSyncing: false
      };
    }
    
    const pendingChanges = await offlineStorage.getPendingChanges();
    return {
      isOnline: this.isOnline(),
      lastSync: localStorage.getItem('lastSync'),
      pendingChanges: pendingChanges.length,
      isSyncing: this.isSyncing
    };
  }

  async syncWhenOnline(): Promise<SyncResult> {
    if (this.isSyncing) {
      console.log('Sync already in progress, skipping duplicate request');
      return { success: false, syncedItems: 0, errors: ['Sync already in progress'], timestamp: new Date().toISOString() };
    }

    if (!this.isOnline()) {
      console.log('No internet connection, skipping sync');
      return { success: false, syncedItems: 0, errors: ['No internet connection'], timestamp: new Date().toISOString() };
    }

    console.log('Starting sync operation...');
    this.isSyncing = true;
    const errors: string[] = [];
    let syncedItems = 0;

    try {
      const pendingChanges = await offlineStorage.getPendingChanges();
      
      if (pendingChanges.length === 0) {
        return { success: true, syncedItems: 0, errors: [], timestamp: new Date().toISOString() };
      }

      console.log(`Syncing ${pendingChanges.length} pending changes...`);

      // Group changes by resource type for batch processing
      const changesByResource = this.groupChangesByResource(pendingChanges);

      for (const [resourceType, changes] of Object.entries(changesByResource)) {
        try {
          await this.syncResourceChanges(resourceType, changes);
          syncedItems += changes.length;
        } catch (error) {
          errors.push(`Failed to sync ${resourceType}: ${error}`);
        }
      }

      // Update last sync timestamp
      if (this.isClient) {
        localStorage.setItem('lastSync', new Date().toISOString());
      }

      const result = {
        success: errors.length === 0,
        syncedItems,
        errors,
        timestamp: new Date().toISOString()
      };

      console.log(`Sync completed: ${result.success ? 'Success' : 'Failed'}, ${result.syncedItems} items synced`);
      return result;

    } catch (error) {
      errors.push(`Sync failed: ${error}`);
      const result = {
        success: false,
        syncedItems,
        errors,
        timestamp: new Date().toISOString()
      };
      console.error('Sync operation failed:', error);
      return result;
    } finally {
      this.isSyncing = false;
      console.log('Sync operation finished, isSyncing set to false');
    }
  }

  private groupChangesByResource(changes: OfflineChange[]): Record<string, OfflineChange[]> {
    return changes.reduce((groups, change) => {
      if (!groups[change.resource]) {
        groups[change.resource] = [];
      }
      groups[change.resource].push(change);
      return groups;
    }, {} as Record<string, OfflineChange[]>);
  }

  private async syncResourceChanges(resourceType: string, changes: OfflineChange[]): Promise<void> {
    const token = this.getAuthToken();
    if (!token) {
      throw new Error('No authentication token available');
    }

    const headers = {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${token}`
    };

    for (const change of changes) {
      try {
        switch (change.type) {
          case 'create':
            await this.createResource(resourceType, change.data, headers);
            break;
          case 'update':
            await this.updateResource(resourceType, change.data, headers);
            break;
          case 'delete':
            await this.deleteResource(resourceType, change.data.id, headers);
            break;
        }

        // Remove from sync queue after successful sync
        await offlineStorage.removeFromSyncQueue(change.id);

      } catch (error) {
        console.error(`Failed to sync change ${change.id}:`, error);
        throw error;
      }
    }
  }

  private async createResource(resourceType: string, data: any, headers: any): Promise<void> {
    const url = `${this.baseURL}/healthcare/${resourceType}/`;
    const response = await fetch(url, {
      method: 'POST',
      headers,
      body: JSON.stringify(data)
    });

    if (!response.ok) {
      throw new Error(`Failed to create ${resourceType}: ${response.statusText}`);
    }
  }

  private async updateResource(resourceType: string, data: any, headers: any): Promise<void> {
    const url = `${this.baseURL}/healthcare/${resourceType}/${data.id}/`;
    const response = await fetch(url, {
      method: 'PUT',
      headers,
      body: JSON.stringify(data)
    });

    if (!response.ok) {
      throw new Error(`Failed to update ${resourceType}: ${response.statusText}`);
    }
  }

  private async deleteResource(resourceType: string, id: string, headers: any): Promise<void> {
    const url = `${this.baseURL}/healthcare/${resourceType}/${id}/`;
    const response = await fetch(url, {
      method: 'DELETE',
      headers
    });

    if (!response.ok) {
      throw new Error(`Failed to delete ${resourceType}: ${response.statusText}`);
    }
  }

  private getAuthToken(): string | null {
    if (!this.isClient) return null;
    return localStorage.getItem('authToken') || sessionStorage.getItem('authToken');
  }

  // Manual sync trigger
  async manualSync(): Promise<SyncResult> {
    return this.syncWhenOnline();
  }

  // Download data for offline use
  async downloadDataForOffline(userId: string): Promise<void> {
    if (!this.isClient) {
      throw new Error('Cannot download data on server side');
    }
    
    if (!this.isOnline()) {
      throw new Error('Cannot download data while offline');
    }

    const token = this.getAuthToken();
    if (!token) {
      throw new Error('No authentication token available');
    }

    const headers = {
      'Authorization': `Bearer ${token}`
    };

    try {
      // Download patient data
      const patientResponse = await fetch(`${this.baseURL}/healthcare/patients/`, { headers });
      if (patientResponse.ok) {
        const patients = await patientResponse.json();
        for (const patient of patients.results || patients) {
          await offlineStorage.storePatientData(patient);
        }
      }

      // Download medical records
      const recordsResponse = await fetch(`${this.baseURL}/healthcare/medical-records/`, { headers });
      if (recordsResponse.ok) {
        const records = await recordsResponse.json();
        for (const record of records.results || records) {
          await offlineStorage.storeMedicalRecord(record);
        }
      }

      console.log('Offline data downloaded successfully');
    } catch (error) {
      console.error('Failed to download offline data:', error);
      throw error;
    }
  }

  // Cleanup
  destroy(): void {
    if (this.syncInterval) {
      clearInterval(this.syncInterval);
    }
  }
}

export const syncService = new SyncService(); 