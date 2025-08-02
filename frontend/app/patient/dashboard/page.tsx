"use client"

import { useState } from "react"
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
} from "lucide-react"
import Link from "next/link"
import { getBreadcrumbs } from "@/lib/breadcrumbs"
import { EmedIdDisplay } from "@/components/EmedIdDisplay"

export default function PatientDashboard() {
  const [notifications, setNotifications] = useState(3)
  const [activeTab, setActiveTab] = useState("overview")
  const [offlineState, offlineActions] = useOffline()
  const [syncMessage, setSyncMessage] = useState("")
  const [showSyncModal, setShowSyncModal] = useState(false)

  const healthSummary = {
    bloodPressure: { value: "120/80", status: "normal", lastUpdated: "2024-01-15" },
    heartRate: { value: "72 bpm", status: "normal", lastUpdated: "2024-01-15" },
    weight: { value: "70 kg", status: "stable", lastUpdated: "2024-01-10" },
    temperature: { value: "36.5°C", status: "normal", lastUpdated: "2024-01-15" },
    bmi: { value: "22.5", status: "healthy", lastUpdated: "2024-01-10" },
    bloodSugar: { value: "95 mg/dL", status: "normal", lastUpdated: "2024-01-14" },
  }

  const upcomingAppointments = [
    {
      id: 1,
      doctor: "Dr. Sarah Johnson",
      specialty: "Cardiology",
      date: "2024-02-15",
      time: "10:00 AM",
      status: "confirmed",
      location: "City General Hospital, Room 205",
      type: "Follow-up",
      preparation: "Bring previous test results",
    },
    {
      id: 2,
      doctor: "Dr. Michael Chen",
      specialty: "General Practice",
      date: "2024-02-20",
      time: "2:30 PM",
      status: "pending",
      location: "Community Health Center",
      type: "Annual Checkup",
      preparation: "Fasting required (12 hours)",
    },
  ]

  const recentActivities = [
    {
      id: 1,
      type: "appointment",
      title: "Cardiology Consultation",
      description: "Routine heart checkup completed",
      date: "2024-01-15",
      status: "completed",
    },
    {
      id: 2,
      type: "prescription",
      title: "Medication Refill",
      description: "Lisinopril prescription renewed",
      date: "2024-01-14",
      status: "active",
    },
    {
      id: 3,
      type: "test",
      title: "Blood Test Results",
      description: "Complete blood count - Normal",
      date: "2024-01-12",
      status: "reviewed",
    },
  ]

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
                <h1 className="text-xl font-semibold">Good morning, John!</h1>
                <p className="text-sm text-gray-600">Here's your health overview for today</p>
              </div>
            </div>
            <div className="flex items-center gap-2">
              {/* eMedID Display */}
              <EmedIdDisplay variant="header" />
              
              {offlineState.isOffline && (
                <Badge variant="destructive" className="flex items-center gap-1">
                  <WifiOff className="w-3 h-3" />
                  Offline Mode
                </Badge>
              )}
              {offlineState.pendingChanges > 0 && (
                <Badge variant="secondary" className="flex items-center gap-1">
                  <Upload className="w-3 h-3" />
                  {offlineState.pendingChanges} Pending
                </Badge>
              )}
              <Button variant="outline" size="sm" className="relative bg-transparent">
                <Bell className="w-4 h-4" />
                {notifications > 0 && (
                  <span className="absolute -top-1 -right-1 bg-red-500 text-white text-xs rounded-full w-5 h-5 flex items-center justify-center">
                    {notifications}
                  </span>
                )}
              </Button>
              <Link href="/patient/emergency">
                <Button variant="destructive" size="sm">
                  <QrCode className="w-4 h-4 mr-2" />
                  Emergency
                </Button>
              </Link>
            </div>
          </div>
        </div>
      </div>

      <div className="container mx-auto px-4 py-6">
        <Tabs defaultValue="overview" className="space-y-6">
          <TabsList className="grid w-full grid-cols-3">
            <TabsTrigger value="overview">Overview</TabsTrigger>
            <TabsTrigger value="consent">Consent</TabsTrigger>
            <TabsTrigger value="settings">Settings</TabsTrigger>
          </TabsList>

          <TabsContent value="overview" className="space-y-6">
            {/* Health Alert */}
            <Alert className="border-orange-200 bg-orange-50">
              <AlertTriangle className="h-4 w-4" />
              <AlertDescription>
                <strong>Reminder:</strong> Your annual flu vaccination is due. Schedule an appointment with your primary
                care physician.
              </AlertDescription>
            </Alert>

            {/* Quick Actions */}
            <Card>
              <CardHeader>
                <CardTitle>Quick Actions</CardTitle>
                <CardDescription>Common tasks and services</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
                  {quickActions.map((action, index) => (
                    <Link key={index} href={action.href}>
                      <div className="flex flex-col items-center p-4 rounded-lg border hover:shadow-md transition-shadow cursor-pointer">
                        <div className={`w-12 h-12 ${action.color} rounded-full flex items-center justify-center mb-2`}>
                          <action.icon className="w-6 h-6 text-white" />
                        </div>
                        <span className="text-sm font-medium text-center">{action.title}</span>
                      </div>
                    </Link>
                  ))}
                </div>
              </CardContent>
            </Card>

            {/* Health Summary */}
            <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
              <Card>
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm font-medium flex items-center gap-2">
                    <Heart className="w-4 h-4 text-red-500" />
                    Blood Pressure
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold text-green-600">{healthSummary.bloodPressure.value}</div>
                  <p className="text-xs text-gray-600">Normal range • {healthSummary.bloodPressure.lastUpdated}</p>
                </CardContent>
              </Card>

              <Card>
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm font-medium flex items-center gap-2">
                    <Activity className="w-4 h-4 text-blue-500" />
                    Heart Rate
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold text-blue-600">{healthSummary.heartRate.value}</div>
                  <p className="text-xs text-gray-600">Resting rate • {healthSummary.heartRate.lastUpdated}</p>
                </CardContent>
              </Card>

              <Card>
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm font-medium flex items-center gap-2">
                    <Weight className="w-4 h-4 text-purple-500" />
                    Weight
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold">{healthSummary.weight.value}</div>
                  <p className="text-xs text-gray-600">
                    BMI: {healthSummary.bmi.value} • {healthSummary.weight.lastUpdated}
                  </p>
                </CardContent>
              </Card>

              <Card>
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm font-medium flex items-center gap-2">
                    <Thermometer className="w-4 h-4 text-orange-500" />
                    Temperature
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold">{healthSummary.temperature.value}</div>
                  <p className="text-xs text-gray-600">Normal • {healthSummary.temperature.lastUpdated}</p>
                </CardContent>
              </Card>

              <Card>
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm font-medium flex items-center gap-2">
                    <Zap className="w-4 h-4 text-yellow-500" />
                    Blood Sugar
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold text-green-600">{healthSummary.bloodSugar.value}</div>
                  <p className="text-xs text-gray-600">Fasting • {healthSummary.bloodSugar.lastUpdated}</p>
                </CardContent>
              </Card>

              <Card>
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm font-medium">Health Score</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold text-green-600">85/100</div>
                  <p className="text-xs text-gray-600">Good health status</p>
                </CardContent>
              </Card>
            </div>

            {/* Health Goals */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Activity className="w-5 h-5" />
                  Daily Health Goals
                </CardTitle>
                <CardDescription>Track your daily wellness targets</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {healthGoals.map((goal) => (
                    <div key={goal.id} className="space-y-2">
                      <div className="flex justify-between text-sm">
                        <span className="font-medium">{goal.title}</span>
                        <span className="text-gray-600">
                          {goal.current}/{goal.target} {goal.unit}
                        </span>
                      </div>
                      <Progress value={goal.progress} className="h-2" />
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>

            <div className="grid md:grid-cols-2 gap-6">
              {/* Upcoming Appointments */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <Calendar className="w-5 h-5" />
                    Upcoming Appointments
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    {upcomingAppointments.map((appointment) => (
                      <div key={appointment.id} className="border rounded-lg p-4">
                        <div className="flex items-center justify-between mb-2">
                          <h4 className="font-medium">{appointment.doctor}</h4>
                          <Badge variant={appointment.status === "confirmed" ? "default" : "secondary"}>
                            {appointment.status}
                          </Badge>
                        </div>
                        <p className="text-sm text-gray-600 mb-1">
                          {appointment.specialty} • {appointment.type}
                        </p>
                        <div className="flex items-center gap-4 text-sm text-gray-500">
                          <span className="flex items-center gap-1">
                            <Calendar className="w-3 h-3" />
                            {appointment.date}
                          </span>
                          <span className="flex items-center gap-1">
                            <Clock className="w-3 h-3" />
                            {appointment.time}
                          </span>
                        </div>
                        <div className="flex items-center gap-1 text-sm text-gray-500 mt-1">
                          <MapPin className="w-3 h-3" />
                          {appointment.location}
                        </div>
                        {appointment.preparation && (
                          <div className="mt-2 p-2 bg-yellow-50 rounded text-sm text-yellow-800">
                            <strong>Preparation:</strong> {appointment.preparation}
                          </div>
                        )}
                        <div className="flex gap-2 mt-3">
                          <Button size="sm" variant="outline">
                            <Phone className="w-3 h-3 mr-1" />
                            Call
                          </Button>
                          <Button size="sm" variant="outline">
                            <MapPin className="w-3 h-3 mr-1" />
                            Directions
                          </Button>
                          <Link href={`/patient/appointments/${appointment.id}`}>
                            <Button size="sm">View Details</Button>
                          </Link>
                        </div>
                      </div>
                    ))}
                    <Link href="/patient/appointments">
                      <Button variant="outline" className="w-full bg-transparent">
                        View All Appointments
                      </Button>
                    </Link>
                  </div>
                </CardContent>
              </Card>

              {/* Recent Activity */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <Activity className="w-5 h-5" />
                    Recent Activity
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    {recentActivities.map((activity) => (
                      <div key={activity.id} className="flex items-start gap-3 p-3 border rounded-lg">
                        <div className="w-8 h-8 bg-blue-100 rounded-full flex items-center justify-center">
                          {activity.type === "appointment" && <Calendar className="w-4 h-4 text-blue-600" />}
                          {activity.type === "prescription" && <Heart className="w-4 h-4 text-purple-600" />}
                          {activity.type === "test" && <Activity className="w-4 h-4 text-green-600" />}
                        </div>
                        <div className="flex-1">
                          <h4 className="font-medium text-sm">{activity.title}</h4>
                          <p className="text-sm text-gray-600">{activity.description}</p>
                          <div className="flex items-center justify-between mt-1">
                            <span className="text-xs text-gray-500">{activity.date}</span>
                            <Badge variant="outline" className="text-xs">
                              {activity.status}
                            </Badge>
                          </div>
                        </div>
                      </div>
                    ))}
                    <Link href="/patient/activity">
                      <Button variant="outline" className="w-full bg-transparent">
                        View All Activity
                      </Button>
                    </Link>
                  </div>
                </CardContent>
              </Card>
            </div>

            {/* Health Insights */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Bot className="w-5 h-5" />
                  AI Health Insights
                </CardTitle>
                <CardDescription>Personalized recommendations based on your health data</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  <div className="p-4 bg-green-50 border border-green-200 rounded-lg">
                    <div className="flex items-center gap-2 mb-2">
                      <CheckCircle className="w-4 h-4 text-green-600" />
                      <span className="font-medium text-green-800">Great Progress!</span>
                    </div>
                    <p className="text-sm text-green-700">
                      Your blood pressure has been consistently in the normal range for the past month. Keep up the good
                      work with your medication and lifestyle choices.
                    </p>
                  </div>
                  <div className="p-4 bg-blue-50 border border-blue-200 rounded-lg">
                    <div className="flex items-center gap-2 mb-2">
                      <Activity className="w-4 h-4 text-blue-600" />
                      <span className="font-medium text-blue-800">Activity Suggestion</span>
                    </div>
                    <p className="text-sm text-blue-700">
                      You're close to reaching your daily step goal! A 15-minute walk after dinner would help you achieve
                      your target.
                    </p>
                  </div>
                  <Link href="/patient/ai-health">
                    <Button variant="outline" className="w-full bg-transparent">
                      <Bot className="w-4 h-4 mr-2" />
                      Get More AI Insights
                    </Button>
                  </Link>
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="consent" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Shield className="w-5 h-5" />
                  Data Consent Management
                </CardTitle>
                <CardDescription>Control how your health data is shared and used</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-6">
                  {consentSettings.map((setting) => (
                    <div key={setting.id} className="flex items-center justify-between p-4 border rounded-lg">
                      <div className="flex-1">
                        <h4 className="font-medium">{setting.title}</h4>
                        <p className="text-sm text-gray-600">{setting.description}</p>
                      </div>
                      <Switch defaultChecked={setting.enabled} />
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Lock className="w-5 h-5" />
                  Privacy Settings
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  <div className="flex items-center justify-between">
                    <div>
                      <h4 className="font-medium">Two-Factor Authentication</h4>
                      <p className="text-sm text-gray-600">Add an extra layer of security</p>
                    </div>
                    <Button variant="outline" size="sm">Enable</Button>
                  </div>
                  <div className="flex items-center justify-between">
                    <div>
                      <h4 className="font-medium">Session Timeout</h4>
                      <p className="text-sm text-gray-600">Auto-logout after inactivity</p>
                    </div>
                    <Button variant="outline" size="sm">Configure</Button>
                  </div>
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="settings" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <User className="w-5 h-5" />
                  Profile Settings
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-6">
                  {/* eMedID Information */}
                  <EmedIdDisplay variant="profile" />
                  
                  <div className="border-t pt-6">
                    <h4 className="font-medium mb-4">Personal Information</h4>
                    <div className="space-y-4">
                      <div>
                        <Label htmlFor="name">Full Name</Label>
                        <Input id="name" defaultValue="John Doe" className="mt-1" />
                      </div>
                      <div>
                        <Label htmlFor="email">Email</Label>
                        <Input id="email" type="email" defaultValue="john.doe@example.com" className="mt-1" />
                      </div>
                      <div>
                        <Label htmlFor="phone">Phone Number</Label>
                        <Input id="phone" defaultValue="+1 (555) 123-4567" className="mt-1" />
                      </div>
                      <Button>Save Changes</Button>
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Lock className="w-5 h-5" />
                  PIN Management
                </CardTitle>
                <CardDescription>Manage your 6-digit PIN for daily logins</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  <div className="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
                    <div>
                      <h4 className="font-medium">Current PIN Status</h4>
                      <p className="text-sm text-gray-600">Your PIN is used for eMedID + PIN login</p>
                    </div>
                    <Badge variant="outline" className="flex items-center gap-1">
                      <Lock className="w-3 h-3" />
                      PIN Set
                    </Badge>
                  </div>
                  <div className="flex gap-2">
                    <Button variant="outline" size="sm">
                      <Lock className="w-4 h-4 mr-2" />
                      Change PIN
                    </Button>
                    <Button variant="outline" size="sm">
                      <Unlock className="w-4 h-4 mr-2" />
                      Reset PIN
                    </Button>
                  </div>
                  <div className="text-xs text-gray-500">
                    <p>• Your PIN is securely hashed and never stored in plain text</p>
                    <p>• PIN changes require re-authentication</p>
                    <p>• Keep your PIN private and secure</p>
                  </div>
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Bell className="w-5 h-5" />
                  Notification Preferences
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  <div className="flex items-center justify-between">
                    <div>
                      <h4 className="font-medium">Appointment Reminders</h4>
                      <p className="text-sm text-gray-600">Get notified before appointments</p>
                    </div>
                    <Switch defaultChecked />
                  </div>
                  <div className="flex items-center justify-between">
                    <div>
                      <h4 className="font-medium">Health Alerts</h4>
                      <p className="text-sm text-gray-600">Important health notifications</p>
                    </div>
                    <Switch defaultChecked />
                  </div>
                  <div className="flex items-center justify-between">
                    <div>
                      <h4 className="font-medium">Medication Reminders</h4>
                      <p className="text-sm text-gray-600">Daily medication alerts</p>
                    </div>
                    <Switch />
                  </div>
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Settings className="w-5 h-5" />
                  App Settings
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  <div className="flex items-center justify-between">
                    <div>
                      <h4 className="font-medium">Dark Mode</h4>
                      <p className="text-sm text-gray-600">Use dark theme</p>
                    </div>
                    <Switch />
                  </div>
                  <div className="flex items-center justify-between">
                    <div>
                      <h4 className="font-medium">Offline Mode</h4>
                      <p className="text-sm text-gray-600">Work without internet</p>
                    </div>
                    <Switch defaultChecked disabled />
                  </div>
                  <div className="flex items-center justify-between">
                    <div>
                      <h4 className="font-medium">Auto-Sync</h4>
                      <p className="text-sm text-gray-600">Sync data automatically</p>
                    </div>
                    <Switch defaultChecked />
                  </div>
                  <div className="flex items-center justify-between">
                    <div>
                      <h4 className="font-medium">Manual Sync</h4>
                      <p className="text-sm text-gray-600">Sync now</p>
                    </div>
                    <Button 
                      size="sm" 
                      onClick={async () => {
                        try {
                          setSyncMessage("Syncing...");
                          const result = await offlineActions.manualSync();
                          setSyncMessage(result.success ? "Sync successful!" : "Sync failed");
                          setTimeout(() => setSyncMessage(""), 3000);
                        } catch (error) {
                          setSyncMessage("Sync failed");
                          setTimeout(() => setSyncMessage(""), 3000);
                        }
                      }}
                      disabled={offlineState.isSyncing || offlineState.pendingChanges === 0}
                    >
                      {offlineState.isSyncing ? "Syncing..." : "Sync"}
                    </Button>
                  </div>
                  {syncMessage && (
                    <div className="mt-2 text-sm text-gray-600">
                      {syncMessage}
                    </div>
                  )}
                  <div className="flex items-center justify-between">
                    <div>
                      <h4 className="font-medium">Auto-Sync</h4>
                      <p className="text-sm text-gray-600">Sync data automatically</p>
                    </div>
                    <Switch defaultChecked />
                  </div>
                </div>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </div>
    </div>
  )
}
