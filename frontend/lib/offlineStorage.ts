// Offline Storage Service for eMedID
// Handles local data storage, sync queue, and network detection

export interface OfflineChange {
  id: string;
  type: 'create' | 'update' | 'delete';
  resource: string;
  data: any;
  timestamp: number;
  userId: string;
}

export interface PatientData {
  id: string;
  user: any;
  blood_type: string;
  height: number;
  weight: number;
  allergies: string[];
  chronic_conditions: string[];
  current_medications: string[];
  emergency_contact_name: string;
  emergency_contact_phone: string;
  emergency_contact_relationship: string;
  data_sharing_consent: boolean;
  emergency_access_consent: boolean;
  created_at: string;
  updated_at: string;
}

export interface MedicalRecord {
  id: string;
  patient: string;
  record_type: string;
  title: string;
  description: string;
  provider_name: string;
  facility_name: string;
  diagnosis: string;
  symptoms: string;
  treatment: string;
  notes: string;
  visit_date: string;
  is_emergency_accessible: boolean;
  created_at: string;
  updated_at: string;
}

class OfflineStorageService {
  private dbName = 'eMedID_OfflineDB';
  private version = 1;
  private db: IDBDatabase | null = null;

  async initDB(): Promise<void> {
    return new Promise((resolve, reject) => {
      const request = indexedDB.open(this.dbName, this.version);

      request.onerror = () => reject(request.error);
      request.onsuccess = () => {
        this.db = request.result;
        resolve();
      };

      request.onupgradeneeded = (event) => {
        const db = (event.target as IDBOpenDBRequest).result;

        // Create object stores
        if (!db.objectStoreNames.contains('patients')) {
          const patientStore = db.createObjectStore('patients', { keyPath: 'id' });
          patientStore.createIndex('userId', 'user', { unique: false });
        }

        if (!db.objectStoreNames.contains('medicalRecords')) {
          const recordStore = db.createObjectStore('medicalRecords', { keyPath: 'id' });
          recordStore.createIndex('patientId', 'patient', { unique: false });
          recordStore.createIndex('recordType', 'record_type', { unique: false });
        }

        if (!db.objectStoreNames.contains('healthMetrics')) {
          const metricStore = db.createObjectStore('healthMetrics', { keyPath: 'id' });
          metricStore.createIndex('patientId', 'patient', { unique: false });
        }

        if (!db.objectStoreNames.contains('syncQueue')) {
          const queueStore = db.createObjectStore('syncQueue', { keyPath: 'id' });
          queueStore.createIndex('timestamp', 'timestamp', { unique: false });
          queueStore.createIndex('userId', 'userId', { unique: false });
        }

        if (!db.objectStoreNames.contains('appointments')) {
          const appointmentStore = db.createObjectStore('appointments', { keyPath: 'id' });
          appointmentStore.createIndex('patientId', 'patient', { unique: false });
          appointmentStore.createIndex('scheduledDate', 'scheduled_date', { unique: false });
        }

        if (!db.objectStoreNames.contains('prescriptions')) {
          const prescriptionStore = db.createObjectStore('prescriptions', { keyPath: 'id' });
          prescriptionStore.createIndex('patientId', 'patient', { unique: false });
        }
      };
    });
  }

  // Patient Data Management
  async storePatientData(patient: PatientData): Promise<void> {
    if (!this.db) await this.initDB();
    return new Promise((resolve, reject) => {
      const transaction = this.db!.transaction(['patients'], 'readwrite');
      const store = transaction.objectStore('patients');
      const request = store.put(patient);

      request.onsuccess = () => resolve();
      request.onerror = () => reject(request.error);
    });
  }

  async getPatientData(patientId: string): Promise<PatientData | null> {
    if (!this.db) await this.initDB();
    return new Promise((resolve, reject) => {
      const transaction = this.db!.transaction(['patients'], 'readonly');
      const store = transaction.objectStore('patients');
      const request = store.get(patientId);

      request.onsuccess = () => resolve(request.result || null);
      request.onerror = () => reject(request.error);
    });
  }

