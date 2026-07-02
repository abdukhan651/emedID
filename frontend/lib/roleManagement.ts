import { apiService } from "./api";

// Role management utilities for the frontend

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8000';

export interface UserRole {
  id: string;
  title: string;
  is_primary: boolean;
  is_verified: boolean;
  route: string;
  assigned_date: string;
}

export interface UserRolesData {
  roles: UserRole[];
  has_multiple_roles: boolean;
  primary_role: string | null;
  role_count: number;
}

export interface CurrentRoleData {
  current_role: string;
  role_data: UserRole | null;
  route: string | null;
}

// Role configuration
export const ROLE_CONFIG = {
  patient: {
    title: "Patient",
    description: "Access your health records, appointments, and medical history",
    icon: "User",
    color: "bg-blue-500",
    route: "/patient/dashboard",
  },
  doctor: {
    title: "Doctor",
    description: "Manage patient records, diagnoses, and treatment plans",
    icon: "Stethoscope",
    color: "bg-green-500",
    route: "/dashboard/provider",
  },
  nurse: {
    title: "Nurse",
    description: "Record vital signs, assist with patient care",
    icon: "Heart",
    color: "bg-pink-500",
    route: "/dashboard/provider",
  },
  admin: {
    title: "Administrator",
    description: "System management, user roles, and analytics",
    icon: "Settings",
    color: "bg-purple-500",
    route: "/admin",
  },
  pharmacist: {
    title: "Pharmacist",
    description: "Manage prescriptions and medication dispensing",
    icon: "Pill",
    color: "bg-orange-500",
    route: "/dashboard/provider",
  },
};

// API functions
export const roleAPI = {
  // Get user's roles
  async getUserRoles(): Promise<UserRolesData> {
    const response = await apiService.request('/api/users/roles/');
    
    if (!response.success) {
      throw new Error(response.error || 'Failed to fetch user roles');
    }
    
    return response.data as UserRolesData;
  },

  // Get current active role
  async getCurrentRole(): Promise<CurrentRoleData> {
    const response = await apiService.request('/api/users/current-role/');
    
    if (!response.success) {
      throw new Error(response.error || 'Failed to fetch current role');
    }
    
    return response.data as CurrentRoleData;
  },

  // Switch to a different role
  async switchRole(roleId: string): Promise<CurrentRoleData> {
    const response = await apiService.request('/api/users/switch-role/', {
      method: 'POST',
      body: JSON.stringify({ role: roleId }),
    });
    
    if (!response.success) {
      throw new Error(response.error || 'Failed to switch role');
    }
    
    const data = response.data;
    
    // Update the access token if a new one is provided
    if (data.access_token) {
      localStorage.setItem('access_token', data.access_token);
      console.log('🔄 Updated access token with new role information');
    }
    
    return data as CurrentRoleData;
  },
};

// Utility functions
export const roleUtils = {
  // Get role configuration
  getRoleConfig(roleId: string) {
    return ROLE_CONFIG[roleId as keyof typeof ROLE_CONFIG] || {
      title: roleId,
      description: "Role description not available",
      icon: "User",
      color: "bg-gray-500",
      route: "/dashboard",
    };
  },

  // Get role icon component
  getRoleIcon(roleId: string) {
    const config = this.getRoleConfig(roleId);
    return config.icon;
  },

  // Get role color
  getRoleColor(roleId: string) {
    const config = this.getRoleConfig(roleId);
    return config.color;
  },

  // Get role description
  getRoleDescription(roleId: string) {
    const config = this.getRoleConfig(roleId);
    return config.description;
  },

  // Check if user has a specific role
  hasRole(userRoles: UserRole[], roleId: string): boolean {
    return userRoles.some(role => role.id === roleId && role.is_verified);
  },

  // Get primary role
  getPrimaryRole(userRoles: UserRole[]): UserRole | null {
    return userRoles.find(role => role.is_primary) || null;
  },

  // Get verified roles only
  getVerifiedRoles(userRoles: UserRole[]): UserRole[] {
    return userRoles.filter(role => role.is_verified);
  },
}; 