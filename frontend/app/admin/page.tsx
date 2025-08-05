"use client"

import { useState, useEffect } from "react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Breadcrumb } from "@/components/ui/breadcrumb"
import { useToast } from "@/hooks/use-toast"
import { getBreadcrumbs } from "@/lib/breadcrumbs"
import { apiService } from "@/lib/api"
import { UserCreateForm } from "@/components/UserCreateForm"
import { InstitutionCreateForm } from "@/components/InstitutionCreateForm"
import {
  Settings,
  Users,
  Building,
  Database,
  RefreshCw,
  CheckCircle,
  XCircle,
  Eye,
  Edit,
  Trash2,
  Search,
  Plus,
  Download,
  UserCheck,
  UserX,
  Clock,
  Shield,
  FileText,
} from "lucide-react"

export default function AdminDashboard() {
  const { toast } = useToast()
  const [selectedTab, setSelectedTab] = useState("overview")
  const [isProcessingAction, setIsProcessingAction] = useState(false)
  const [systemStats, setSystemStats] = useState({
    totalUsers: 0,
    activeProviders: 0,
    registeredInstitutions: 0,
    dailyTransactions: 0,
    pendingVerifications: 0,
    totalAuditLogs: 0,
    systemUptime: 0,
    lastBackup: "",
  })
  const [systemHealth, setSystemHealth] = useState(true)
  
  // User management state
  const [users, setUsers] = useState<any[]>([])
  const [usersLoading, setUsersLoading] = useState(false)
  const [usersError, setUsersError] = useState("")
  const [userSearchTerm, setUserSearchTerm] = useState("")
  const [selectedUsers, setSelectedUsers] = useState<Set<number>>(new Set())
  const [bulkAction, setBulkAction] = useState("")
  const [userFilters, setUserFilters] = useState({
    role: "",
    status: "",
    dateJoined: "",
  })
  const [showUserFilters, setShowUserFilters] = useState(false)
  const [showCreateUserForm, setShowCreateUserForm] = useState(false)
  const [showCreateInstitutionForm, setShowCreateInstitutionForm] = useState(false)

  // Institution management state
  const [facilities, setFacilities] = useState<any[]>([])
  const [facilitiesLoading, setFacilitiesLoading] = useState(false)
  const [facilitiesError, setFacilitiesError] = useState("")
  const [facilitySearchTerm, setFacilitySearchTerm] = useState("")

  // Audit logs state
  const [auditLogs, setAuditLogs] = useState<any[]>([])
  const [logsLoading, setLogsLoading] = useState(false)
  const [logsError, setLogsError] = useState("")

  // Role verification state
  const [roleVerifications, setRoleVerifications] = useState<any[]>([])
  const [verificationsLoading, setVerificationsLoading] = useState(false)
  const [verificationsError, setVerificationsError] = useState("")
  const [verificationSearchTerm, setVerificationSearchTerm] = useState("")

  // Load initial data
  useEffect(() => {
    handleRefreshData()
    loadUsers()
    loadFacilities()
    loadAuditLogs()
    loadRoleVerifications()
  }, [])

  // Auto-refresh data every 5 minutes
  useEffect(() => {
    const interval = setInterval(() => {
      if (selectedTab === "overview") {
        handleRefreshData()
      }
      if (selectedTab === "users") {
        loadUsers()
      }
      if (selectedTab === "institutions") {
        loadFacilities()
      }
      if (selectedTab === "verifications") {
        loadRoleVerifications()
      }
      if (selectedTab === "logs") {
        loadAuditLogs()
      }
    }, 5 * 60 * 1000) // 5 minutes

    return () => clearInterval(interval)
  }, [selectedTab])

  const loadUsers = async () => {
    try {
      setUsersLoading(true)
      setUsersError("")
      const response = await apiService.getUsers()
      if (response.success) {
        setUsers((response.data as any[]) || [])
      } else {
        setUsersError(response.error || "Failed to load users")
      }
    } catch (error) {
      setUsersError("Failed to load users")
    } finally {
      setUsersLoading(false)
    }
  }

  const loadFacilities = async () => {
    try {
      setFacilitiesLoading(true)
      setFacilitiesError("")
      const response = await apiService.getFacilities()
      if (response.success) {
        setFacilities((response.data as any[]) || [])
      } else {
        setFacilitiesError(response.error || "Failed to load facilities")
      }
    } catch (error) {
      setFacilitiesError("Failed to load facilities")
    } finally {
      setFacilitiesLoading(false)
    }
  }

  const loadAuditLogs = async () => {
    try {
      setLogsLoading(true)
      setLogsError("")
      const response = await apiService.getAuditLogs()
      if (response.success) {
        setAuditLogs((response.data as any[]) || [])
      } else {
        setLogsError(response.error || "Failed to load audit logs")
      }
    } catch (error) {
      setLogsError("Failed to load audit logs")
    } finally {
      setLogsLoading(false)
    }
  }

  const loadRoleVerifications = async () => {
    try {
      setVerificationsLoading(true)
      setVerificationsError("")
      const response = await apiService.getRoleVerifications()
      if (response.success) {
        setRoleVerifications((response.data as any[]) || [])
      } else {
        setVerificationsError(response.error || "Failed to load role verifications")
      }
    } catch (error) {
      setVerificationsError("Failed to load role verifications")
    } finally {
      setVerificationsLoading(false)
    }
  }

  const handleRefreshData = async () => {
    try {
      setIsProcessingAction(true)
      
      // Fetch system stats from backend
      const statsResponse = await apiService.getSystemStats()
      if (statsResponse.success) {
        const data = statsResponse.data as any
        setSystemStats({
          totalUsers: data.totalUsers || 0,
          activeProviders: data.activeProviders || 0,
          registeredInstitutions: data.registeredInstitutions || 0,
          dailyTransactions: data.dailyTransactions || 0,
          pendingVerifications: data.pendingVerifications || 0,
          totalAuditLogs: data.totalAuditLogs || 0,
          systemUptime: data.systemUptime || 0,
          lastBackup: data.lastBackup || "",
        })
        setSystemHealth(true)
        toast({
          title: "Data Refreshed",
          description: "All system data has been refreshed successfully.",
        })
      } else {
        throw new Error(statsResponse.error)
      }
    } catch (error) {
      setSystemHealth(false)
      toast({
        title: "Refresh Failed",
        description: "Failed to refresh system data. Please try again.",
        variant: "destructive",
      })
    } finally {
      setIsProcessingAction(false)
    }
  }

  const handleUserAction = async (action: string, user: any) => {
    switch (action) {
      case "view":
        toast({
          title: "View User",
          description: `Viewing details for ${user.first_name} ${user.last_name}`,
        })
        break
      case "edit":
        toast({
          title: "Edit User",
          description: `Editing user: ${user.first_name} ${user.last_name}`,
        })
        break
      case "delete":
        if (confirm(`Are you sure you want to delete user: ${user.first_name} ${user.last_name}?`)) {
          try {
            setIsProcessingAction(true)
            const response = await apiService.deleteUser(user.id)
            if (response.success) {
              toast({
                title: "User Deleted",
                description: `User ${user.first_name} ${user.last_name} has been deleted.`,
              })
              loadUsers()
            } else {
              throw new Error(response.error)
            }
          } catch (error) {
            toast({
              title: "Delete Failed",
              description: "Failed to delete user. Please try again.",
              variant: "destructive",
            })
          } finally {
            setIsProcessingAction(false)
          }
        }
        break
    }
  }

  const handleInstitutionAction = async (action: string, facility: any) => {
    switch (action) {
      case "view":
        toast({
          title: "View Institution",
          description: `Viewing details for ${facility.name}`,
        })
        break
      case "approve":
        try {
          setIsProcessingAction(true)
          const response = await apiService.approveInstitution(facility.id)
          if (response.success) {
            toast({
              title: "Institution Approved",
              description: `Institution ${facility.name} has been approved.`,
            })
            loadFacilities()
          } else {
            throw new Error(response.error)
          }
        } catch (error) {
          toast({
            title: "Approval Failed",
            description: "Failed to approve institution. Please try again.",
            variant: "destructive",
          })
        } finally {
          setIsProcessingAction(false)
        }
        break
      case "reject":
        const reason = prompt("Please provide a reason for rejection:")
        if (reason) {
          try {
            setIsProcessingAction(true)
            const response = await apiService.rejectInstitution(facility.id, reason)
            if (response.success) {
              toast({
                title: "Institution Rejected",
                description: `Institution ${facility.name} has been rejected.`,
              })
              loadFacilities()
            } else {
              throw new Error(response.error)
            }
          } catch (error) {
            toast({
              title: "Rejection Failed",
              description: "Failed to reject institution. Please try again.",
              variant: "destructive",
            })
          } finally {
            setIsProcessingAction(false)
          }
        }
        break
    }
  }

  const handleBulkUserAction = async () => {
    if (!bulkAction || selectedUsers.size === 0) return

    try {
      setIsProcessingAction(true)
      const userIds = Array.from(selectedUsers)
      
      switch (bulkAction) {
        case "activate":
          const activateResponse = await apiService.bulkActivateUsers(userIds)
          if (activateResponse.success) {
            const data = activateResponse.data as any
            toast({
              title: "Users Activated",
              description: `${data.activated_count} users have been activated.`,
            })
          } else {
            throw new Error(activateResponse.error)
          }
          break
        case "deactivate":
          const deactivateResponse = await apiService.bulkDeactivateUsers(userIds)
          if (deactivateResponse.success) {
            const data = deactivateResponse.data as any
            toast({
              title: "Users Deactivated",
              description: `${data.deactivated_count} users have been deactivated.`,
            })
          } else {
            throw new Error(deactivateResponse.error)
          }
          break
        case "delete":
          if (confirm(`Are you sure you want to delete ${userIds.length} users? This action cannot be undone.`)) {
            const deleteResponse = await apiService.bulkDeleteUsers(userIds)
            if (deleteResponse.success) {
              const data = deleteResponse.data as any
              toast({
                title: "Users Deleted",
                description: `${data.deleted_count} users have been deleted.`,
              })
            } else {
              throw new Error(deleteResponse.error)
            }
          } else {
            return
          }
          break
      }
      
      setSelectedUsers(new Set())
      setBulkAction("")
      loadUsers()
    } catch (error) {
      toast({
        title: "Bulk Action Failed",
        description: "Failed to perform bulk action. Please try again.",
        variant: "destructive",
      })
    } finally {
      setIsProcessingAction(false)
    }
  }

  const toggleUserSelection = (userId: number) => {
    const newSelected = new Set(selectedUsers)
    if (newSelected.has(userId)) {
      newSelected.delete(userId)
    } else {
      newSelected.add(userId)
    }
    setSelectedUsers(newSelected)
  }

  const selectAllUsers = () => {
    if (selectedUsers.size === filteredUsers.length) {
      setSelectedUsers(new Set())
    } else {
      setSelectedUsers(new Set(filteredUsers.map((user: any) => user.id)))
    }
  }

  const exportData = async (type: string) => {
    try {
      setIsProcessingAction(true)
      
      switch (type) {
        case "users":
          const userResponse = await apiService.exportUsers({
            role: userFilters.role,
            status: userFilters.status,
            search: userSearchTerm
          })
          if (userResponse.success) {
            // Create download link
            const blob = new Blob([userResponse.data as BlobPart], { type: 'text/csv' })
            const url = window.URL.createObjectURL(blob)
            const a = document.createElement('a')
            a.href = url
            a.download = `users_export_${new Date().toISOString().split('T')[0]}.csv`
            document.body.appendChild(a)
            a.click()
            window.URL.revokeObjectURL(url)
            document.body.removeChild(a)
            
            toast({
              title: "Export Complete",
              description: "User data has been exported successfully.",
            })
          } else {
            throw new Error(userResponse.error)
          }
          break
        case "audit_logs":
          const auditResponse = await apiService.exportAuditLogs()
          if (auditResponse.success) {
            // Create download link
            const blob = new Blob([auditResponse.data as BlobPart], { type: 'text/csv' })
            const url = window.URL.createObjectURL(blob)
            const a = document.createElement('a')
            a.href = url
            a.download = `audit_logs_export_${new Date().toISOString().split('T')[0]}.csv`
            document.body.appendChild(a)
            a.click()
            window.URL.revokeObjectURL(url)
            document.body.removeChild(a)
            
            toast({
              title: "Export Complete",
              description: "Audit logs have been exported successfully.",
            })
          } else {
            throw new Error(auditResponse.error)
          }
          break
        case "verifications":
          const verificationResponse = await apiService.exportVerifications()
          if (verificationResponse.success) {
            // Create download link
            const blob = new Blob([verificationResponse.data as BlobPart], { type: 'text/csv' })
            const url = window.URL.createObjectURL(blob)
            const a = document.createElement('a')
            a.href = url
            a.download = `verifications_export_${new Date().toISOString().split('T')[0]}.csv`
            document.body.appendChild(a)
            a.click()
            window.URL.revokeObjectURL(url)
            document.body.removeChild(a)
            
            toast({
              title: "Export Complete",
              description: "Verification data has been exported successfully.",
            })
          } else {
            throw new Error(verificationResponse.error)
          }
          break
        case "system_stats":
          const statsResponse = await apiService.exportSystemStats()
          if (statsResponse.success) {
            // Create download link
            const blob = new Blob([statsResponse.data as BlobPart], { type: 'text/csv' })
            const url = window.URL.createObjectURL(blob)
            const a = document.createElement('a')
            a.href = url
            a.download = `system_stats_export_${new Date().toISOString().split('T')[0]}.csv`
            document.body.appendChild(a)
            a.click()
            window.URL.revokeObjectURL(url)
            document.body.removeChild(a)
            
            toast({
              title: "Export Complete",
              description: "System statistics have been exported successfully.",
            })
          } else {
            throw new Error(statsResponse.error)
          }
          break
      }
    } catch (error) {
      toast({
        title: "Export Failed",
        description: "Failed to export data. Please try again.",
        variant: "destructive",
      })
    } finally {
      setIsProcessingAction(false)
    }
  }

  const handleVerificationAction = async (action: string, verification: any) => {
    switch (action) {
      case "view":
        toast({
          title: "View Verification",
          description: `Viewing verification request for ${verification.user?.first_name} ${verification.user?.last_name}`,
        })
        break
      case "approve":
        try {
          setIsProcessingAction(true)
          const response = await apiService.approveVerification(verification.id, {
            notes: "Approved by system administrator"
          })
          if (response.success) {
            toast({
              title: "Verification Approved",
              description: `Role verification for ${verification.user?.first_name} ${verification.user?.last_name} has been approved.`,
            })
            loadRoleVerifications()
          } else {
            throw new Error(response.error)
          }
        } catch (error) {
          toast({
            title: "Approval Failed",
            description: "Failed to approve verification. Please try again.",
            variant: "destructive",
          })
        } finally {
          setIsProcessingAction(false)
        }
        break
      case "reject":
        const reason = prompt("Please provide a reason for rejection:")
        if (reason) {
          try {
            setIsProcessingAction(true)
            const response = await apiService.rejectVerification(verification.id, {
              reason: reason,
              notes: "Rejected by system administrator"
            })
            if (response.success) {
              toast({
                title: "Verification Rejected",
                description: `Role verification for ${verification.user?.first_name} ${verification.user?.last_name} has been rejected.`,
              })
              loadRoleVerifications()
            } else {
              throw new Error(response.error)
            }
          } catch (error) {
            toast({
              title: "Rejection Failed",
              description: "Failed to reject verification. Please try again.",
              variant: "destructive",
            })
          } finally {
            setIsProcessingAction(false)
          }
        }
        break
    }
  }

  const filteredUsers = users.filter((user: any) => {
    // Search filter
    const matchesSearch = 
      user.first_name?.toLowerCase().includes(userSearchTerm.toLowerCase()) ||
      user.last_name?.toLowerCase().includes(userSearchTerm.toLowerCase()) ||
      user.email?.toLowerCase().includes(userSearchTerm.toLowerCase()) ||
      user.fayda_id?.includes(userSearchTerm)

    // Role filter
    const matchesRole = !userFilters.role || user.roles?.includes(userFilters.role)

    // Status filter
    const matchesStatus = !userFilters.status || 
      (userFilters.status === 'active' && user.is_active) ||
      (userFilters.status === 'inactive' && !user.is_active)

    // Date filter
    const matchesDate = !userFilters.dateJoined || 
      new Date(user.date_joined).toDateString() === new Date(userFilters.dateJoined).toDateString()

    return matchesSearch && matchesRole && matchesStatus && matchesDate
  })

  const filteredFacilities = facilities.filter((facility: any) =>
    facility.name?.toLowerCase().includes(facilitySearchTerm.toLowerCase()) ||
    facility.license_number?.includes(facilitySearchTerm) ||
    facility.city?.toLowerCase().includes(facilitySearchTerm.toLowerCase()) ||
    facility.facility_type?.toLowerCase().includes(facilitySearchTerm.toLowerCase())
  )

  const filteredVerifications = roleVerifications.filter((verification: any) =>
    verification.user?.first_name?.toLowerCase().includes(verificationSearchTerm.toLowerCase()) ||
    verification.user?.last_name?.toLowerCase().includes(verificationSearchTerm.toLowerCase()) ||
    verification.user?.email?.toLowerCase().includes(verificationSearchTerm.toLowerCase()) ||
    verification.requested_role?.toLowerCase().includes(verificationSearchTerm.toLowerCase()) ||
    verification.status?.toLowerCase().includes(verificationSearchTerm.toLowerCase())
  )

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Breadcrumb */}
      <div className="bg-white/80 backdrop-blur-sm border-b">
        <div className="container mx-auto px-4 py-2">
          <Breadcrumb items={getBreadcrumbs('adminDashboard')} />
        </div>
      </div>

      {/* Header */}
      <div className="bg-white shadow-sm border-b">
        <div className="container mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <div className="w-10 h-10 bg-purple-600 rounded-full flex items-center justify-center">
                <Settings className="w-5 h-5 text-white" />
              </div>
              <div>
                <h1 className="text-xl font-semibold">System Administration</h1>
                <p className="text-sm text-gray-600">eMedID Management Console</p>
              </div>
            </div>
            <div className="flex items-center gap-2">
              <Button 
                variant="outline" 
                size="sm" 
                onClick={handleRefreshData}
                disabled={isProcessingAction}
              >
                <RefreshCw className={`w-4 h-4 mr-2 ${isProcessingAction ? 'animate-spin' : ''}`} />
                {isProcessingAction ? 'Refreshing...' : 'Refresh'}
              </Button>
              <Badge 
                variant={systemHealth ? "outline" : "destructive"} 
                className={systemHealth ? "text-green-600" : "text-red-600"}
              >
                {systemHealth ? (
                  <>
                    <CheckCircle className="w-3 h-3 mr-1" />
                    System Healthy
                  </>
                ) : (
                  <>
                    <XCircle className="w-3 h-3 mr-1" />
                    System Error
                  </>
                )}
              </Badge>
            </div>
          </div>
        </div>
      </div>

      <div className="container mx-auto px-4 py-6">
        <Tabs value={selectedTab} onValueChange={setSelectedTab} className="space-y-6">
          <TabsList className="grid w-full grid-cols-5">
            <TabsTrigger value="overview">Overview</TabsTrigger>
            <TabsTrigger value="users">Users</TabsTrigger>
            <TabsTrigger value="institutions">Institutions</TabsTrigger>
            <TabsTrigger value="verifications">Verifications</TabsTrigger>
            <TabsTrigger value="logs">Logs</TabsTrigger>
          </TabsList>

          <TabsContent value="overview" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Settings className="w-5 h-5" />
                  System Overview
                </CardTitle>
                <CardDescription>Welcome to the eMedID Administration Console</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="grid md:grid-cols-4 gap-6">
                  <Card>
                    <CardHeader className="pb-2">
                      <CardTitle className="text-sm font-medium">Total Users</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="text-2xl font-bold">{systemStats.totalUsers.toLocaleString()}</div>
                      <p className="text-xs text-green-600">+12% this month</p>
                    </CardContent>
                  </Card>

                  <Card>
                    <CardHeader className="pb-2">
                      <CardTitle className="text-sm font-medium">Active Providers</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="text-2xl font-bold">{systemStats.activeProviders}</div>
                      <p className="text-xs text-blue-600">+5% this week</p>
                    </CardContent>
                  </Card>

                  <Card>
                    <CardHeader className="pb-2">
                      <CardTitle className="text-sm font-medium">Institutions</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="text-2xl font-bold">{systemStats.registeredInstitutions}</div>
                      <p className="text-xs text-gray-600">Registered</p>
                    </CardContent>
                  </Card>

                  <Card>
                    <CardHeader className="pb-2">
                      <CardTitle className="text-sm font-medium">Pending Verifications</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="text-2xl font-bold">{systemStats.pendingVerifications}</div>
                      <p className="text-xs text-orange-600">Requires attention</p>
                    </CardContent>
                  </Card>
                </div>

                <div className="grid md:grid-cols-3 gap-6 mt-6">
                  <Card>
                    <CardHeader className="pb-2">
                      <CardTitle className="text-sm font-medium">Daily Transactions</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="text-2xl font-bold">{systemStats.dailyTransactions.toLocaleString()}</div>
                      <p className="text-xs text-purple-600">Today's activity</p>
                    </CardContent>
                  </Card>

                  <Card>
                    <CardHeader className="pb-2">
                      <CardTitle className="text-sm font-medium">Audit Logs</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="text-2xl font-bold">{systemStats.totalAuditLogs.toLocaleString()}</div>
                      <p className="text-xs text-gray-600">Total records</p>
                    </CardContent>
                  </Card>

                  <Card>
                    <CardHeader className="pb-2">
                      <CardTitle className="text-sm font-medium">System Uptime</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="text-2xl font-bold">{systemStats.systemUptime}%</div>
                      <p className="text-xs text-green-600">Excellent</p>
                    </CardContent>
                  </Card>
                </div>

                {systemStats.lastBackup && (
                  <div className="mt-6 p-4 bg-blue-50 rounded-lg">
                    <div className="flex items-center gap-2">
                      <Database className="w-4 h-4 text-blue-600" />
                      <span className="text-sm font-medium text-blue-800">Last Backup</span>
                    </div>
                    <p className="text-sm text-blue-600 mt-1">
                      {systemStats.lastBackup}
                    </p>
                  </div>
                )}
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="users" className="space-y-6">
            <Card>
              <CardHeader>
                <div className="flex items-center justify-between">
                  <div>
                    <CardTitle className="flex items-center gap-2">
                      <Users className="w-5 h-5" />
                      User Management
                    </CardTitle>
                    <CardDescription>Manage user roles and permissions across the system</CardDescription>
                  </div>
                  <div className="flex gap-2">
                    <Button variant="outline" onClick={() => exportData("users")} disabled={isProcessingAction}>
                      <Download className="w-4 h-4 mr-2" />
                      Export
                    </Button>
                    <Button onClick={() => setShowCreateUserForm(true)}>
                      <Plus className="w-4 h-4 mr-2" />
                      Add User
                    </Button>
                  </div>
                </div>
              </CardHeader>
              <CardContent>
                <div className="flex gap-4 mb-6">
                  <div className="flex-1">
                    <input
                      type="text"
                      placeholder="Search users by name, email, or Fayda ID..."
                      value={userSearchTerm}
                      onChange={(e) => setUserSearchTerm(e.target.value)}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-purple-500"
                    />
                  </div>
                  <Button variant="outline">
                    <Search className="w-4 h-4 mr-2" />
                    Search
                  </Button>
                  <Button 
                    variant="outline" 
                    onClick={() => setShowUserFilters(!showUserFilters)}
                  >
                    <FileText className="w-4 h-4 mr-2" />
                    Filters
                  </Button>
                </div>

                {showUserFilters && (
                  <div className="mb-6 p-4 bg-gray-50 rounded-lg">
                    <div className="grid md:grid-cols-3 gap-4">
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-1">
                          Role
                        </label>
                        <select
                          value={userFilters.role}
                          onChange={(e) => setUserFilters({...userFilters, role: e.target.value})}
                          className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-purple-500"
                        >
                          <option value="">All Roles</option>
                          <option value="patient">Patient</option>
                          <option value="doctor">Doctor</option>
                          <option value="nurse">Nurse</option>
                          <option value="pharmacist">Pharmacist</option>
                          <option value="admin">Admin</option>
                        </select>
                      </div>
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-1">
                          Status
                        </label>
                        <select
                          value={userFilters.status}
                          onChange={(e) => setUserFilters({...userFilters, status: e.target.value})}
                          className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-purple-500"
                        >
                          <option value="">All Status</option>
                          <option value="active">Active</option>
                          <option value="inactive">Inactive</option>
                        </select>
                      </div>
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-1">
                          Date Joined
                        </label>
                        <input
                          type="date"
                          value={userFilters.dateJoined}
                          onChange={(e) => setUserFilters({...userFilters, dateJoined: e.target.value})}
                          className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-purple-500"
                        />
                      </div>
                    </div>
                    <div className="flex justify-end mt-4">
                      <Button
                        variant="outline"
                        size="sm"
                        onClick={() => setUserFilters({role: "", status: "", dateJoined: ""})}
                      >
                        Clear Filters
                      </Button>
                    </div>
                  </div>
                )}

                {selectedUsers.size > 0 && (
                  <div className="flex items-center gap-4 mb-4 p-4 bg-blue-50 rounded-lg">
                    <div className="flex items-center gap-2">
                      <input
                        type="checkbox"
                        checked={selectedUsers.size === filteredUsers.length}
                        onChange={selectAllUsers}
                        className="rounded border-gray-300"
                      />
                      <span className="text-sm font-medium">
                        {selectedUsers.size} of {filteredUsers.length} users selected
                      </span>
                    </div>
                    <select
                      value={bulkAction}
                      onChange={(e) => setBulkAction(e.target.value)}
                      className="px-3 py-1 border border-gray-300 rounded-md text-sm"
                    >
                      <option value="">Select action...</option>
                      <option value="activate">Activate</option>
                      <option value="deactivate">Deactivate</option>
                      <option value="delete">Delete</option>
                    </select>
                    <Button
                      size="sm"
                      onClick={handleBulkUserAction}
                      disabled={!bulkAction || isProcessingAction}
                    >
                      {isProcessingAction ? "Processing..." : "Apply"}
                    </Button>
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={() => {
                        setSelectedUsers(new Set())
                        setBulkAction("")
                      }}
                    >
                      Clear
                    </Button>
                  </div>
                )}

                {usersLoading ? (
                  <div className="space-y-4">
                    {[1, 2, 3].map((i) => (
                      <div key={i} className="flex items-center justify-between p-4 border rounded-lg">
                        <div className="flex-1">
                          <div className="h-4 bg-gray-200 rounded w-48 mb-2"></div>
                          <div className="h-3 bg-gray-200 rounded w-32"></div>
                        </div>
                        <div className="flex gap-2">
                          <div className="h-8 w-8 bg-gray-200 rounded"></div>
                          <div className="h-8 w-8 bg-gray-200 rounded"></div>
                          <div className="h-8 w-8 bg-gray-200 rounded"></div>
                        </div>
                      </div>
                    ))}
                  </div>
                ) : usersError ? (
                  <div className="text-center py-8">
                    <p className="text-red-600">Error loading users: {usersError}</p>
                    <Button onClick={loadUsers} variant="outline" className="mt-2">
                      Retry
                    </Button>
                  </div>
                ) : (
                  <div className="space-y-4">
                    {filteredUsers.length === 0 ? (
                      <div className="text-center py-8">
                        <Users className="w-12 h-12 text-gray-400 mx-auto mb-4" />
                        <p className="text-gray-600">
                          {userSearchTerm ? "No users found matching your search" : "No users found"}
                        </p>
                      </div>
                    ) : (
                      filteredUsers.map((user: any) => (
                        <div key={user.id} className="flex items-center justify-between p-4 border rounded-lg">
                          <div className="flex items-center gap-3">
                            <input
                              type="checkbox"
                              checked={selectedUsers.has(user.id)}
                              onChange={() => toggleUserSelection(user.id)}
                              className="rounded border-gray-300"
                            />
                          </div>
                          <div className="flex-1">
                            <div className="flex items-center gap-4">
                              <div>
                                <h4 className="font-medium">{user.first_name} {user.last_name}</h4>
                                <p className="text-sm text-gray-600">{user.email}</p>
                              </div>
                              <Badge variant="outline">{user.roles?.[0]?.title || 'No Role'}</Badge>
                              <Badge variant={user.is_active ? "default" : "secondary"}>
                                {user.is_active ? "Active" : "Inactive"}
                              </Badge>
                            </div>
                            <div className="text-sm text-gray-500 mt-1">
                              Last login: {user.last_login ? new Date(user.last_login).toLocaleDateString() : 'Never'} • Fayda ID: {user.fayda_id}
                            </div>
                          </div>
                          <div className="flex items-center gap-2">
                            <Button variant="ghost" size="sm" onClick={() => handleUserAction("view", user)}>
                              <Eye className="w-4 h-4" />
                            </Button>
                            <Button variant="ghost" size="sm" onClick={() => handleUserAction("edit", user)}>
                              <Edit className="w-4 h-4" />
                            </Button>
                            <Button variant="ghost" size="sm" onClick={() => handleUserAction("delete", user)}>
                              <Trash2 className="w-4 h-4" />
                            </Button>
                          </div>
                        </div>
                      ))
                    )}
                  </div>
                )}
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="institutions" className="space-y-6">
            <Card>
              <CardHeader>
                <div className="flex items-center justify-between">
                  <div>
                    <CardTitle className="flex items-center gap-2">
                      <Building className="w-5 h-5" />
                      Institution Management
                    </CardTitle>
                    <CardDescription>Manage healthcare institutions and facilities</CardDescription>
                  </div>
                  <Button onClick={() => setShowCreateInstitutionForm(true)}>
                    <Plus className="w-4 h-4 mr-2" />
                    Add Institution
                  </Button>
                </div>
              </CardHeader>
              <CardContent>
                <div className="flex gap-4 mb-6">
                  <div className="flex-1">
                    <input
                      type="text"
                      placeholder="Search institutions by name, license, or location..."
                      value={facilitySearchTerm}
                      onChange={(e) => setFacilitySearchTerm(e.target.value)}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-purple-500"
                    />
                  </div>
                  <Button variant="outline">
                    <Search className="w-4 h-4 mr-2" />
                    Search
                  </Button>
                </div>

                {facilitiesLoading ? (
                  <div className="space-y-4">
                    {[1, 2, 3].map((i) => (
                      <div key={i} className="flex items-center justify-between p-4 border rounded-lg">
                        <div className="flex-1">
                          <div className="h-4 bg-gray-200 rounded w-48 mb-2"></div>
                          <div className="h-3 bg-gray-200 rounded w-32"></div>
                        </div>
                        <div className="flex gap-2">
                          <div className="h-8 w-8 bg-gray-200 rounded"></div>
                          <div className="h-8 w-8 bg-gray-200 rounded"></div>
                          <div className="h-8 w-8 bg-gray-200 rounded"></div>
                        </div>
                      </div>
                    ))}
                  </div>
                ) : facilitiesError ? (
                  <div className="text-center py-8">
                    <p className="text-red-600">Error loading institutions: {facilitiesError}</p>
                    <Button onClick={loadFacilities} variant="outline" className="mt-2">
                      Retry
                    </Button>
                  </div>
                ) : (
                  <div className="space-y-4">
                    {filteredFacilities.length === 0 ? (
                      <div className="text-center py-8">
                        <Building className="w-12 h-12 text-gray-400 mx-auto mb-4" />
                        <p className="text-gray-600">
                          {facilitySearchTerm ? "No institutions found matching your search" : "No institutions found"}
                        </p>
                      </div>
                    ) : (
                      filteredFacilities.map((facility: any) => (
                        <div key={facility.id} className="flex items-center justify-between p-4 border rounded-lg">
                          <div className="flex-1">
                            <div className="flex items-center gap-4">
                              <div>
                                <h4 className="font-medium">{facility.name}</h4>
                                <p className="text-sm text-gray-600">{facility.license_number}</p>
                              </div>
                              <Badge variant="outline">{facility.facility_type}</Badge>
                              <Badge variant={facility.is_active ? "default" : "secondary"}>
                                {facility.is_active ? "Active" : "Inactive"}
                              </Badge>
                            </div>
                            <div className="text-sm text-gray-500 mt-1">
                              Location: {facility.city}, {facility.region} • Staff: {facility.staff_count || 0} • Patients: {facility.patient_count || 0}
                            </div>
                          </div>
                          <div className="flex items-center gap-2">
                            <Button variant="ghost" size="sm" onClick={() => handleInstitutionAction("view", facility)}>
                              <Eye className="w-4 h-4" />
                            </Button>
                            {!facility.is_active && (
                              <>
                                <Button variant="ghost" size="sm" onClick={() => handleInstitutionAction("approve", facility)}>
                                  <CheckCircle className="w-4 h-4 text-green-600" />
                                </Button>
                                <Button variant="ghost" size="sm" onClick={() => handleInstitutionAction("reject", facility)}>
                                  <XCircle className="w-4 h-4 text-red-600" />
                                </Button>
                              </>
                            )}
                          </div>
                        </div>
                      ))
                    )}
                  </div>
                )}
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="verifications" className="space-y-6">
            <Card>
              <CardHeader>
                <div className="flex items-center justify-between">
                  <div>
                    <CardTitle className="flex items-center gap-2">
                      <Shield className="w-5 h-5" />
                      Role Verification Requests
                    </CardTitle>
                    <CardDescription>Review and approve role verification requests from users</CardDescription>
                  </div>
                  <div className="flex gap-2">
                    <Button variant="outline" onClick={() => exportData("verifications")} disabled={isProcessingAction}>
                      <Download className="w-4 h-4 mr-2" />
                      Export
                    </Button>
                    <Button variant="outline" onClick={loadRoleVerifications}>
                      <RefreshCw className={`w-4 h-4 mr-2 ${verificationsLoading ? 'animate-spin' : ''}`} />
                      Refresh
                    </Button>
                  </div>
                </div>
              </CardHeader>
              <CardContent>
                <div className="flex gap-4 mb-6">
                  <div className="flex-1">
                    <input
                      type="text"
                      placeholder="Search verifications by name, email, role, or status..."
                      value={verificationSearchTerm}
                      onChange={(e) => setVerificationSearchTerm(e.target.value)}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-purple-500"
                    />
                  </div>
                  <Button variant="outline">
                    <Search className="w-4 h-4 mr-2" />
                    Search
                  </Button>
                </div>

                {verificationsLoading ? (
                  <div className="space-y-4">
                    {[1, 2, 3].map((i) => (
                      <div key={i} className="flex items-center justify-between p-4 border rounded-lg">
                        <div className="flex-1">
                          <div className="h-4 bg-gray-200 rounded w-48 mb-2"></div>
                          <div className="h-3 bg-gray-200 rounded w-32"></div>
                        </div>
                        <div className="flex gap-2">
                          <div className="h-8 w-8 bg-gray-200 rounded"></div>
                          <div className="h-8 w-8 bg-gray-200 rounded"></div>
                          <div className="h-8 w-8 bg-gray-200 rounded"></div>
                        </div>
                      </div>
                    ))}
                  </div>
                ) : verificationsError ? (
                  <div className="text-center py-8">
                    <p className="text-red-600">Error loading verifications: {verificationsError}</p>
                    <Button onClick={loadRoleVerifications} variant="outline" className="mt-2">
                      Retry
                    </Button>
                  </div>
                ) : (
                  <div className="space-y-4">
                    {filteredVerifications.length === 0 ? (
                      <div className="text-center py-8">
                        <Shield className="w-12 h-12 text-gray-400 mx-auto mb-4" />
                        <p className="text-gray-600">
                          {verificationSearchTerm ? "No verifications found matching your search" : "No verification requests found"}
                        </p>
                      </div>
                    ) : (
                      filteredVerifications.map((verification: any) => (
                        <div key={verification.id} className="flex items-center justify-between p-4 border rounded-lg">
                          <div className="flex-1">
                            <div className="flex items-center gap-4">
                              <div>
                                <h4 className="font-medium">
                                  {verification.user?.first_name} {verification.user?.last_name}
                                </h4>
                                <p className="text-sm text-gray-600">{verification.user?.email}</p>
                              </div>
                              <Badge variant="outline">{verification.requested_role}</Badge>
                              <Badge 
                                variant={
                                  verification.status === 'pending' ? 'secondary' :
                                  verification.status === 'approved' ? 'default' :
                                  verification.status === 'rejected' ? 'destructive' : 'outline'
                                }
                              >
                                {verification.status === 'pending' && <Clock className="w-3 h-3 mr-1" />}
                                {verification.status === 'approved' && <CheckCircle className="w-3 h-3 mr-1" />}
                                {verification.status === 'rejected' && <XCircle className="w-3 h-3 mr-1" />}
                                {verification.status}
                              </Badge>
                            </div>
                            <div className="text-sm text-gray-500 mt-1">
                              Submitted: {new Date(verification.created_at).toLocaleDateString()} • 
                              {verification.reviewed_at && ` Reviewed: ${new Date(verification.reviewed_at).toLocaleDateString()}`}
                              {verification.documents?.length > 0 && ` • Documents: ${verification.documents.length}`}
                            </div>
                            {verification.verification_notes && (
                              <div className="text-sm text-gray-600 mt-2">
                                <strong>Notes:</strong> {verification.verification_notes}
                              </div>
                            )}
                          </div>
                          <div className="flex items-center gap-2">
                            <Button variant="ghost" size="sm" onClick={() => handleVerificationAction("view", verification)}>
                              <Eye className="w-4 h-4" />
                            </Button>
                            {verification.status === 'pending' && (
                              <>
                                <Button 
                                  variant="ghost" 
                                  size="sm" 
                                  onClick={() => handleVerificationAction("approve", verification)}
                                  disabled={isProcessingAction}
                                >
                                  <UserCheck className="w-4 h-4 text-green-600" />
                                </Button>
                                <Button 
                                  variant="ghost" 
                                  size="sm" 
                                  onClick={() => handleVerificationAction("reject", verification)}
                                  disabled={isProcessingAction}
                                >
                                  <UserX className="w-4 h-4 text-red-600" />
                                </Button>
                              </>
                            )}
                          </div>
                        </div>
                      ))
                    )}
                  </div>
                )}
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="logs" className="space-y-6">
            <Card>
              <CardHeader>
                <div className="flex items-center justify-between">
                  <div>
                    <CardTitle className="flex items-center gap-2">
                      <Database className="w-5 h-5" />
                      Access Logs
                    </CardTitle>
                    <CardDescription>Track all record access and system modifications</CardDescription>
                  </div>
                  <div className="flex gap-2">
                    <Button variant="outline" onClick={() => exportData("audit_logs")} disabled={isProcessingAction}>
                      <Download className="w-4 h-4 mr-2" />
                      Export Logs
                    </Button>
                    <Button variant="outline" onClick={() => exportData("system_stats")} disabled={isProcessingAction}>
                      <Download className="w-4 h-4 mr-2" />
                      Export Stats
                    </Button>
                  </div>
                </div>
              </CardHeader>
              <CardContent>
                {logsLoading ? (
                  <div className="space-y-4">
                    {[1, 2, 3].map((i) => (
                      <div key={i} className="flex items-center justify-between p-4 border rounded-lg">
                        <div className="flex-1">
                          <div className="h-4 bg-gray-200 rounded w-48 mb-2"></div>
                          <div className="h-3 bg-gray-200 rounded w-32"></div>
                        </div>
                        <div className="h-6 w-16 bg-gray-200 rounded"></div>
                      </div>
                    ))}
                  </div>
                ) : logsError ? (
                  <div className="text-center py-8">
                    <p className="text-red-600">Error loading audit logs: {logsError}</p>
                    <Button onClick={loadAuditLogs} variant="outline" className="mt-2">
                      Retry
                    </Button>
                  </div>
                ) : (
                  <div className="space-y-4">
                    {auditLogs.length === 0 ? (
                      <div className="text-center py-8">
                        <Database className="w-12 h-12 text-gray-400 mx-auto mb-4" />
                        <p className="text-gray-600">No audit logs found</p>
                      </div>
                    ) : (
                      auditLogs.map((log: any) => (
                        <div key={log.id} className="flex items-center justify-between p-4 border rounded-lg">
                          <div className="flex-1">
                            <div className="flex items-center gap-4">
                              <div>
                                <h4 className="font-medium">{log.action}</h4>
                                <p className="text-sm text-gray-600">
                                  User: {log.user?.first_name} {log.user?.last_name}
                                </p>
                              </div>
                              <Badge variant={log.response_status < 400 ? "default" : "destructive"}>
                                {log.response_status < 400 ? "Success" : "Error"}
                              </Badge>
                            </div>
                            <div className="text-sm text-gray-500 mt-1">
                              Resource: {log.resource_type} • Time: {new Date(log.created_at).toLocaleString()} • IP: {log.ip_address}
                            </div>
                            {log.description && (
                              <div className="text-sm text-gray-600 mt-2">
                                <strong>Description:</strong> {log.description}
                              </div>
                            )}
                          </div>
                        </div>
                      ))
                    )}
                  </div>
                )}
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </div>

      {/* Form Modals */}
      <UserCreateForm
        isOpen={showCreateUserForm}
        onClose={() => setShowCreateUserForm(false)}
        onSuccess={loadUsers}
      />
      
      <InstitutionCreateForm
        isOpen={showCreateInstitutionForm}
        onClose={() => setShowCreateInstitutionForm(false)}
        onSuccess={loadFacilities}
      />
    </div>
  )
}