  async getAllPatients(): Promise<PatientData[]> {
    if (!this.db) await this.initDB();
    return new Promise((resolve, reject) => {
      const transaction = this.db!.transaction(['patients'], 'readonly');
      const store = transaction.objectStore('patients');
      const request = store.getAll();

      request.onsuccess = () => resolve(request.result || []);
      request.onerror = () => reject(request.error);
    });
  }

  // Medical Records Management
  async storeMedicalRecord(record: MedicalRecord): Promise<void> {
    if (!this.db) await this.initDB();
    return new Promise((resolve, reject) => {
      const transaction = this.db!.transaction(['medicalRecords'], 'readwrite');
      const store = transaction.objectStore('medicalRecords');
      const request = store.put(record);

      request.onsuccess = () => resolve();
      request.onerror = () => reject(request.error);
    });
  }

  async getMedicalRecords(patientId: string): Promise<MedicalRecord[]> {
    if (!this.db) await this.initDB();
    return new Promise((resolve, reject) => {
      const transaction = this.db!.transaction(['medicalRecords'], 'readonly');
      const store = transaction.objectStore('medicalRecords');
      const index = store.index('patientId');
      const request = index.getAll(patientId);

      request.onsuccess = () => resolve(request.result || []);
      request.onerror = () => reject(request.error);
    });
  }

  // Sync Queue Management
  async addToSyncQueue(change: OfflineChange): Promise<void> {
    if (!this.db) await this.initDB();
    return new Promise((resolve, reject) => {
      const transaction = this.db!.transaction(['syncQueue'], 'readwrite');
      const store = transaction.objectStore('syncQueue');
      const request = store.add(change);

      request.onsuccess = () => resolve();
      request.onerror = () => reject(request.error);
    });
  }

  async getPendingChanges(): Promise<OfflineChange[]> {
    if (!this.db) await this.initDB();
    return new Promise((resolve, reject) => {
      const transaction = this.db!.transaction(['syncQueue'], 'readonly');
      const store = transaction.objectStore('syncQueue');
      const request = store.getAll();

      request.onsuccess = () => resolve(request.result || []);
      request.onerror = () => reject(request.error);
    });
  }

  async removeFromSyncQueue(changeId: string): Promise<void> {
    if (!this.db) await this.initDB();
    return new Promise((resolve, reject) => {
      const transaction = this.db!.transaction(['syncQueue'], 'readwrite');
      const store = transaction.objectStore('syncQueue');
      const request = store.delete(changeId);

      request.onsuccess = () => resolve();
      request.onerror = () => reject(request.error);
    });
  }

  async clearSyncQueue(): Promise<void> {
    if (!this.db) await this.initDB();
    return new Promise((resolve, reject) => {
      const transaction = this.db!.transaction(['syncQueue'], 'readwrite');
      const store = transaction.objectStore('syncQueue');
      const request = store.clear();

      request.onsuccess = () => resolve();
      request.onerror = () => reject(request.error);
    });
  }

  // Network Detection
  isOnline(): boolean {
    return navigator.onLine;
  }

  // Data Export for Emergency Access
  async exportEmergencyData(patientId: string): Promise<any> {
    const patient = await this.getPatientData(patientId);
    const records = await this.getMedicalRecords(patientId);
    
    return {
      patient,
      emergencyRecords: records.filter(r => r.is_emergency_accessible),
      exportTimestamp: new Date().toISOString(),
      offline: true
    };
  }

  // Clear all offline data
  async clearAllData(): Promise<void> {
    if (!this.db) await this.initDB();
    return new Promise((resolve, reject) => {
      const transaction = this.db!.transaction(
        ['patients', 'medicalRecords', 'healthMetrics', 'syncQueue', 'appointments', 'prescriptions'], 
        'readwrite'
      );
      
      const stores = ['patients', 'medicalRecords', 'healthMetrics', 'syncQueue', 'appointments', 'prescriptions'];
      let completed = 0;
      
      stores.forEach(storeName => {
        const store = transaction.objectStore(storeName);
        const request = store.clear();
        
        request.onsuccess = () => {
          completed++;
          if (completed === stores.length) resolve();
        };
        
        request.onerror = () => reject(request.error);
      });
    });
  }
}

export const offlineStorage = new OfflineStorageService(); 