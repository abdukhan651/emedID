"use client"

import { useState, useEffect } from "react"
import { useOffline } from "@/hooks/useOffline"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Progress } from "@/components/ui/progress"
import { Alert, AlertDescription } from "@/components/ui/alert"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Switch } from "@/components/ui/switch"
import { Breadcrumb } from "@/components/ui/breadcrumb"
import {
  Heart,
  Calendar,
  FileText,
  Bot,
  QrCode,
  Activity,
  AlertTriangle,
  CheckCircle,
  WifiOff,
  Bell,
  MapPin,
  Phone,
  Clock,
  Thermometer,
  Weight,
  Zap,
  Shield,
  Settings,
  User,
  Lock,
  Unlock,
  MessageSquare,
  Download,
  Upload,
  Eye,
  EyeOff,
  Loader2,
} from "lucide-react"
import Link from "next/link"
import { getBreadcrumbs } from "@/lib/breadcrumbs"
import { EmedIdDisplay } from "@/components/EmedIdDisplay"
import { apiService, PatientDashboardData, UserProfile } from "@/lib/api"

export default function PatientDashboard() {
  const [notifications, setNotifications] = useState(3)
  const [activeTab, setActiveTab] = useState("overview")
  const [offlineState, offlineActions] = useOffline()
  const [syncMessage, setSyncMessage] = useState("")
  const [showSyncModal, setShowSyncModal] = useState(false)
  
  // API Data States
  const [dashboardData, setDashboardData] = useState<PatientDashboardData | null>(null)
  const [userProfile, setUserProfile] = useState<UserProfile | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  // Fetch dashboard data on component mount
  useEffect(() => {
    const fetchDashboardData = async () => {
      try {
        setIsLoading(true)
        setError(null)
        
        // Fetch both dashboard data and user profile
        const [dashboardResponse, profileResponse] = await Promise.all([
          apiService.getPatientDashboard(),
          apiService.getUserProfile()
        ])
        
        if (dashboardResponse.success && dashboardResponse.data) {
          setDashboardData(dashboardResponse.data)
        } else {
          setError(dashboardResponse.error || 'Failed to load dashboard data')
        }
        
        if (profileResponse.success && profileResponse.data) {
          setUserProfile(profileResponse.data)
        }
        
      } catch (error) {
        console.error('Error fetching dashboard data:', error)
        setError('Failed to load dashboard data')
      } finally {
        setIsLoading(false)
      }
    }

    fetchDashboardData()
  }, [])

  // Transform health metrics to display format
  const getHealthSummary = () => {
    if (!dashboardData?.recent_health_metrics) return {}
    
    const metrics = dashboardData.recent_health_metrics
    const summary: any = {}
    
    // Group metrics by type and get the latest
    metrics.forEach(metric => {
      if (!summary[metric.metric_type] || new Date(metric.measured_at) > new Date(summary[metric.metric_type].measured_at)) {
        summary[metric.metric_type] = {
          value: `${metric.value} ${metric.unit}`,
          status: metric.status,
          lastUpdated: metric.measured_at
        }
      }
    })
    
    return summary
  }

  // Transform appointments to display format
  const getUpcomingAppointments = () => {
    if (!dashboardData?.recent_appointments) return []
    
    return dashboardData.recent_appointments.map(appointment => ({
      id: appointment.id,
      doctor: appointment.doctor_name,
      specialty: appointment.specialty,
      date: appointment.scheduled_date,
      time: appointment.scheduled_time,
      status: appointment.status,
      location: appointment.location,
      type: appointment.appointment_type,
      preparation: appointment.preparation_notes,
    }))
  }

  // Transform prescriptions to display format
  const getRecentActivities = () => {
    const activities: any[] = []
    
    // Add appointments
    if (dashboardData?.recent_appointments) {
      dashboardData.recent_appointments.forEach(appointment => {
        activities.push({
          id: `appointment-${appointment.id}`,
          type: "appointment",
          title: `${appointment.appointment_type} with ${appointment.doctor_name}`,
          description: appointment.specialty,
          date: appointment.scheduled_date,
          status: appointment.status,
        })
      })
    }
    
    // Add prescriptions
    if (dashboardData?.active_prescriptions) {
      dashboardData.active_prescriptions.forEach(prescription => {
        activities.push({
          id: `prescription-${prescription.id}`,
          type: "prescription",
          title: prescription.medication_name,
          description: `${prescription.dosage} - ${prescription.frequency}`,
          date: prescription.prescribed_date,
          status: prescription.status,
        })
      })
    }
    
    // Sort by date and return latest 5
    return activities
      .sort((a, b) => new Date(b.date).getTime() - new Date(a.date).getTime())
      .slice(0, 5)
  }

  const healthSummary = getHealthSummary()
  const upcomingAppointments = getUpcomingAppointments()
  const recentActivities = getRecentActivities()

  const healthGoals = [
    {
      id: 1,
      title: "Daily Steps",
      current: 7500,
      target: 10000,
      unit: "steps",
      progress: 75,
    },
    {
      id: 2,
      title: "Water Intake",
      current: 6,
      target: 8,
      unit: "glasses",
      progress: 75,
    },
    {
      id: 3,
      title: "Sleep Hours",
      current: 7,
      target: 8,
      unit: "hours",
      progress: 87.5,
    },
  ]

  const quickActions = [
    { title: "Book Appointment", icon: Calendar, href: "/patient/appointments/book", color: "bg-blue-500" },
    { title: "View Records", icon: FileText, href: "/patient/records", color: "bg-green-500" },
    { title: "Prescriptions", icon: Heart, href: "/patient/prescriptions", color: "bg-purple-500" },
    { title: "Test Results", icon: Activity, href: "/patient/test-results", color: "bg-orange-500" },
    { title: "AI Health Check", icon: Bot, href: "/patient/ai-health", color: "bg-pink-500" },
    { title: "Emergency Plan", icon: Shield, href: "/patient/emergency-plan", color: "bg-red-500" },
  ]

  const consentSettings = [
    {
      id: "data-sharing",
      title: "Data Sharing with Healthcare Providers",
      description: "Allow healthcare providers to access your medical records",
      enabled: true,
    },
    {
      id: "research",
      title: "Research Participation",
      description: "Allow anonymized data to be used for medical research",
      enabled: false,
    },
    {
      id: "emergency-access",
      title: "Emergency Access",
      description: "Allow emergency personnel to access critical information",
      enabled: true,
    },
    {
      id: "notifications",
      title: "Health Notifications",
      description: "Receive alerts about appointments and health updates",
      enabled: true,
    },
  ]

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <Loader2 className="w-8 h-8 animate-spin mx-auto mb-4 text-blue-600" />
          <p className="text-gray-600">Loading your health dashboard...</p>
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center max-w-md mx-auto p-6">
          <AlertTriangle className="w-12 h-12 text-red-500 mx-auto mb-4" />
          <h2 className="text-xl font-semibold mb-2">Unable to Load Dashboard</h2>
          <p className="text-gray-600 mb-4">{error}</p>
          <Button onClick={() => window.location.reload()}>
            Try Again
          </Button>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Breadcrumb */}
      <div className="bg-white/80 backdrop-blur-sm border-b">
        <div className="container mx-auto px-4 py-2">
          <Breadcrumb items={getBreadcrumbs('patientDashboard')} />
        </div>
      </div>

      {/* Header */}
      <div className="bg-white shadow-sm border-b">
        <div className="container mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <div className="w-12 h-12 bg-blue-600 rounded-full flex items-center justify-center">
                <Heart className="w-6 h-6 text-white" />
              </div>
              <div>
                <h1 className="text-xl font-semibold">
                  Good morning, {userProfile?.full_name?.split(' ')[0] || 'Patient'}!
                </h1>
                <p className="text-sm text-gray-600">Here's your health overview for today</p>
              </div>
            </div>
            <div className="flex items-center gap-4">
              <EmedIdDisplay />
              <Link href="/patient/profile">
                <Button variant="outline" size="sm">
                  <User className="w-4 h-4 mr-2" />
                  Profile
                </Button>
              </Link>
              <Button variant="outline" size="sm" className="relative">
                <Bell className="w-4 h-4" />
                {notifications > 0 && (
                  <Badge variant="destructive" className="absolute -top-2 -right-2 w-5 h-5 text-xs">
                    {notifications}
                  </Badge>
                )}
              </Button>
            </div>
          </div>
        </div>
      </div>

      {/* Offline Status */}
      {offlineState.isOffline && (
        <Alert className="mx-4 mt-4">
          <WifiOff className="h-4 w-4" />
          <AlertDescription>
            You're currently offline. Some features may be limited.
          </AlertDescription>
        </Alert>
      )}

      {/* Health Alerts */}
      {dashboardData?.health_alerts && dashboardData.health_alerts.length > 0 && (
        <Alert className="mx-4 mt-4 border-red-200 bg-red-50">
          <AlertTriangle className="h-4 w-4 text-red-600" />
          <AlertDescription className="text-red-800">
            <strong>Health Alerts:</strong> {dashboardData.health_alerts.join(', ')}
          </AlertDescription>
        </Alert>
      )}

      {/* Main Content */}
      <div className="container mx-auto px-4 py-6">
        <Tabs value={activeTab} onValueChange={setActiveTab} className="space-y-6">
          <TabsList className="grid w-full grid-cols-4">
            <TabsTrigger value="overview">Overview</TabsTrigger>
            <TabsTrigger value="health">Health Metrics</TabsTrigger>
            <TabsTrigger value="appointments">Appointments</TabsTrigger>
            <TabsTrigger value="settings">Settings</TabsTrigger>
          </TabsList>

          {/* Overview Tab */}
          <TabsContent value="overview" className="space-y-6">
            {/* Stats Cards */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
              <Card>
                <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                  <CardTitle className="text-sm font-medium">Upcoming Appointments</CardTitle>
                  <Calendar className="h-4 w-4 text-muted-foreground" />
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold">{dashboardData?.upcoming_appointments_count || 0}</div>
                  <p className="text-xs text-muted-foreground">
                    Next: {upcomingAppointments[0]?.date || 'None scheduled'}
                  </p>
                </CardContent>
              </Card>

              <Card>
                <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                  <CardTitle className="text-sm font-medium">Active Prescriptions</CardTitle>
                  <Heart className="h-4 w-4 text-muted-foreground" />
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold">{dashboardData?.active_prescriptions?.length || 0}</div>
                  <p className="text-xs text-muted-foreground">
                    {dashboardData?.overdue_medications_count || 0} overdue
                  </p>
                </CardContent>
              </Card>

              <Card>
                <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                  <CardTitle className="text-sm font-medium">Health Metrics</CardTitle>
                  <Activity className="h-4 w-4 text-muted-foreground" />
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold">{dashboardData?.recent_health_metrics?.length || 0}</div>
                  <p className="text-xs text-muted-foreground">
                    Latest: {Object.keys(healthSummary).length > 0 ? Object.keys(healthSummary)[0] : 'None'}
                  </p>
                </CardContent>
              </Card>

              <Card>
                <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                  <CardTitle className="text-sm font-medium">Emergency Contacts</CardTitle>
                  <Shield className="h-4 w-4 text-muted-foreground" />
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold">{userProfile?.emergency_contacts?.length || 0}</div>
                  <p className="text-xs text-muted-foreground">
                    Available for emergency access
                  </p>
                </CardContent>
              </Card>
            </div>

            {/* Quick Actions */}
            <Card>
              <CardHeader>
                <CardTitle>Quick Actions</CardTitle>
                <CardDescription>Access your most important health features</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
                  {quickActions.map((action) => (
                    <Link key={action.title} href={action.href}>
                      <Card className="hover:shadow-md transition-shadow cursor-pointer">
                        <CardContent className="p-4 text-center">
                          <div className={`w-12 h-12 ${action.color} rounded-lg flex items-center justify-center mx-auto mb-2`}>
                            <action.icon className="w-6 h-6 text-white" />
                          </div>
                          <p className="text-sm font-medium">{action.title}</p>
                        </CardContent>
                      </Card>
                    </Link>
                  ))}
                </div>
              </CardContent>
            </Card>

            {/* Recent Appointments */}
            {upcomingAppointments.length > 0 && (
              <Card>
                <CardHeader>
                  <CardTitle>Upcoming Appointments</CardTitle>
                  <CardDescription>Your scheduled healthcare visits</CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    {upcomingAppointments.slice(0, 3).map((appointment) => (
                      <div key={appointment.id} className="flex items-center justify-between p-4 border rounded-lg">
                        <div className="flex items-center gap-4">
                          <div className="w-10 h-10 bg-blue-100 rounded-full flex items-center justify-center">
                            <Calendar className="w-5 h-5 text-blue-600" />
                          </div>
                          <div>
                            <p className="font-medium">{appointment.doctor}</p>
                            <p className="text-sm text-gray-600">{appointment.specialty}</p>
                            <p className="text-sm text-gray-500">
                              {appointment.date} at {appointment.time}
                            </p>
                          </div>
                        </div>
                        <div className="text-right">
                          <Badge variant={appointment.status === 'confirmed' ? 'default' : 'secondary'}>
                            {appointment.status}
                          </Badge>
                          <p className="text-sm text-gray-600 mt-1">{appointment.location}</p>
                        </div>
                      </div>
                    ))}
                  </div>
                  <div className="mt-4">
                    <Link href="/patient/appointments">
                      <Button variant="outline" className="w-full">
                        View All Appointments
                      </Button>
                    </Link>
                  </div>
                </CardContent>
              </Card>
            )}

            {/* Recent Activities */}
            {recentActivities.length > 0 && (
              <Card>
                <CardHeader>
                  <CardTitle>Recent Activities</CardTitle>
                  <CardDescription>Your latest health activities</CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    {recentActivities.map((activity) => (
                      <div key={activity.id} className="flex items-center gap-4 p-4 border rounded-lg">
                        <div className={`w-10 h-10 rounded-full flex items-center justify-center ${
                          activity.type === 'appointment' ? 'bg-blue-100' : 'bg-green-100'
                        }`}>
                          {activity.type === 'appointment' ? (
                            <Calendar className="w-5 h-5 text-blue-600" />
                          ) : (
                            <Heart className="w-5 h-5 text-green-600" />
                          )}
                        </div>
                        <div className="flex-1">
                          <p className="font-medium">{activity.title}</p>
                          <p className="text-sm text-gray-600">{activity.description}</p>
                          <p className="text-sm text-gray-500">{activity.date}</p>
                        </div>
                        <Badge variant={activity.status === 'completed' ? 'default' : 'secondary'}>
                          {activity.status}
                        </Badge>
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>
            )}
          </TabsContent>

          {/* Health Metrics Tab */}
          <TabsContent value="health" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle>Health Metrics</CardTitle>
                <CardDescription>Your latest health measurements</CardDescription>
              </CardHeader>
              <CardContent>
                {Object.keys(healthSummary).length > 0 ? (
                  <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                    {(Object.entries(healthSummary) as [string, any][]).map(([metricType, data]) => (
                      <Card key={metricType} className="p-4">
                        <div className="flex items-center justify-between mb-2">
                          <h3 className="font-medium capitalize">{metricType.replace('_', ' ')}</h3>
                          <Badge variant={data.status === 'normal' ? 'default' : 'destructive'}>
                            {data.status}
                          </Badge>
                        </div>
                        <p className="text-2xl font-bold">{data.value}</p>
                        <p className="text-sm text-gray-600">Updated: {new Date(data.lastUpdated).toLocaleDateString()}</p>
                      </Card>
                    ))}
                  </div>
                ) : (
                  <div className="text-center py-8">
                    <Activity className="w-12 h-12 text-gray-400 mx-auto mb-4" />
                    <p className="text-gray-600">No health metrics available</p>
                  </div>
                )}
              </CardContent>
            </Card>

            {/* Health Goals */}
            <Card>
              <CardHeader>
                <CardTitle>Health Goals</CardTitle>
                <CardDescription>Track your daily health targets</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {healthGoals.map((goal) => (
                    <div key={goal.id} className="space-y-2">
                      <div className="flex justify-between text-sm">
                        <span>{goal.title}</span>
                        <span>{goal.current}/{goal.target} {goal.unit}</span>
                      </div>
                      <Progress value={goal.progress} className="w-full" />
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          {/* Appointments Tab */}
          <TabsContent value="appointments" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle>All Appointments</CardTitle>
                <CardDescription>Manage your healthcare appointments</CardDescription>
              </CardHeader>
              <CardContent>
                {upcomingAppointments.length > 0 ? (
                  <div className="space-y-4">
                    {upcomingAppointments.map((appointment) => (
                      <div key={appointment.id} className="flex items-center justify-between p-4 border rounded-lg">
                        <div className="flex items-center gap-4">
                          <div className="w-12 h-12 bg-blue-100 rounded-full flex items-center justify-center">
                            <Calendar className="w-6 h-6 text-blue-600" />
                          </div>
                          <div>
                            <p className="font-medium">{appointment.doctor}</p>
                            <p className="text-sm text-gray-600">{appointment.specialty} - {appointment.type}</p>
                            <p className="text-sm text-gray-500">
                              {appointment.date} at {appointment.time}
                            </p>
                            <p className="text-sm text-gray-500">{appointment.location}</p>
                          </div>
                        </div>
                        <div className="text-right">
                          <Badge variant={appointment.status === 'confirmed' ? 'default' : 'secondary'}>
                            {appointment.status}
                          </Badge>
                          {appointment.preparation && (
                            <p className="text-sm text-gray-600 mt-1">{appointment.preparation}</p>
                          )}
                        </div>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="text-center py-8">
                    <Calendar className="w-12 h-12 text-gray-400 mx-auto mb-4" />
                    <p className="text-gray-600">No appointments scheduled</p>
                    <Link href="/patient/appointments/book">
                      <Button className="mt-4">Book Appointment</Button>
                    </Link>
                  </div>
                )}
              </CardContent>
            </Card>
          </TabsContent>

          {/* Settings Tab */}
          <TabsContent value="settings" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle>Privacy & Consent</CardTitle>
                <CardDescription>Manage your data sharing preferences</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {consentSettings.map((setting) => (
                    <div key={setting.id} className="flex items-center justify-between p-4 border rounded-lg">
                      <div>
                        <p className="font-medium">{setting.title}</p>
                        <p className="text-sm text-gray-600">{setting.description}</p>
                      </div>
                      <Switch checked={setting.enabled} />
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Offline Settings</CardTitle>
                <CardDescription>Manage offline access and sync</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="font-medium">Offline Mode</p>
                      <p className="text-sm text-gray-600">Access your data without internet</p>
                    </div>
                    <Switch checked={offlineState.isOffline} onCheckedChange={offlineActions.toggleOffline} />
                  </div>
                  
                  {offlineState.isOffline && (
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="font-medium">Sync Changes</p>
                        <p className="text-sm text-gray-600">Upload offline changes when online</p>
                      </div>
                      <Button 
                        variant="outline" 
                        size="sm"
                        onClick={() => {
                          setSyncMessage("Syncing changes...")
                          setTimeout(() => setSyncMessage("Changes synced successfully!"), 2000)
                        }}
                      >
                        <Upload className="w-4 h-4 mr-2" />
                        Sync Now
                      </Button>
                    </div>
                  )}
                  
                  {syncMessage && (
                    <Alert>
                      <CheckCircle className="h-4 w-4" />
                      <AlertDescription>{syncMessage}</AlertDescription>
                    </Alert>
                  )}
                </div>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </div>
    </div>
  )
}
