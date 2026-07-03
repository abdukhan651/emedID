// API Service Layer for eMedID Frontend
// Handles all communication with the Django backend

import { mockApiService } from "./mockApi";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8000';

export interface ApiResponse<T> {
  success: boolean;
  data?: T;
  error?: string;
  message?: string;
}

interface TokenData {
  access_token: string;
  refresh_token: string;
  expires_in?: number;
}

export interface PatientDashboardData {
  patient: {
    id: string;
    full_name: string;
    emed_id: string;
    date_of_birth: string;
    blood_type: string;
    emergency_contacts: any[];
  };
  recent_appointments: Appointment[];
  active_prescriptions: Prescription[];
  recent_health_metrics: HealthMetric[];
  emergency_plan: any;
  upcoming_appointments_count: number;
  overdue_medications_count: number;
  health_alerts: string[];
  recent_medical_records?: any[];
  health_summary?: Record<string, any>;
}

export interface Appointment {
  id: string;
  doctor_name: string;
  specialty: string;
  scheduled_date: string;
  scheduled_time: string;
  status: string;
  location: string;
  appointment_type: string;
  preparation_notes: string;
}

export interface Prescription {
  id: string;
  medication_name: string;
  dosage: string;
  frequency: string;
  prescribed_date: string;
  expiry_date: string;
  status: string;
  doctor_name: string;
  instructions: string;
}

export interface HealthMetric {
  id: string;
  metric_type: string;
  value: string;
  unit: string;
  status: string;
  measured_at: string;
  notes?: string;
}

export interface UserProfile {
  id: string;
  full_name: string;
  email: string;
  emed_id: string;
  fayda_id: string;
  phone_number: string;
  date_of_birth: string;
  gender: string;
  address: string;
  emergency_contacts: any[];
  pin_set?: boolean;
  profile_picture_url?: string;
  roles?: string[];
}

export interface ProviderDashboardStats {
  today_patients: number;
  pending_appointments: number;
  active_cases: number;
  pending_lab_results: number;
  weekly_prescriptions: number;
}

export interface ProviderRecentPatient {
  id: number;
  name: string;
  age: number;
  last_visit: string | null;
  condition: string;
  status: string;
}

export interface ProviderTodaySchedule {
  id: number;
  time: string;
  patient: string;
  type: string;
  status: string;
}

export interface FacilityPatient {
  id: number;
  full_name: string;
  emed_id: string;
  blood_type: string;
  last_visit: string | null;
  date_of_birth?: string;
  gender?: string;
  address?: string;
  phone_number?: string;
  emergency_contacts?: any[];
  allergies?: string[];
  chronic_conditions?: string[];
  current_medications?: string[];
}

export interface MedicalRecord {
  id: string;
  patient_id?: string;
  patient_emed_id?: string;
  provider_emed_id?: string;
  record_type: string;
  title: string;
  description: string;
  provider_name: string;
  facility_name?: string;
  originating_facility?: any;
  diagnosis?: string;
  symptoms?: any;
  treatment?: string;
  notes?: string;
  visit_date: string;
  created_at?: string;
  updated_at?: string;
  attachments?: any[];
}

export interface UserRolesData {
  primary_role: string;
  active_roles?: string[];
  all_roles?: string[];
  roles?: any[];
  has_multiple_roles?: boolean;
  role_count?: number;
}

export interface CurrentRoleData {
  role: string;
  permissions?: string[];
}

class ApiService {
  private baseURL: string;
  private isRefreshing = false;
  private failedQueue: Array<{
    resolve: (value: any) => void;
    reject: (error: any) => void;
  }> = [];

  constructor() {
    this.baseURL = API_BASE_URL;
  }

  // Token management utilities
  private getStoredTokens(): { accessToken: string | null; refreshToken: string | null } {
    return {
      accessToken: localStorage.getItem('access_token'),
      refreshToken: localStorage.getItem('refresh_token')
    };
  }

  private setStoredTokens(accessToken: string, refreshToken: string): void {
    localStorage.setItem('access_token', accessToken);
    localStorage.setItem('refresh_token', refreshToken);
  }

  private clearStoredTokens(): void {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
  }

  private getAuthHeaders(): HeadersInit {
    const { accessToken } = this.getStoredTokens();
    if (accessToken) {
      return {
        'Authorization': `Bearer ${accessToken}`,
        'Content-Type': 'application/json',
      };
    }
    return {
      'Content-Type': 'application/json',
    };
  }

