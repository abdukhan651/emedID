import { useState, useEffect, useCallback } from 'react';
import { apiService, User, HealthcareFacility, AuditLog, RoleVerificationRequest } from '@/lib/api';

// Hook for managing users data
export function useUsers() {
  const [users, setUsers] = useState<User[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [filters, setFilters] = useState({
    role: '',
    status: '',
    search: '',
  });

  const fetchUsers = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      const response = await apiService.getUsers(filters);
      
      if (response.success && response.data) {
        setUsers(response.data.results || response.data);
      } else {
        setError(response.error || 'Failed to fetch users');
      }
    } catch (err) {
      setError('Network error while fetching users');
    } finally {
      setLoading(false);
    }
  }, [filters]);

  const updateFilters = useCallback((newFilters: Partial<typeof filters>) => {
    setFilters(prev => ({ ...prev, ...newFilters }));
  }, []);

  useEffect(() => {
    fetchUsers();
  }, [fetchUsers]);

  return {
    users,
    loading,
    error,
    filters,
    updateFilters,
    refetch: fetchUsers,
  };
}

// Hook for managing facilities data
export function useFacilities() {
  const [facilities, setFacilities] = useState<HealthcareFacility[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [filters, setFilters] = useState({
    type: '',
    status: '',
    search: '',
  });

  const fetchFacilities = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      const response = await apiService.getFacilities(filters);
      
      if (response.success && response.data) {
        setFacilities(response.data.results || response.data);
      } else {
        setError(response.error || 'Failed to fetch facilities');
      }
    } catch (err) {
      setError('Network error while fetching facilities');
    } finally {
      setLoading(false);
    }
  }, [filters]);

  const updateFilters = useCallback((newFilters: Partial<typeof filters>) => {
    setFilters(prev => ({ ...prev, ...newFilters }));
  }, []);

  useEffect(() => {
    fetchFacilities();
  }, [fetchFacilities]);

  return {
    facilities,
    loading,
    error,
    filters,
    updateFilters,
    refetch: fetchFacilities,
  };
}

// Hook for managing audit logs
export function useAuditLogs() {
  const [auditLogs, setAuditLogs] = useState<AuditLog[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [filters, setFilters] = useState({
    action: '',
    user_id: '',
    resource_type: '',
    start_date: '',
    end_date: '',
    page: 1,
  });

  const fetchAuditLogs = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      const response = await apiService.getAuditLogs({ ...filters, user_id: filters.user_id ? parseInt(filters.user_id) : undefined });
      
      if (response.success && response.data) {
        setAuditLogs(response.data.results || response.data);
      } else {
        setError(response.error || 'Failed to fetch audit logs');
      }
    } catch (err) {
      setError('Network error while fetching audit logs');
    } finally {
      setLoading(false);
    }
  }, [filters]);

  const updateFilters = useCallback((newFilters: Partial<typeof filters>) => {
    setFilters(prev => ({ ...prev, ...newFilters }));
  }, []);

  useEffect(() => {
    fetchAuditLogs();
  }, [fetchAuditLogs]);

  return {
    auditLogs,
    loading,
    error,
    filters,
    updateFilters,
    refetch: fetchAuditLogs,
  };
}

// Hook for managing role verification requests
export function useRoleVerifications() {
  const [verifications, setVerifications] = useState<RoleVerificationRequest[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchVerifications = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      const response = await apiService.getPendingVerifications();
      
      if (response.success && response.data) {
        setVerifications(response.data.results || response.data);
      } else {
        setError(response.error || 'Failed to fetch verification requests');
      }
    } catch (err) {
      setError('Network error while fetching verification requests');
    } finally {
      setLoading(false);
    }
  }, []);

  const approveVerification = useCallback(async (requestId: number, notes?: string) => {
    try {
      const response = await apiService.approveVerification(requestId, { notes });
      if (response.success) {
        // Refresh the list after approval
        fetchVerifications();
        return { success: true };
      } else {
        return { success: false, error: response.error };
      }
    } catch (err) {
      return { success: false, error: 'Network error' };
    }
  }, [fetchVerifications]);

  const rejectVerification = useCallback(async (requestId: number, reason: string, notes?: string) => {
    try {
      const response = await apiService.rejectVerification(requestId, { reason, notes });
      if (response.success) {
        // Refresh the list after rejection
        fetchVerifications();
        return { success: true };
      } else {
        return { success: false, error: response.error };
      }
    } catch (err) {
      return { success: false, error: 'Network error' };
    }
  }, [fetchVerifications]);

  useEffect(() => {
    fetchVerifications();
  }, [fetchVerifications]);

  return {
    verifications,
    loading,
    error,
    approveVerification,
    rejectVerification,
    refetch: fetchVerifications,
  };
}

// Hook for managing system statistics
export function useSystemStats() {
  const [stats, setStats] = useState({
    totalUsers: 0,
    activeProviders: 0,
    registeredInstitutions: 0,
    dailyTransactions: 0,
    systemHealth: {
      database: 0,
      api: 0,
      security: 0,
    },
  });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchStats = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      const response = await apiService.getSystemStats();
      
      if (response.success && response.data) {
        setStats(response.data);
      } else {
        setError(response.error || 'Failed to fetch system statistics');
      }
    } catch (err) {
      setError('Network error while fetching system statistics');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchStats();
  }, [fetchStats]);

  return {
    stats,
    loading,
    error,
    refetch: fetchStats,
  };
}

// Hook for managing emergency accesses
export function useEmergencyAccesses() {
  const [emergencyAccesses, setEmergencyAccesses] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchEmergencyAccesses = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      const response = await apiService.getEmergencyAccesses();
      
      if (response.success && response.data) {
        setEmergencyAccesses(response.data.results || response.data);
      } else {
        setError(response.error || 'Failed to fetch emergency accesses');
      }
    } catch (err) {
      setError('Network error while fetching emergency accesses');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchEmergencyAccesses();
  }, [fetchEmergencyAccesses]);

  return {
    emergencyAccesses,
    loading,
    error,
    refetch: fetchEmergencyAccesses,
  };
} 