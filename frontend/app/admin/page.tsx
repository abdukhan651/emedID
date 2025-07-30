"use client"

import { useState } from "react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Badge } from "@/components/ui/badge"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Progress } from "@/components/ui/progress"
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog"
import { Label } from "@/components/ui/label"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Breadcrumb } from "@/components/ui/breadcrumb"
import {
  Settings,
  Users,
  Activity,
  Building,
  AlertTriangle,
  TrendingUp,
  Database,
  Plus,
  Eye,
  Edit,
  Trash2,
  Search,
  Download,
  RefreshCw,
  CheckCircle,
  XCircle,
} from "lucide-react"
import { getBreadcrumbs } from "@/lib/breadcrumbs"

export default function AdminDashboard() {
  const [selectedUser, setSelectedUser] = useState<any>(null)
  const [isAddingUser, setIsAddingUser] = useState(false)
  const [isAddingInstitution, setIsAddingInstitution] = useState(false)
  const [searchQuery, setSearchQuery] = useState("")
  const [selectedTab, setSelectedTab] = useState("overview")

  const systemStats = {
    totalUsers: 15420,
    activeProviders: 342,
    registeredInstitutions: 45,
    dailyTransactions: 2847,
  }

  const recentActivity = [
    {
      id: 1,
      type: "user_registration",
      description: "New patient registered: John Smith",
      timestamp: "2024-01-15 14:30",
      status: "success",
      details: "Patient ID: P-2024-001, Location: Addis Ababa",
    },
    {
      id: 2,
      type: "fraud_alert",
      description: "Suspicious prescription activity detected",
      timestamp: "2024-01-15 13:45",
      status: "warning",
      details: "Multiple prescriptions from same doctor within 1 hour",
    },
    {
      id: 3,
      type: "institution_onboard",
      description: "New pharmacy registered: MedCare Pharmacy",
      timestamp: "2024-01-15 12:20",
      status: "success",
      details: "License: PH-2024-045, Location: Bahir Dar",
    },
  ]

  const emergencyAccesses = [
    {
      id: 1,
      patient: "Jane Doe",
      patientId: "P-2024-002",
      provider: "Dr. Emergency Room",
      institution: "City General Hospital",
      timestamp: "2024-01-15 15:22",
      reason: "Cardiac Emergency",
      status: "active",
      accessMethod: "QR Code",
    },
    {
      id: 2,
      patient: "Robert Johnson",
      patientId: "P-2024-003",
      provider: "Dr. Trauma Unit",
      institution: "Regional Medical Center",
      timestamp: "2024-01-15 11:45",
      reason: "Accident Victim",
      status: "completed",
      accessMethod: "Biometric",
    },
  ]

  const users = [
    {
      id: 1,
      name: "Dr. Sarah Johnson",
      email: "sarah.johnson@hospital.et",
      role: "Doctor",
      institution: "City General Hospital",
      status: "active",
      lastLogin: "2024-01-15 09:30",
      patientsCount: 45,
    },
    {
      id: 2,
      name: "John Doe",
      email: "john.doe@email.et",
      role: "Patient",
      institution: "N/A",
      status: "active",
      lastLogin: "2024-01-15 14:20",
      patientsCount: 0,
    },
    {
      id: 3,
      name: "Nurse Mary Wilson",
      email: "mary.wilson@clinic.et",
      role: "Nurse",
      institution: "Community Health Clinic",
      status: "inactive",
      lastLogin: "2024-01-10 16:45",
      patientsCount: 23,
    },
  ]

  const institutions = [
    {
      id: 1,
      name: "City General Hospital",
      type: "Hospital",
      license: "HOS-2024-001",
      location: "Addis Ababa",
      status: "active",
      usersCount: 45,
      registeredDate: "2024-01-01",
    },
    {
      id: 2,
      name: "MedCare Pharmacy",
      type: "Pharmacy",
      license: "PH-2024-045",
      location: "Bahir Dar",
      status: "pending",
      usersCount: 3,
      registeredDate: "2024-01-15",
    },
  ]

  const accessLogs = [
    {
      id: 1,
      user: "Dr. Sarah Johnson",
      action: "View Patient Record",
      patient: "John Doe",
      timestamp: "2024-01-15 14:30",
      ipAddress: "192.168.1.100",
      status: "success",
    },
    {
      id: 2,
      user: "Nurse Mary Wilson",
      action: "Update Vital Signs",
      patient: "Jane Smith",
      timestamp: "2024-01-15 13:45",
      ipAddress: "192.168.1.101",
      status: "success",
    },
  ]

  const handleViewActivity = (activity: any) => {
    alert(`Activity Details:\n\n${activity.description}\n\nDetails: ${activity.details}\nTime: ${activity.timestamp}`)
  }

  const handleRefreshData = () => {
    alert("Refreshing system data...")
    setTimeout(() => {
      alert("Data refreshed successfully!")
    }, 1000)
  }

  const handleExportLogs = () => {
    alert("Exporting access logs to CSV...")
    setTimeout(() => {
      alert("Logs exported successfully!")
    }, 1000)
  }

  const handleUserAction = (action: string, user: any) => {
    switch (action) {
      case "view":
        setSelectedUser(user)
        break
      case "edit":
        alert(`Editing user: ${user.name}`)
        break
      case "delete":
        if (confirm(`Are you sure you want to delete user: ${user.name}?`)) {
          alert(`User ${user.name} has been deleted.`)
        }
        break
    }
  }

  const handleInstitutionAction = (action: string, institution: any) => {
    switch (action) {
      case "approve":
        alert(`Institution ${institution.name} has been approved.`)
        break
      case "reject":
        alert(`Institution ${institution.name} has been rejected.`)
        break
      case "view":
        alert(
          `Viewing details for: ${institution.name}\nType: ${institution.type}\nLicense: ${institution.license}\nLocation: ${institution.location}`,
        )
        break
    }
  }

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
              <Button variant="outline" size="sm" onClick={handleRefreshData}>
                <RefreshCw className="w-4 h-4 mr-2" />
                Refresh
              </Button>
              <Badge variant="outline" className="text-green-600">
                <CheckCircle className="w-3 h-3 mr-1" />
                System Healthy
              </Badge>
            </div>
          </div>
        </div>
      </div>

      <div className="container mx-auto px-4 py-6">
        <Tabs value={selectedTab} onValueChange={setSelectedTab} className="space-y-6">
          <TabsList className="grid w-full grid-cols-6">
            <TabsTrigger value="overview">Overview</TabsTrigger>
            <TabsTrigger value="users">Users</TabsTrigger>
            <TabsTrigger value="institutions">Institutions</TabsTrigger>
            <TabsTrigger value="logs">Access Logs</TabsTrigger>
            <TabsTrigger value="emergency">Emergency</TabsTrigger>
            <TabsTrigger value="analytics">Analytics</TabsTrigger>
          </TabsList>

          <TabsContent value="overview" className="space-y-6">
            {/* System Stats */}
            <div className="grid md:grid-cols-4 gap-6">
              <Card
                className="cursor-pointer hover:shadow-md transition-shadow"
                onClick={() => setSelectedTab("users")}
              >
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm font-medium">Total Users</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold">{systemStats.totalUsers.toLocaleString()}</div>
                  <p className="text-xs text-green-600">+12% this month</p>
                </CardContent>
              </Card>

              <Card
                className="cursor-pointer hover:shadow-md transition-shadow"
                onClick={() => setSelectedTab("users")}
              >
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm font-medium">Active Providers</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold">{systemStats.activeProviders}</div>
                  <p className="text-xs text-blue-600">+5% this week</p>
                </CardContent>
              </Card>

              <Card
                className="cursor-pointer hover:shadow-md transition-shadow"
                onClick={() => setSelectedTab("institutions")}
              >
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm font-medium">Institutions</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold">{systemStats.registeredInstitutions}</div>
                  <p className="text-xs text-gray-600">Registered</p>
                </CardContent>
              </Card>

              <Card
                className="cursor-pointer hover:shadow-md transition-shadow"
                onClick={() => setSelectedTab("analytics")}
              >
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm font-medium">Daily Transactions</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold">{systemStats.dailyTransactions.toLocaleString()}</div>
                  <p className="text-xs text-gray-600">Today</p>
                </CardContent>
              </Card>
            </div>

            {/* System Health */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Activity className="w-5 h-5" />
                  System Health
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  <div>
                    <div className="flex justify-between text-sm mb-1">
                      <span>Database Performance</span>
                      <span>98%</span>
                    </div>
                    <Progress value={98} className="h-2" />
                  </div>
                  <div>
                    <div className="flex justify-between text-sm mb-1">
                      <span>API Response Time</span>
                      <span>95%</span>
                    </div>
                    <Progress value={95} className="h-2" />
                  </div>
                  <div>
                    <div className="flex justify-between text-sm mb-1">
                      <span>Security Score</span>
                      <span>100%</span>
                    </div>
                    <Progress value={100} className="h-2" />
                  </div>
                </div>
              </CardContent>
            </Card>

            {/* Recent Activity */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <TrendingUp className="w-5 h-5" />
                  Recent System Activity
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {recentActivity.map((activity) => (
                    <div
                      key={activity.id}
                      className="flex items-center justify-between p-4 border rounded-lg hover:bg-gray-50 cursor-pointer"
                      onClick={() => handleViewActivity(activity)}
                    >
                      <div>
                        <h4 className="font-medium">{activity.description}</h4>
                        <p className="text-sm text-gray-500">{activity.timestamp}</p>
                      </div>
                      <div className="flex items-center gap-2">
                        <Badge
                          variant={
                            activity.status === "success"
                              ? "default"
                              : activity.status === "warning"
                                ? "destructive"
                                : "secondary"
                          }
                        >
                          {activity.status}
                        </Badge>
                        <Button variant="ghost" size="sm">
                          <Eye className="w-4 h-4" />
                        </Button>
                      </div>
                    </div>
                  ))}
                </div>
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
                  <Dialog open={isAddingUser} onOpenChange={setIsAddingUser}>
                    <DialogTrigger asChild>
                      <Button>
                        <Plus className="w-4 h-4 mr-2" />
                        Add User
                      </Button>
                    </DialogTrigger>
                    <DialogContent>
                      <DialogHeader>
                        <DialogTitle>Add New User</DialogTitle>
                        <DialogDescription>Create a new user account in the system</DialogDescription>
                      </DialogHeader>
                      <div className="space-y-4">
                        <div>
                          <Label htmlFor="name">Full Name</Label>
                          <Input id="name" placeholder="Enter full name" />
                        </div>
                        <div>
                          <Label htmlFor="email">Email</Label>
                          <Input id="email" type="email" placeholder="Enter email address" />
                        </div>
                        <div>
                          <Label htmlFor="role">Role</Label>
                          <Select>
                            <SelectTrigger>
                              <SelectValue placeholder="Select role" />
                            </SelectTrigger>
                            <SelectContent>
                              <SelectItem value="patient">Patient</SelectItem>
                              <SelectItem value="doctor">Doctor</SelectItem>
                              <SelectItem value="nurse">Nurse</SelectItem>
                              <SelectItem value="admin">Administrator</SelectItem>
                            </SelectContent>
                          </Select>
                        </div>
                        <div className="flex gap-2">
                          <Button
                            onClick={() => {
                              alert("User created successfully!")
                              setIsAddingUser(false)
                            }}
                          >
                            Create User
                          </Button>
                          <Button variant="outline" onClick={() => setIsAddingUser(false)}>
                            Cancel
                          </Button>
                        </div>
                      </div>
                    </DialogContent>
                  </Dialog>
                </div>
              </CardHeader>
              <CardContent>
                <div className="flex gap-4 mb-6">
                  <div className="flex-1">
                    <Input
                      placeholder="Search users by name, email, or role..."
                      value={searchQuery}
                      onChange={(e) => setSearchQuery(e.target.value)}
                    />
                  </div>
                  <Button variant="outline">
                    <Search className="w-4 h-4 mr-2" />
                    Search
                  </Button>
                </div>

                <div className="space-y-4">
                  {users.map((user) => (
                    <div key={user.id} className="flex items-center justify-between p-4 border rounded-lg">
                      <div className="flex-1">
                        <div className="flex items-center gap-4">
                          <div>
                            <h4 className="font-medium">{user.name}</h4>
                            <p className="text-sm text-gray-600">{user.email}</p>
                          </div>
                          <Badge variant="outline">{user.role}</Badge>
                          <Badge variant={user.status === "active" ? "default" : "secondary"}>{user.status}</Badge>
                        </div>
                        <div className="text-sm text-gray-500 mt-1">
                          Last login: {user.lastLogin} • Institution: {user.institution}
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
                  ))}
                </div>
              </CardContent>
            </Card>

            {/* User Details Dialog */}
            <Dialog open={!!selectedUser} onOpenChange={() => setSelectedUser(null)}>
              <DialogContent>
                <DialogHeader>
                  <DialogTitle>User Details</DialogTitle>
                </DialogHeader>
                {selectedUser && (
                  <div className="space-y-4">
                    <div>
                      <Label>Name</Label>
                      <p className="font-medium">{selectedUser.name}</p>
                    </div>
                    <div>
                      <Label>Email</Label>
                      <p className="font-medium">{selectedUser.email}</p>
                    </div>
                    <div>
                      <Label>Role</Label>
                      <Badge>{selectedUser.role}</Badge>
                    </div>
                    <div>
                      <Label>Status</Label>
                      <Badge variant={selectedUser.status === "active" ? "default" : "secondary"}>
                        {selectedUser.status}
                      </Badge>
                    </div>
                    <div>
                      <Label>Institution</Label>
                      <p className="font-medium">{selectedUser.institution}</p>
                    </div>
                    <div>
                      <Label>Last Login</Label>
                      <p className="font-medium">{selectedUser.lastLogin}</p>
                    </div>
                  </div>
                )}
              </DialogContent>
            </Dialog>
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
                    <CardDescription>Register and manage healthcare institutions and pharmacies</CardDescription>
                  </div>
                  <Dialog open={isAddingInstitution} onOpenChange={setIsAddingInstitution}>
                    <DialogTrigger asChild>
                      <Button>
                        <Plus className="w-4 h-4 mr-2" />
                        Add Institution
                      </Button>
                    </DialogTrigger>
                    <DialogContent>
                      <DialogHeader>
                        <DialogTitle>Register New Institution</DialogTitle>
                        <DialogDescription>Add a new healthcare institution to the system</DialogDescription>
                      </DialogHeader>
                      <div className="space-y-4">
                        <div>
                          <Label htmlFor="inst-name">Institution Name</Label>
                          <Input id="inst-name" placeholder="Enter institution name" />
                        </div>
                        <div>
                          <Label htmlFor="inst-type">Type</Label>
                          <Select>
                            <SelectTrigger>
                              <SelectValue placeholder="Select type" />
                            </SelectTrigger>
                            <SelectContent>
                              <SelectItem value="hospital">Hospital</SelectItem>
                              <SelectItem value="clinic">Clinic</SelectItem>
                              <SelectItem value="pharmacy">Pharmacy</SelectItem>
                              <SelectItem value="laboratory">Laboratory</SelectItem>
                            </SelectContent>
                          </Select>
                        </div>
                        <div>
                          <Label htmlFor="license">License Number</Label>
                          <Input id="license" placeholder="Enter license number" />
                        </div>
                        <div>
                          <Label htmlFor="location">Location</Label>
                          <Input id="location" placeholder="Enter location" />
                        </div>
                        <div className="flex gap-2">
                          <Button
                            onClick={() => {
                              alert("Institution registered successfully!")
                              setIsAddingInstitution(false)
                            }}
                          >
                            Register
                          </Button>
                          <Button variant="outline" onClick={() => setIsAddingInstitution(false)}>
                            Cancel
                          </Button>
                        </div>
                      </div>
                    </DialogContent>
                  </Dialog>
                </div>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {institutions.map((institution) => (
                    <div key={institution.id} className="flex items-center justify-between p-4 border rounded-lg">
                      <div className="flex-1">
                        <div className="flex items-center gap-4">
                          <div>
                            <h4 className="font-medium">{institution.name}</h4>
                            <p className="text-sm text-gray-600">License: {institution.license}</p>
                          </div>
                          <Badge variant="outline">{institution.type}</Badge>
                          <Badge variant={institution.status === "active" ? "default" : "secondary"}>
                            {institution.status}
                          </Badge>
                        </div>
                        <div className="text-sm text-gray-500 mt-1">
                          Location: {institution.location} • Users: {institution.usersCount} • Registered:{" "}
                          {institution.registeredDate}
                        </div>
                      </div>
                      <div className="flex items-center gap-2">
                        <Button variant="ghost" size="sm" onClick={() => handleInstitutionAction("view", institution)}>
                          <Eye className="w-4 h-4" />
                        </Button>
                        {institution.status === "pending" && (
                          <>
                            <Button
                              variant="ghost"
                              size="sm"
                              onClick={() => handleInstitutionAction("approve", institution)}
                            >
                              <CheckCircle className="w-4 h-4 text-green-600" />
                            </Button>
                            <Button
                              variant="ghost"
                              size="sm"
                              onClick={() => handleInstitutionAction("reject", institution)}
                            >
                              <XCircle className="w-4 h-4 text-red-600" />
                            </Button>
                          </>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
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
                  <Button variant="outline" onClick={handleExportLogs}>
                    <Download className="w-4 h-4 mr-2" />
                    Export Logs
                  </Button>
                </div>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {accessLogs.map((log) => (
                    <div key={log.id} className="flex items-center justify-between p-4 border rounded-lg">
                      <div className="flex-1">
                        <div className="flex items-center gap-4">
                          <div>
                            <h4 className="font-medium">{log.action}</h4>
                            <p className="text-sm text-gray-600">User: {log.user}</p>
                          </div>
                          <Badge variant={log.status === "success" ? "default" : "destructive"}>{log.status}</Badge>
                        </div>
                        <div className="text-sm text-gray-500 mt-1">
                          Patient: {log.patient} • Time: {log.timestamp} • IP: {log.ipAddress}
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="emergency" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2 text-red-600">
                  <AlertTriangle className="w-5 h-5" />
                  Emergency Access Dashboard
                </CardTitle>
                <CardDescription>Real-time monitoring of emergency record accesses</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {emergencyAccesses.map((access) => (
                    <div
                      key={access.id}
                      className={`border rounded-lg p-4 ${access.status === "active" ? "border-red-200 bg-red-50" : "border-gray-200 bg-gray-50"}`}
                    >
                      <div className="flex items-center justify-between mb-2">
                        <h4 className={`font-medium ${access.status === "active" ? "text-red-900" : "text-gray-900"}`}>
                          Emergency Access - {access.reason}
                        </h4>
                        <Badge variant={access.status === "active" ? "destructive" : "secondary"}>
                          {access.status}
                        </Badge>
                      </div>
                      <div className="text-sm space-y-1">
                        <p>
                          <strong>Patient:</strong> {access.patient} (ID: {access.patientId})
                        </p>
                        <p>
                          <strong>Provider:</strong> {access.provider}
                        </p>
                        <p>
                          <strong>Institution:</strong> {access.institution}
                        </p>
                        <p>
                          <strong>Access Method:</strong> {access.accessMethod}
                        </p>
                        <p>
                          <strong>Time:</strong> {access.timestamp}
                        </p>
                      </div>
                      {access.status === "active" && (
                        <div className="mt-3">
                          <Button
                            variant="outline"
                            size="sm"
                            onClick={() => alert(`Monitoring emergency access for ${access.patient}`)}
                          >
                            <Eye className="w-4 h-4 mr-2" />
                            Monitor Session
                          </Button>
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="analytics" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <TrendingUp className="w-5 h-5" />
                  System Analytics
                </CardTitle>
                <CardDescription>Usage statistics, fraud detection, and system metrics</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="grid md:grid-cols-3 gap-4 mb-6">
                  <Card
                    className="cursor-pointer hover:shadow-md transition-shadow"
                    onClick={() => alert("Viewing detailed fraud analytics...")}
                  >
                    <CardHeader className="pb-2">
                      <CardTitle className="text-sm">Fraud Alerts</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="text-2xl font-bold text-red-600">3</div>
                      <p className="text-xs text-gray-600">This week</p>
                    </CardContent>
                  </Card>

                  <Card
                    className="cursor-pointer hover:shadow-md transition-shadow"
                    onClick={() => alert("Viewing sync operation details...")}
                  >
                    <CardHeader className="pb-2">
                      <CardTitle className="text-sm">Sync Operations</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="text-2xl font-bold">1,247</div>
                      <p className="text-xs text-gray-600">Today</p>
                    </CardContent>
                  </Card>

                  <Card
                    className="cursor-pointer hover:shadow-md transition-shadow"
                    onClick={() => alert("Viewing system uptime details...")}
                  >
                    <CardHeader className="pb-2">
                      <CardTitle className="text-sm">System Uptime</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="text-2xl font-bold text-green-600">99.9%</div>
                      <p className="text-xs text-gray-600">This month</p>
                    </CardContent>
                  </Card>
                </div>

                <div className="grid md:grid-cols-2 gap-6">
                  <Card>
                    <CardHeader>
                      <CardTitle className="text-lg">Usage Trends</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="space-y-4">
                        <div>
                          <div className="flex justify-between text-sm mb-1">
                            <span>Patient Registrations</span>
                            <span>+15%</span>
                          </div>
                          <Progress value={75} className="h-2" />
                        </div>
                        <div>
                          <div className="flex justify-between text-sm mb-1">
                            <span>Provider Activity</span>
                            <span>+8%</span>
                          </div>
                          <Progress value={60} className="h-2" />
                        </div>
                        <div>
                          <div className="flex justify-between text-sm mb-1">
                            <span>Prescription Processing</span>
                            <span>+22%</span>
                          </div>
                          <Progress value={85} className="h-2" />
                        </div>
                      </div>
                    </CardContent>
                  </Card>

                  <Card>
                    <CardHeader>
                      <CardTitle className="text-lg">Security Metrics</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="space-y-4">
                        <div className="flex items-center justify-between">
                          <span className="text-sm">Failed Login Attempts</span>
                          <Badge variant="outline">12 today</Badge>
                        </div>
                        <div className="flex items-center justify-between">
                          <span className="text-sm">Suspicious Activities</span>
                          <Badge variant="destructive">3 flagged</Badge>
                        </div>
                        <div className="flex items-center justify-between">
                          <span className="text-sm">Data Encryption</span>
                          <Badge variant="default">100% encrypted</Badge>
                        </div>
                        <div className="flex items-center justify-between">
                          <span className="text-sm">Backup Status</span>
                          <Badge variant="default">Up to date</Badge>
                        </div>
                      </div>
                    </CardContent>
                  </Card>
                </div>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </div>
    </div>
  )
}