  private isTokenExpired(token: string): boolean {
    try {
      const payload = JSON.parse(atob(token.split('.')[1]));
      const expirationTime = payload.exp * 1000; // Convert to milliseconds
      const currentTime = Date.now();
      return currentTime >= expirationTime;
    } catch (error) {
      return true; // If we can't decode, assume expired
    }
  }

  private async refreshAccessToken(): Promise<string | null> {
    const { refreshToken } = this.getStoredTokens();
    
    if (!refreshToken) {
      return null;
    }

    try {
      const response = await fetch(`${this.baseURL}/api/token/refresh/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ refresh: refreshToken }),
      });

      if (response.ok) {
        const data = await response.json();
        this.setStoredTokens(data.access, data.refresh);
        return data.access;
      } else {
        // Refresh token is invalid, clear all tokens
        this.clearStoredTokens();
        return null;
      }
    } catch (error) {
      console.error('Token refresh failed:', error);
      this.clearStoredTokens();
      return null;
    }
  }

  private async handleResponse<T>(response: Response): Promise<ApiResponse<T>> {
    const data = await response.json();
    if (!response.ok) {
      return {
        success: false,
        error: data.error || `HTTP ${response.status}: ${response.statusText}`,
      };
    }
    return {
      success: true,
      data: data.data || data,
    };
  }

  private processQueue(error: any, token: string | null = null): void {
    this.failedQueue.forEach(({ resolve, reject }) => {
      if (error) {
        reject(error);
      } else {
        resolve(token);
      }
    });
    
    this.failedQueue = [];
  }

  private async handleTokenRefresh(): Promise<string | null> {
    if (this.isRefreshing) {
      return new Promise((resolve, reject) => {
        this.failedQueue.push({ resolve, reject });
      });
    }

    this.isRefreshing = true;

    try {
      const newToken = await this.refreshAccessToken();
      this.processQueue(null, newToken);
      return newToken;
    } catch (error) {
      this.processQueue(error, null);
      throw error;
    } finally {
      this.isRefreshing = false;
    }
  }

  // Authentication methods
  async login(credentials: { emed_id?: string; pin?: string; username?: string; password?: string }): Promise<ApiResponse<any>> {
    console.log('[ApiService] Attempting login with credentials:', credentials);
    let endpoint = '';
    let body: any = {};

    if (credentials.emed_id && credentials.pin) {
      endpoint = '/api/users/emed-id-login/';
      body = { emed_id: credentials.emed_id, pin: credentials.pin };
      console.log('[ApiService] Using eMedID/PIN login endpoint:', endpoint);
    } else if (credentials.username && credentials.password) {
      endpoint = '/api/token/'; // Assuming this is your username/password endpoint
      body = { username: credentials.username, password: credentials.password };
      console.log('[ApiService] Using username/password login endpoint:', endpoint);
    } else {
      console.error('[ApiService] Invalid login credentials provided.', credentials);
      return { success: false, error: "Invalid login credentials provided." };
    }

    try {
      const url = `${this.baseURL}${endpoint}`;
      console.log('[ApiService] Fetching URL:', url);
      const response = await fetch(url, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(body),
      });

      console.log('[ApiService] Received response:', response);

      if (!response.ok) {
        const errorData = await response.json();
        console.error('[ApiService] Login failed (response not ok):', response.status, errorData);
        return {
          success: false,
          error: errorData.detail || `HTTP ${response.status}: ${response.statusText}`,
        };
      }

      const data = await response.json();
      console.log('[ApiService] Raw response data:', data);
      console.log('[ApiService] Checking data.data:', data.data);
      console.log('[ApiService] data.data.access_token:', data.data?.access_token, 'Type:', typeof data.data?.access_token, 'Boolean:', !!data.data?.access_token);
      console.log('[ApiService] data.data.refresh_token:', data.data?.refresh_token, 'Type:', typeof data.data?.refresh_token, 'Boolean:', !!data.data?.refresh_token);

      if (data.data && data.data.access_token && data.data.refresh_token) {
        this.setStoredTokens(data.data.access_token, data.data.refresh_token);
        console.log('✅ Login successful, tokens stored');
        return {
          success: true,
          data: {
            access_token: data.data.access_token,
            refresh_token: data.data.refresh_token,
            user: data.data.user || null,
          },
        };
      } else {
        console.error('[ApiService] Login failed: Missing tokens in response. Condition failed.', data);
        return {
          success: false,
          error: data.detail || 'Login failed: Missing tokens in response.',
        };
      }
    } catch (error) {
      console.error('[ApiService] Network error during login:', error);
      return {
        success: false,
        error: error instanceof Error ? error.message : 'Network error. Please try again.',
      };
    }
  }

  async logout() {
    this.clearStoredTokens();
    console.log('✅ Logout successful, tokens cleared');
    return { success: true };
  }

  // Check if user is authenticated
  isAuthenticated(): boolean {
    const { accessToken } = this.getStoredTokens();
    return !!accessToken && !this.isTokenExpired(accessToken);
  }

  async request<T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<ApiResponse<T>> {
    try {
      const url = `${this.baseURL}${endpoint}`;
      
      // Get authentication token and check if it's expired
      const { accessToken, refreshToken } = this.getStoredTokens();
      let token = accessToken;
      
      // Check if token is expired and try to refresh
      if (token && this.isTokenExpired(token)) {
        console.log('🔄 Token expired, attempting refresh...');
        token = await this.handleTokenRefresh();
        
        if (!token) {
          // Refresh failed, redirect to login
          console.log('❌ Token refresh failed, redirecting to login...');
          window.location.href = '/auth/login';
          return {
            success: false,
            error: 'Authentication expired. Please login again.',
          };
        }
      }
      
      const headers: Record<string, string> = {
        'Content-Type': 'application/json',
      };
      
      // Add any additional headers from options
      if (options.headers) {
        Object.assign(headers, options.headers);
      }
      
      // Add Authorization header if token exists
      if (token) {
        headers['Authorization'] = `Bearer ${token}`;
        console.log('🔐 API Request with token:', { endpoint, hasToken: true });
      } else {
        console.log('⚠️ API Request without token:', { endpoint, hasToken: false });
      }
      
      const response = await fetch(url, {
        headers,
        ...options,
      });

      // Handle 401 Unauthorized - try token refresh
      if (response.status === 401 && refreshToken) {
        console.log('🔄 Received 401, attempting token refresh...');
        const newToken = await this.handleTokenRefresh();
        
        if (newToken) {
          // Retry the request with new token
          headers['Authorization'] = `Bearer ${newToken}`;
          const retryResponse = await fetch(url, {
            headers,
            ...options,
          });
          
          const retryData = await retryResponse.json();
          
          console.log('📡 API Response (retry):', { 
            endpoint, 
            status: retryResponse.status, 
            success: retryResponse.ok,
            data: retryData 
          });

          if (!retryResponse.ok) {
            return {
              success: false,
              error: retryData.error || `HTTP ${retryResponse.status}: ${retryResponse.statusText}`,
            };
          }

          return {
            success: true,
            data: retryData.data || retryData,
          };
        } else {
          // Refresh failed, redirect to login
          console.log('❌ Token refresh failed after 401, redirecting to login...');
          window.location.href = '/auth/login';
          return {
            success: false,
            error: 'Authentication expired. Please login again.',
          };
        }
      }

      const data = await response.json();
      return {
        success: true,
        data: data.data || data,
      };
    } catch (error) {
      return {
        success: false,
        error: error instanceof Error ? error.message : 'Network error',
      };
    }
  }

  // User Management APIs
  async getUserRoles(): Promise<ApiResponse<any>> {
    try {
      const response = await this.request('/api/users/roles/');
      return response;
    } catch (error) {
      return { success: false, error: 'Network error fetching user roles.' };
    }
  }

  async getUsers(params?: { role?: string; status?: string; search?: string }) {
    const queryParams = new URLSearchParams();
    if (params?.role) queryParams.append('role', params.role);
    if (params?.status) queryParams.append('status', params.status);
    if (params?.search) queryParams.append('search', params.search);

    return this.request(`/api/users/?${queryParams.toString()}`);
  }

  async getUser(userId: number) {
    return this.request(`/api/users/${userId}/`);
  }

  async registerHealthcareProvider(data: {
    fayda_id: string;
    first_name: string;
    last_name: string;
    email: string;
    phone_number: string;
    license_number: string;
    specialization: string;
    facility_id: string;
    role: string;
    qualifications?: string;
    verification_documents?: File[];
  }) {
    return this.request('/api/users/register/healthcare-provider/', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async registerPharmacist(data: {
    fayda_id: string;
    first_name: string;
    last_name: string;
    email: string;
    phone_number: string;
    license_number: string;
    pharmacy_id: string;
    verification_documents?: File[];
  }) {
    return this.request('/api/users/register/pharmacist/', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async registerSystemAdmin(data: {
    fayda_id: string;
    first_name: string;
    last_name: string;
    email: string;
    phone_number: string;
    admin_level: string;
    region?: string;
    verification_documents?: File[];
  }) {
    return this.request('/api/users/register/system-admin/', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  // Institution/Facility Management APIs
  async getFacilities(params?: { type?: string; status?: string; search?: string }) {
    const queryParams = new URLSearchParams();
    if (params?.type) queryParams.append('facility_type', params.type);
    if (params?.status) queryParams.append('is_active', params.status);
    if (params?.search) queryParams.append('search', params.search);

    return this.request(`/api/healthcare/facilities/?${queryParams.toString()}`);
  }

  async getFacility(facilityId: number) {
    return this.request(`/api/healthcare/facilities/${facilityId}/`);
  }

  async createFacility(data: {
    facility_id: string;
    name: string;
    facility_type: string;
    address: string;
    city: string;
    region: string;
    phone_number: string;
    administrator_name: string;
    administrator_contact: string;
    administrator_email: string;
    license_number?: string;
    is_connected_to_national_network?: boolean;
    can_share_records?: boolean;
    can_access_shared_records?: boolean;
  }) {
    return this.request('/api/healthcare/facilities/', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async updateFacility(facilityId: number, data: any) {
    return this.request(`/api/healthcare/facilities/${facilityId}/`, {
      method: 'PUT',
      body: JSON.stringify(data),
    });
  }

  // Facility Staff Management
  async getFacilityStaff(facilityId: number) {
    return this.request(`/api/healthcare/staff/?facility=${facilityId}`);
  }

  async createStaffMember(data: {
    user_id: number;
    facility_id: number;
    role: string;
    specialization?: string;
    license_number?: string;
    qualifications?: string;
    is_primary_facility?: boolean;
  }) {
    return this.request('/api/healthcare/staff/create_staff_member/', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async assignRole(staffId: number, data: { role: string; specialization?: string }) {
    return this.request(`/api/healthcare/staff/${staffId}/assign_role/`, {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  // Role Verification APIs
  async getPendingVerifications() {
    return this.request('/api/users/verification/pending/');
  }

  async getRoleVerifications(params?: { status?: string; role?: string; search?: string }) {
    const queryParams = new URLSearchParams();
    if (params?.status) queryParams.append('status', params.status);
    if (params?.role) queryParams.append('role', params.role);
    if (params?.search) queryParams.append('search', params.search);

    return this.request(`/api/users/all-verification-requests/?${queryParams.toString()}`);
  }

  async approveVerification(requestId: number, data: { notes?: string }) {
    return this.request(`/api/users/verification/requests/${requestId}/approve/`, {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async rejectVerification(requestId: number, data: { reason: string; notes?: string }) {
    return this.request(`/api/users/verification/requests/${requestId}/reject/`, {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  // User Management APIs
  async createUser(data: {
    first_name: string;
    last_name: string;
    email: string;
    fayda_id: string;
    roles: string[];
    is_active?: boolean;
    phone_number?: string;
    date_of_birth?: string;
    gender?: string;
    address?: string;
    emergency_contact?: string;
  }) {
    return this.request('/api/users/create/', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async updateUser(userId: number, data: {
    first_name?: string;
    last_name?: string;
    email?: string;
    fayda_id?: string;
    roles?: string[];
    is_active?: boolean;
    phone_number?: string;
    date_of_birth?: string;
    gender?: string;
    address?: string;
    emergency_contact?: string;
  }) {
    return this.request(`/api/users/${userId}/update/`, {
      method: 'PUT',
      body: JSON.stringify(data),
    });
  }

  async deleteUser(userId: number) {
    return this.request(`/api/users/${userId}/delete/`, {
      method: 'DELETE',
    });
  }

  async bulkActivateUsers(userIds: number[]) {
    return this.request('/api/users/bulk/activate/', {
      method: 'POST',
      body: JSON.stringify({ user_ids: userIds }),
    });
  }

  async bulkDeactivateUsers(userIds: number[]) {
    return this.request('/api/users/bulk/deactivate/', {
      method: 'POST',
      body: JSON.stringify({ user_ids: userIds }),
    });
  }

  async bulkDeleteUsers(userIds: number[]) {
    return this.request('/api/users/bulk/delete/', {
      method: 'POST',
      body: JSON.stringify({ user_ids: userIds }),
    });
  }

  async exportUsers(params?: { role?: string; status?: string; search?: string }) {
    const queryParams = new URLSearchParams();
    if (params?.role) queryParams.append('role', params.role);
    if (params?.status) queryParams.append('status', params.status);
    if (params?.search) queryParams.append('search', params.search);

    return this.request(`/api/users/export/?${queryParams.toString()}`, {
      method: 'GET',
    });
  }

  // Institution Management APIs
  async createInstitution(data: {
    name: string;
    facility_type: string;
    license_number: string;
    region: string;
    city: string;
    address: string;
    phone_number: string;
    email: string;
    facility_id?: string;
  }) {
    return this.request('/api/healthcare/facilities/', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async updateInstitution(facilityId: number, data: {
    name?: string;
    facility_type?: string;
    license_number?: string;
    region?: string;
    city?: string;
    address?: string;
    phone_number?: string;
    email?: string;
    facility_id?: string;
  }) {
    return this.request(`/api/healthcare/facilities/${facilityId}/`, {
      method: 'PUT',
      body: JSON.stringify(data),
    });
  }

  async deleteInstitution(facilityId: number) {
    return this.request(`/api/healthcare/facilities/${facilityId}/`, {
      method: 'DELETE',
    });
  }

  async approveInstitution(facilityId: number) {
    return this.request(`/api/healthcare/facilities/${facilityId}/approve/`, {
      method: 'POST',
    });
  }

  async rejectInstitution(facilityId: number, reason: string) {
    return this.request(`/api/healthcare/facilities/${facilityId}/reject/`, {
      method: 'POST',
      body: JSON.stringify({ reason }),
    });
  }

  async exportInstitutions(params?: { facility_type?: string; status?: string; region?: string; city?: string; search?: string }) {
    const queryParams = new URLSearchParams();
    if (params?.facility_type) queryParams.append('facility_type', params.facility_type);
    if (params?.status) queryParams.append('status', params.status);
    if (params?.region) queryParams.append('region', params.region);
    if (params?.city) queryParams.append('city', params.city);
    if (params?.search) queryParams.append('search', params.search);

    return this.request(`/api/healthcare/facilities/export/?${queryParams.toString()}`, {
      method: 'GET',
    });
  }

  // Export APIs
  async exportAuditLogs(params?: { action?: string; user_id?: string; resource_type?: string; start_date?: string; end_date?: string }) {
    const queryParams = new URLSearchParams();
    if (params?.action) queryParams.append('action', params.action);
    if (params?.user_id) queryParams.append('user_id', params.user_id);
    if (params?.resource_type) queryParams.append('resource_type', params.resource_type);
    if (params?.start_date) queryParams.append('start_date', params.start_date);
    if (params?.end_date) queryParams.append('end_date', params.end_date);

    return this.request(`/api/users/export/audit-logs/?${queryParams.toString()}`, {
      method: 'GET',
    });
  }

  async exportVerifications(params?: { status?: string; role?: string; start_date?: string; end_date?: string }) {
    const queryParams = new URLSearchParams();
    if (params?.status) queryParams.append('status', params.status);
    if (params?.role) queryParams.append('role', params.role);
    if (params?.start_date) queryParams.append('created_at__gte', params.start_date);
    if (params?.end_date) queryParams.append('created_at__lte', params.end_date);

    return this.request(`/api/users/export/verifications/?${queryParams.toString()}`, {
      method: 'GET',
    });
  }

  async exportSystemStats() {
    return this.request('/api/users/export/system-stats/', {
      method: 'GET',
    });
  }

  // Audit & Compliance APIs
  async getAuditLogs(params?: {
    action?: string;
    user_id?: number;
    resource_type?: string;
    start_date?: string;
    end_date?: string;
    page?: number;
  }) {
    const queryParams = new URLSearchParams();
    Object.entries(params || {}).forEach(([key, value]) => {
      if (value) queryParams.append(key, value.toString());
    });

    return this.request(`/api/users/audit/logs/?${queryParams.toString()}`);
  }

  async getAuditSummary() {
    return this.request('/api/users/audit/summary/');
  }

  async getComplianceReports() {
    return this.request('/api/users/audit/reports/');
  }

  async generateComplianceReport(data: {
    report_type: string;
    start_date: string;
    end_date: string;
    include_details: boolean;
  }) {
    return this.request('/api/users/audit/reports/generate/', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  // System Statistics APIs
  async getSystemStats() {
    return this.request('/api/users/audit/summary/');
  }

  // Provider Dashboard APIs
  async getProviderDashboardStats(): Promise<ApiResponse<ProviderDashboardStats>> {
    return this.request('/api/healthcare/provider/dashboard-stats/');
  }

  async getProviderRecentPatients(): Promise<ApiResponse<ProviderRecentPatient[]>> {
    return this.request('/api/healthcare/provider/recent-patients/');
  }

  async getProviderTodaySchedule(): Promise<ApiResponse<ProviderTodaySchedule[]>> {
    return this.request('/api/healthcare/provider/today-schedule/');
  }

  async getFacilityPatients(): Promise<ApiResponse<FacilityPatient[]>> {
    return this.request('/api/healthcare/provider/patients/');
  }

  async requestRecordAccess(patientIdentifier: string) {
    return this.request('/api/users/records/request-access/', {
      method: 'POST',
      body: JSON.stringify({ patient_identifier: patientIdentifier }),
    });
  }

  async getMedicalRecords(patientIdentifier: string, otp: string) {
    return this.request(`/api/healthcare/medical-records/?otp=${otp}`);
  }

  async getPatientByIdentifier(patientIdentifier: string) {
    return this.request(`/api/healthcare/patients/?patient_identifier=${patientIdentifier}`);
  }

  async createVisitRecord(data: {
    patient_identifier: string;
    visit_type: string;
    chief_complaint: string;
    symptoms: string;
    vital_signs: any;
    examination: string;
    diagnosis: string;
    treatment: string;
    medications: any[];
    follow_up: string;
    notes: string;
    facility_name?: string;
  }) {
    return this.request('/api/healthcare/create-visit-record/', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async getEmergencyAccesses() {
    return this.request('/api/users/emergency-accesses/');
  }

  // Emergency Plan Management
  async getPatientEmergencyPlan(): Promise<ApiResponse<any>> {
    return this.request('/api/healthcare/emergency-plans/');
  }

  async createEmergencyPlan(data: {
    blood_type?: string;
    allergies?: string[];
    chronic_conditions?: string[];
    emergency_instructions?: string;
    do_not_resuscitate?: boolean;
    organ_donor?: boolean;
    current_medications?: string[];
    recent_surgeries?: string[];
    allow_emergency_access?: boolean;
  }) {
    return this.request('/api/healthcare/emergency-plans/', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async updateEmergencyPlan(planId: number, data: {
    blood_type?: string;
    allergies?: string[];
    chronic_conditions?: string[];
    emergency_instructions?: string;
    do_not_resuscitate?: boolean;
    organ_donor?: boolean;
    current_medications?: string[];
    recent_surgeries?: string[];
    allow_emergency_access?: boolean;
  }) {
    return this.request(`/api/healthcare/emergency-plans/${planId}/`, {
      method: 'PUT',
      body: JSON.stringify(data),
    });
  }

  // Emergency Contact Management
  async getPatientEmergencyContacts(): Promise<ApiResponse<any[]>> {
    return this.request('/api/healthcare/emergency-contacts/');
  }

  async createEmergencyContact(data: {
    name: string;
    relationship: string;
    phone_number: string;
    email: string;
    address?: string;
    is_primary: boolean;
    can_access_medical_info: boolean;
  }) {
    return this.request('/api/healthcare/emergency-contacts/', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async updateEmergencyContact(contactId: number, data: {
    name: string;
    relationship: string;
    phone_number: string;
    email: string;
    address?: string;
    is_primary: boolean;
    can_access_medical_info: boolean;
  }) {
    return this.request(`/api/healthcare/emergency-contacts/${contactId}/`, {
      method: 'PUT',
      body: JSON.stringify(data),
    });
  }

  async deleteEmergencyContact(contactId: number) {
    return this.request(`/api/healthcare/emergency-contacts/${contactId}/`, {
      method: 'DELETE',
    });
  }

  // Fayda ID Emergency Access
  async validateFaydaId(data: {
    fayda_id: string;
    accessor_id?: string;
    location?: string;
    reason?: string;
  }) {
    return this.request('/api/healthcare/validate-fayda-id/', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async getEmergencyAccessByFayda(faydaId: string) {
    return this.request(`/api/healthcare/emergency-access-by-fayda/${faydaId}/`);
  }

  async parseFaydaQR(data: { qr_data: string }) {
    return this.request('/api/healthcare/parse-fayda-qr/', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  // Permission Management APIs
  async getAllPermissions() {
    return this.request('/api/users/permissions/all/');
  }

  async getUserPermissions(userId: number) {
    return this.request(`/api/users/permissions/user/${userId}/`);
  }

  async assignPermissionToUser(data: {
    user_id: number;
    permission_id: number;
    granted_by: number;
  }) {
    return this.request('/api/users/permissions/user/assign/', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async revokePermissionFromUser(data: {
    user_id: number;
    permission_id: number;
    revoked_by: number;
  }) {
    return this.request('/api/users/permissions/user/revoke/', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  // Cross-Facility Access APIs
  async getCrossFacilityAccess() {
    return this.request('/api/healthcare/cross-facility-access/');
  }

  async requestCrossFacilityAccess(data: {
    requesting_facility: number;
    target_facility: number;
    patient_id: number;
    access_reason: string;
    access_level: string;
  }) {
    return this.request('/api/healthcare/cross-facility-access/', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  // Patient Dashboard API
  async getPatientDashboard(): Promise<ApiResponse<PatientDashboardData>> {
    try {
      const response = await fetch(`${API_BASE_URL}/api/healthcare/patients/my_dashboard/`, {
        headers: this.getAuthHeaders(),
      });
      return this.handleResponse<PatientDashboardData>(response);
    } catch (error) {
      return { success: false, error: 'Network error' };
    }
  }

  // User Profile API
  async getUserProfile(): Promise<ApiResponse<UserProfile>> {
    try {
      const response = await fetch(`${API_BASE_URL}/api/users/profile/`, {
        headers: this.getAuthHeaders(),
      });
      return this.handleResponse<UserProfile>(response);
    } catch (error) {
      return { success: false, error: 'Network error' };
    }
  }

  // Appointments API
  async getPatientAppointments(): Promise<ApiResponse<Appointment[]>> {
    try {
      const response = await fetch(`${API_BASE_URL}/api/healthcare/appointments/`, {
        headers: this.getAuthHeaders(),
      });
      return this.handleResponse<Appointment[]>(response);
    } catch (error) {
      return { success: false, error: 'Network error' };
    }
  }

  // Prescriptions API
  async getPatientPrescriptions(): Promise<ApiResponse<Prescription[]>> {
    try {
      const response = await fetch(`${API_BASE_URL}/api/healthcare/prescriptions/`, {
        headers: this.getAuthHeaders(),
      });
      return this.handleResponse<Prescription[]>(response);
    } catch (error) {
      return { success: false, error: 'Network error' };
    }
  }

  // Health Metrics API
  async getPatientHealthMetrics(): Promise<ApiResponse<HealthMetric[]>> {
    try {
      const response = await fetch(`${API_BASE_URL}/api/healthcare/health-metrics/`, {
        headers: this.getAuthHeaders(),
      });
      return this.handleResponse<HealthMetric[]>(response);
    } catch (error) {
      return { success: false, error: 'Network error' };
    }
  }

  // Medical Records API
  async getPatientMedicalRecords(): Promise<ApiResponse<any[]>> {
    try {
      const response = await fetch(`${API_BASE_URL}/api/healthcare/medical-records/`, {
        headers: this.getAuthHeaders(),
      });
      return this.handleResponse<any[]>(response);
    } catch (error) {
      return { success: false, error: 'Network error' };
    }
  }

  async getPatientMedicalRecordsByOtp(patientIdentifier: string, otp: string): Promise<ApiResponse<any[]>> {
    try {
      const response = await fetch(`${API_BASE_URL}/api/healthcare/medical-records/?patient_id=${patientIdentifier}&otp=${otp}`, {
        headers: this.getAuthHeaders(),
      });
      return this.handleResponse<any[]>(response);
    } catch (error) {
      return { success: false, error: 'Network error' };
    }
  }

  async getPatientDetailsByIdentifier(identifier: string): Promise<ApiResponse<any>> {
    try {
      const url = `${API_BASE_URL}/api/healthcare/patient-details/${identifier}/`;
      console.log(`[DEBUG] Fetching patient details from: ${url}`);
      const response = await fetch(url, {
        headers: this.getAuthHeaders(),
      });
      return this.handleResponse<any>(response);
    } catch (error) {
      console.error(`[DEBUG] Network error in getPatientDetailsByIdentifier for ${identifier}:`, error);
      return { success: false, error: 'Network error' };
    }
  }

  // Test Results API
  async getPatientTestResults(): Promise<ApiResponse<any[]>> {
    try {
      const response = await fetch(`${API_BASE_URL}/api/healthcare/medical-records/?record_type=lab_result`, {
        headers: this.getAuthHeaders(),
      });
      return this.handleResponse<any[]>(response);
    } catch (error) {
      return { success: false, error: 'Network error' };
    }
  }

  // Book Appointment API
  async bookAppointment(appointmentData: any): Promise<ApiResponse<any>> {
    try {
      const response = await fetch(`${API_BASE_URL}/api/healthcare/appointments/`, {
        method: 'POST',
        headers: this.getAuthHeaders(),
        body: JSON.stringify(appointmentData),
      });
      return this.handleResponse<any>(response);
    } catch (error) {
      return { success: false, error: 'Network error' };
    }
  }

  // Request Prescription Refill API
  async requestPrescriptionRefill(prescriptionId: string): Promise<ApiResponse<any>> {
    try {
      const response = await fetch(`${API_BASE_URL}/api/healthcare/prescriptions/${prescriptionId}/refill_request/`, {
        method: 'POST',
        headers: this.getAuthHeaders(),
      });
      return this.handleResponse<any>(response);
    } catch (error) {
      return { success: false, error: 'Network error' };
    }
  }

  // AI Health Analysis API
  async analyzeSymptoms(symptoms: string[]): Promise<ApiResponse<any>> {
    try {
      const response = await fetch(`${API_BASE_URL}/api/healthcare/analyze-symptoms/`, {
        method: 'POST',
        headers: this.getAuthHeaders(),
        body: JSON.stringify({ symptoms }),
      });
      return this.handleResponse<any>(response);
    } catch (error) {
      return { success: false, error: 'Network error' };
    }
  }

  // Health Recommendations API
  async getHealthRecommendations(): Promise<ApiResponse<any>> {
    try {
      const response = await fetch(`${API_BASE_URL}/api/healthcare/health-recommendations/`, {
        headers: this.getAuthHeaders(),
      });
      return this.handleResponse<any>(response);
    } catch (error) {
      return { success: false, error: 'Network error' };
    }
  }

  // Medication Interactions API
  async checkMedicationInteractions(medications: string[]): Promise<ApiResponse<any>> {
    try {
      const response = await fetch(`${API_BASE_URL}/api/healthcare/medication-interactions/`, {
        method: 'POST',
        headers: this.getAuthHeaders(),
        body: JSON.stringify({ medications }),
      });
      return this.handleResponse<any>(response);
    } catch (error) {
      return { success: false, error: 'Network error' };
    }
  }

  async updateUserProfile(data: any): Promise<ApiResponse<any>> {
    return this.request('/api/users/profile/', { method: 'PUT', body: JSON.stringify(data) });
  }
}

// Export singleton instance
const USE_MOCK_API = typeof window !== 'undefined' && localStorage.getItem('demoMode') === 'true';

export const apiService = USE_MOCK_API ? mockApiService : new ApiService();


// Export types for better TypeScript support
export interface User {
  id: number;
  username: string;
  email: string;
  first_name: string;
  last_name: string;
  fayda_id: string;
  fayda_verified: boolean;
  is_active: boolean;
  date_joined: string;
  last_login: string;
  roles: string[];
  permissions: string[];
}

export interface HealthcareFacility {
  id: number;
  facility_id: string;
  name: string;
  facility_type: string;
  address: string;
  city: string;
  region: string;
  phone_number: string;
  administrator_name: string;
  administrator_contact: string;
  administrator_email: string;
  license_number: string;
  is_active: boolean;
  is_connected_to_national_network: boolean;
  can_share_records: boolean;
  can_access_shared_records: boolean;
  created_at: string;
  updated_at: string;
  staff_count: number;
  patient_count: number;
}

export interface FacilityStaff {
  id: number;
  user: User;
  facility: HealthcareFacility;
  role: string;
  specialization: string;
  license_number: string;
  qualifications: string;
  is_active: boolean;
  is_primary_facility: boolean;
  verification_status: string;
  assigned_date: string;
  verification_date: string;
}

export interface AuditLog {
  id: number;
  user: User;
  action: string;
  severity: string;
  resource_type: string;
  resource_id: string;
  resource_name: string;
  description: string;
  ip_address: string;
  user_agent: string;
  request_method: string;
  request_path: string;
  response_status: number;
  created_at: string;
}

export interface RoleVerificationRequest {
  id: number;
  user: User;
  requested_role: string;
  status: string;
  submitted_at: string;
  reviewed_at: string;
  reviewed_by: User;
  verification_notes: string;
  documents: any[];
}