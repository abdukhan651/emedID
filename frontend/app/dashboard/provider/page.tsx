"use client"

import { useState, useEffect } from "react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Badge } from "@/components/ui/badge"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Alert, AlertDescription } from "@/components/ui/alert"
import { Stethoscope, Search, Users, FileText, Plus, AlertTriangle, Shield, Bot, Upload, Eye, User, Calendar } from "lucide-react"
import Link from "next/link"
import { Navigation } from "@/components/Navigation"
import { apiService, ProviderDashboardStats, ProviderRecentPatient, ProviderTodaySchedule, FacilityPatient } from "@/lib/api"
// import { ProviderDashboardStats, ProviderRecentPatient, ProviderTodaySchedule } from "@/lib/api"
import {  ProviderDashboardStats, ProviderRecentPatient, ProviderTodaySchedule } from "@/lib/api"  

interface MedicalRecord {
  id: number;
  title: string;
  description: string;
  visit_date: string;
}

interface FacilityPatient {
  id: number;
  full_name: string;
  emed_id: string;
  blood_type: string;
  last_visit: string | null;
}

export default function ProviderDashboard() {
  const [patientIdentifier, setPatientIdentifier] = useState("")
  const [otp, setOtp] = useState("")
  const [accessStep, setAccessStep] = useState("request") // "request", "verify", "records"
  const [records, setRecords] = useState<MedicalRecord[]>([])
  const [recordsLoading, setRecordsLoading] = useState(false)
  const [recordsError, setRecordsError] = useState<string | null>(null)
  const [patientInfo, setPatientInfo] = useState<any>(null)

  const handleRequestAccess = async () => {
    setRecordsError(null)
    if (!patientIdentifier) {
      setRecordsError("Patient identifier is required.")
      return
    }
    try {
      const response = await apiService.requestRecordAccess(patientIdentifier)
      if (response.success) {
        setAccessStep("verify")
      } else {
        setRecordsError(response.error || "Failed to request access.")
      }
    } catch (error) {
      setRecordsError("An error occurred while requesting access.")
    }
  }

  const handleVerifyOtp = async () => {
    setRecordsError(null)
    setRecordsLoading(true)
    try {
      const recordsResponse = await apiService.getPatientMedicalRecordsByOtp(patientIdentifier, otp)
      const patientDetailsResponse = await apiService.getPatientDetailsByIdentifier(patientIdentifier)

      if (recordsResponse.success && Array.isArray(recordsResponse.data)) {
        setRecords(recordsResponse.data as MedicalRecord[])
        setAccessStep("records")
      } else if (recordsResponse.success) {
        setRecords(Array.isArray(recordsResponse.data) ? recordsResponse.data : [recordsResponse.data].filter(Boolean) as MedicalRecord[]);
        setAccessStep("records");
      } else {
        setRecordsError(recordsResponse.error || "Failed to verify OTP or fetch records.")
      }

      if (patientDetailsResponse.success) {
        setPatientInfo(patientDetailsResponse.data)
      } else {
        console.error("Failed to fetch patient details:", patientDetailsResponse.error)
        // Optionally set an error for patient details, but don't block records display
      }

    } catch (error) {
      console.error("Error during OTP verification or data fetching:", error);
      if (error.message && error.message.includes("Invalid or expired OTP")) {
        setRecordsError("Invalid or expired OTP. Please try again.");
      } else {
        setRecordsError("An error occurred while verifying OTP or fetching data. Please try again.")
      }
    }
    finally {
      setRecordsLoading(false)
    }
  }
  const [searchQuery, setSearchQuery] = useState("")
  const [selectedPatient, setSelectedPatient] = useState<any>(null)
  const [dashboardStats, setDashboardStats] = useState<ProviderDashboardStats | null>(null)
  const [statsLoading, setStatsLoading] = useState(true)
  const [statsError, setStatsError] = useState<string | null>(null)
  const [recentPatients, setRecentPatients] = useState<ProviderRecentPatient[]>([])
  const [recentPatientsLoading, setRecentPatientsLoading] = useState(true)
  const [recentPatientsError, setRecentPatientsError] = useState<string | null>(null)
  const [todaySchedule, setTodaySchedule] = useState<ProviderTodaySchedule[]>([])
  const [scheduleLoading, setScheduleLoading] = useState(true)
  const [scheduleError, setScheduleError] = useState<string | null>(null)
  const [patients, setPatients] = useState<FacilityPatient[]>([])
  const [patientsLoading, setPatientsLoading] = useState(true)
  const [patientsError, setPatientsError] = useState<string | null>(null)
  const [filteredPatients, setFilteredPatients] = useState<FacilityPatient[]>([])

  // Fetch dashboard stats on component mount
  useEffect(() => {
    const loadDashboardStats = async () => {
      try {
        setStatsLoading(true)
        setStatsError(null)
        const response = await apiService.getProviderDashboardStats()
        if (response.success) {
          setDashboardStats(response.data as ProviderDashboardStats)
        } else {
          setStatsError(response.error || 'Failed to load dashboard stats')
        }
      } catch (error) {
        setStatsError('Failed to load dashboard stats')
        console.error('Error loading dashboard stats:', error)
      } finally {
        setStatsLoading(false)
      }
    }

    loadDashboardStats()
  }, [])

  // Fetch recent patients on component mount
  useEffect(() => {
    const loadRecentPatients = async () => {
      try {
        setRecentPatientsLoading(true)
        setRecentPatientsError(null)
        const response = await apiService.getProviderRecentPatients()
        if (response.success) {
          setRecentPatients(response.data as ProviderRecentPatient[])
        } else {
          setRecentPatientsError(response.error || 'Failed to load recent patients')
        }
      } catch (error) {
        setRecentPatientsError('Failed to load recent patients')
        console.error('Error loading recent patients:', error)
      } finally {
        setRecentPatientsLoading(false)
      }
    }

    loadRecentPatients()
  }, [])

  // Fetch today's schedule on component mount
  useEffect(() => {
    const loadTodaySchedule = async () => {
      try {
        setScheduleLoading(true)
        setScheduleError(null)
        const response = await apiService.getProviderTodaySchedule()
        if (response.success) {
          setTodaySchedule(response.data as ProviderTodaySchedule[])
        } else {
          setScheduleError(response.error || 'Failed to load today\'s schedule')
        }
      } catch (error) {
        setScheduleError('Failed to load today\'s schedule')
        console.error('Error loading today\'s schedule:', error)
      } finally {
        setScheduleLoading(false)
      }
    }

    loadTodaySchedule()
  }, [])

  // Fetch facility patients on component mount
  useEffect(() => {
    const loadFacilityPatients = async () => {
      try {
        setPatientsLoading(true)
        setPatientsError(null)
        const response = await apiService.getFacilityPatients()
        if (response.success) {
          setPatients(response.data as FacilityPatient[])
          setFilteredPatients(response.data as FacilityPatient[])
        } else {
          setPatientsError(response.error || 'Failed to load facility patients')
        }
      } catch (error) {
        setPatientsError('Failed to load facility patients')
        console.error('Error loading facility patients:', error)
      } finally {
        setPatientsLoading(false)
      }
    }

    loadFacilityPatients()
  }, [])

  // Handle patient search
  useEffect(() => {
    if (searchQuery === "") {
      setFilteredPatients(patients)
    } else {
      const lowercasedQuery = searchQuery.toLowerCase()
      const filtered = patients.filter(
        (patient) =>
          patient.full_name.toLowerCase().includes(lowercasedQuery) ||
          patient.emed_id.toLowerCase().includes(lowercasedQuery)
      )
      setFilteredPatients(filtered)
    }
  }, [searchQuery, patients])

  return (
    <Navigation 
      title="Provider Dashboard" 
      subtitle="Dr. Sarah Johnson - Cardiology"
      breadcrumbKey="providerDashboard"
      showRoleSwitcher={true}
    >
      <Tabs defaultValue="overview" className="space-y-6">
        <TabsList className="grid w-full grid-cols-6">
          <TabsTrigger value="overview">Overview</TabsTrigger>
          <TabsTrigger value="patients">Patients</TabsTrigger>
          <TabsTrigger value="schedule">Schedule</TabsTrigger>
          <TabsTrigger value="records">Records</TabsTrigger>
          <TabsTrigger value="ai">AI Health</TabsTrigger>
          <TabsTrigger value="settings">Settings</TabsTrigger>
        </TabsList>

        {/* Overview Tab */}
        <TabsContent value="overview" className="space-y-6">
          {/* Error Alert */}
          {statsError && (
            <Alert variant="destructive">
              <AlertTriangle className="h-4 w-4" />
              <AlertDescription>{statsError}</AlertDescription>
            </Alert>
          )}
          
          {/* Quick Actions */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4">
            <Card className="cursor-pointer hover:shadow-md transition-shadow">
              <CardHeader className="pb-3">
                <CardTitle className="text-sm font-medium">New Visit</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="flex items-center justify-between">
                  <Plus className="w-8 h-8 text-blue-500" />
                  <span className="text-2xl font-bold">+</span>
                </div>
              </CardContent>
            </Card>

            <Card className="cursor-pointer hover:shadow-md transition-shadow">
              <CardHeader className="pb-3">
                <CardTitle className="text-sm font-medium">Today's Patients</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="flex items-center justify-between">
                  <Users className="w-8 h-8 text-green-500" />
                  <span className="text-2xl font-bold">
                    {statsLoading ? '...' : dashboardStats?.today_patients || 0}
                  </span>
                </div>
              </CardContent>
            </Card>

            <Card className="cursor-pointer hover:shadow-md transition-shadow">
              <CardHeader className="pb-3">
                <CardTitle className="text-sm font-medium">Pending Appointments</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="flex items-center justify-between">
                  <FileText className="w-8 h-8 text-orange-500" />
                  <span className="text-2xl font-bold">
                    {statsLoading ? '...' : dashboardStats?.pending_appointments || 0}
                  </span>
                </div>
              </CardContent>
            </Card>

            <Card className="cursor-pointer hover:shadow-md transition-shadow">
              <CardHeader className="pb-3">
                <CardTitle className="text-sm font-medium">Active Cases</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="flex items-center justify-between">
                  <Users className="w-8 h-8 text-blue-500" />
                  <span className="text-2xl font-bold">
                    {statsLoading ? '...' : dashboardStats?.active_cases || 0}
                  </span>
                </div>
              </CardContent>
            </Card>

            <Card className="cursor-pointer hover:shadow-md transition-shadow">
              <CardHeader className="pb-3">
                <CardTitle className="text-sm font-medium">Weekly Prescriptions</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="flex items-center justify-between">
                  <FileText className="w-8 h-8 text-green-500" />
                  <span className="text-2xl font-bold">
                    {statsLoading ? '...' : dashboardStats?.weekly_prescriptions || 0}
                  </span>
                </div>
              </CardContent>
            </Card>

            <Card className="cursor-pointer hover:shadow-md transition-shadow">
              <CardHeader className="pb-3">
                <CardTitle className="text-sm font-medium">Pending Lab Results</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="flex items-center justify-between">
                  <AlertTriangle className="w-8 h-8 text-red-500" />
                  <span className="text-2xl font-bold">
                    {statsLoading ? '...' : dashboardStats?.pending_lab_results || 0}
                  </span>
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Recent Activity */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Recent Patients */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Users className="w-5 h-5" />
                  Recent Patients
                </CardTitle>
                <CardDescription>Patients you've seen recently</CardDescription>
              </CardHeader>
              <CardContent>
                {recentPatientsError && (
                  <Alert variant="destructive" className="mb-4">
                    <AlertTriangle className="h-4 w-4" />
                    <AlertDescription>{recentPatientsError}</AlertDescription>
                  </Alert>
                )}
                
                {recentPatientsLoading ? (
                  <div className="space-y-3">
                    {[1, 2, 3].map((i) => (
                      <div key={i} className="flex items-center justify-between p-3 border rounded-lg animate-pulse">
                        <div className="flex items-center gap-3">
                          <div className="w-8 h-8 bg-gray-200 rounded-full"></div>
                          <div>
                            <div className="h-4 bg-gray-200 rounded w-24 mb-2"></div>
                            <div className="h-3 bg-gray-200 rounded w-32"></div>
                          </div>
                        </div>
                        <div className="flex items-center gap-2">
                          <div className="h-6 bg-gray-200 rounded w-16"></div>
                          <div className="w-8 h-8 bg-gray-200 rounded"></div>
                        </div>
                      </div>
                    ))}
                  </div>
                ) : recentPatients.length === 0 ? (
                  <p className="text-gray-500 text-center py-4">No recent patients found</p>
                ) : (
                  <div className="space-y-3">
                    {recentPatients.map((patient) => (
                      <div key={patient.id} className="flex items-center justify-between p-3 border rounded-lg">
                        <div className="flex items-center gap-3">
                          <div className="w-8 h-8 bg-blue-100 rounded-full flex items-center justify-center">
                            <User className="w-4 h-4 text-blue-600" />
                          </div>
                          <div>
                            <p className="font-medium">{patient.name}</p>
                            <p className="text-sm text-gray-500">{patient.age} years • {patient.condition}</p>
                          </div>
                        </div>
                        <div className="flex items-center gap-2">
                          <Badge variant={patient.status === 'stable' ? 'default' : 'secondary'}>
                            {patient.status}
                          </Badge>
                          <Button variant="ghost" size="sm">
                            <Eye className="w-4 h-4" />
                          </Button>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </CardContent>
            </Card>

            {/* Today's Schedule */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Stethoscope className="w-5 h-5" />
                  Today's Schedule
                </CardTitle>
                <CardDescription>Your appointments for today</CardDescription>
              </CardHeader>
              <CardContent>
                {scheduleError && (
                  <Alert variant="destructive" className="mb-4">
                    <AlertTriangle className="h-4 w-4" />
                    <AlertDescription>{scheduleError}</AlertDescription>
                  </Alert>
                )}
                
                <div className="space-y-3">
                  {scheduleLoading ? (
                    <div className="space-y-3">
                      {[1, 2, 3].map((i) => (
                        <div key={i} className="flex items-center justify-between p-3 border rounded-lg animate-pulse">
                          <div className="flex items-center gap-3">
                            <div className="w-8 h-8 bg-gray-200 rounded-full"></div>
                            <div>
                              <div className="h-4 bg-gray-200 rounded w-24 mb-2"></div>
                              <div className="h-3 bg-gray-200 rounded w-32"></div>
                            </div>
                          </div>
                          <div className="flex items-center gap-2">
                            <div className="h-6 bg-gray-200 rounded w-16"></div>
                            <div className="w-8 h-8 bg-gray-200 rounded"></div>
                          </div>
                        </div>
                      ))}
                    </div>
                  ) : todaySchedule.length === 0 ? (
                    <p className="text-gray-500 text-center py-4">No appointments scheduled for today.</p>
                  ) : (
                    <div className="space-y-3">
                      {todaySchedule.map((appointment, index) => (
                        <div key={index} className="flex items-center justify-between p-3 border rounded-lg">
                          <div className="flex items-center gap-3">
                            <div className="text-sm font-mono text-gray-500 w-12">
                              {appointment.time}
                            </div>
                            <div>
                              <p className="font-medium">{appointment.patient}</p>
                              <p className="text-sm text-gray-500">{appointment.type}</p>
                            </div>
                          </div>
                          <Badge variant={
                            appointment.status === 'confirmed' ? 'default' : 
                            appointment.status === 'in-progress' ? 'secondary' : 'outline'
                          }>
                            {appointment.status}
                          </Badge>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Alerts */}
          <Alert>
            <AlertTriangle className="h-4 w-4" />
            <AlertDescription>
              You have 3 pending lab results to review and 2 patient records that need updates.
            </AlertDescription>
          </Alert>
        </TabsContent>

        {/* Patients Tab */}
        <TabsContent value="patients" className="space-y-6">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <div className="relative">
                <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-4 h-4" />
                <Input
                  placeholder="Search patients..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  className="pl-10 w-80"
                />
              </div>
            </div>
            <Button>
              <Plus className="w-4 h-4 mr-2" />
              Add Patient
            </Button>
          </div>

          <Card>
            <CardHeader>
              <CardTitle>Patient Directory</CardTitle>
              <CardDescription>Manage and view all patients registered at your facility</CardDescription>
            </CardHeader>
            <CardContent>
              {patientsError && (
                <Alert variant="destructive" className="mb-4">
                  <AlertTriangle className="h-4 w-4" />
                  <AlertDescription>{patientsError}</AlertDescription>
                </Alert>
              )}
              {patientsLoading ? (
                <div className="text-center py-8">
                  <div className="w-8 h-8 border-2 border-blue-500 border-t-transparent rounded-full animate-spin mx-auto mb-4"></div>
                  <p>Loading patients...</p>
                </div>
              ) : filteredPatients.length > 0 ? (
                <div className="space-y-4">
                  {filteredPatients.map((patient) => (
                    <div key={patient.id} className="flex items-center justify-between p-4 border rounded-lg">
                      <div className="flex items-center gap-4">
                        <div className="w-10 h-10 bg-gray-100 rounded-full flex items-center justify-center">
                          <User className="w-5 h-5 text-gray-600" />
                        </div>
                        <div>
                          <p className="font-medium">{patient.full_name}</p>
                          <p className="text-sm text-gray-500">eMedID: {patient.emed_id}</p>
                        </div>
                      </div>
                      <div className="flex items-center gap-4">
                        <div>
                          <p className="text-sm text-gray-500">Last Visit</p>
                          <p className="font-medium">{patient.last_visit || 'N/A'}</p>
                        </div>
                        <div>
                          <p className="text-sm text-gray-500">Blood Type</p>
                          <p className="font-medium">{patient.blood_type || 'N/A'}</p>
                        </div>
                        <Button variant="outline" size="sm">
                          <Eye className="w-4 h-4 mr-2" />
                          View Records
                        </Button>
                      </div>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="text-center py-12">
                  <Users className="w-12 h-12 text-gray-400 mx-auto mb-4" />
                  <h4 className="text-lg font-medium text-gray-900 mb-2">No Patients Found</h4>
                  <p className="text-gray-600">There are no patients registered at your facility yet.</p>
                </div>
              )}
            </CardContent>
          </Card>
        </TabsContent>

        {/* Schedule Tab */}
        <TabsContent value="schedule" className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>Appointment Schedule</CardTitle>
              <CardDescription>Manage your appointments and schedule</CardDescription>
            </CardHeader>
            <CardContent>
              <p className="text-gray-500">Schedule management interface will be implemented here.</p>
            </CardContent>
          </Card>
        </TabsContent>

        {/* Records Tab */}
        <TabsContent value="records" className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>Medical Records</CardTitle>
              <CardDescription>Access and manage patient medical records using OTP verification</CardDescription>
            </CardHeader>
            <CardContent>
              {accessStep === "request" && (
                <div className="space-y-4">
                  <div>
                    <label htmlFor="patientId" className="block text-sm font-medium text-gray-700">Patient eMedID or Fayda ID</label>
                    <Input id="patientId" type="text" placeholder="Enter patient ID" value={patientIdentifier} onChange={(e) => setPatientIdentifier(e.target.value)} />
                  </div>
                  <Button onClick={handleRequestAccess}>Request Access</Button>
                  {recordsError && <p className="text-red-500 text-sm">{recordsError}</p>}
                </div>
              )}
              {accessStep === "verify" && (
                <div className="space-y-4">
                  <p>An OTP has been sent to the patient's registered email. Please ask the patient for the code to proceed.</p>
                  <div>
                    <label htmlFor="otp" className="block text-sm font-medium text-gray-700">One-Time Password (OTP)</label>
                    <Input id="otp" type="text" placeholder="Enter OTP from patient" value={otp} onChange={(e) => setOtp(e.target.value)} />
                  </div>
                  <Button onClick={handleVerifyOtp} disabled={recordsLoading}>
                    {recordsLoading ? "Verifying..." : "View Records"}
                  </Button>
                  <Button variant="outline" onClick={() => setAccessStep("request")}>Back</Button>
                  {recordsError && <p className="text-red-500 text-sm">{recordsError}</p>}
                </div>
              )}
              {accessStep === "records" && (
                <div className="grid lg:grid-cols-3 gap-6">
                  {/* Patient Info Sidebar */}
                  <div className="lg:col-span-1">
                    <Card>
                      <CardHeader>
                        <CardTitle className="flex items-center gap-2">
                          <User className="w-5 h-5" />
                          Patient Information
                        </CardTitle>
                      </CardHeader>
                      <CardContent className="space-y-4">
                        <div>
                          <p className="text-sm font-medium">Patient ID</p>
                          <p className="text-lg font-semibold">{patientInfo?.emed_id || patientIdentifier}</p>
                        </div>
                        <div>
                          <p className="text-sm font-medium">Name</p>
                          <p className="text-sm text-gray-600">{patientInfo?.full_name || 'N/A'}</p>
                        </div>
                        <div>
                          <p className="text-sm font-medium">Age</p>
                          <p className="text-sm text-gray-600">{patientInfo?.age ? `${patientInfo.age} years` : 'N/A'}</p>
                        </div>
                        <div>
                          <p className="text-sm font-medium">Blood Type</p>
                          <p className="text-sm text-gray-600">{patientInfo?.blood_type || 'N/A'}</p>
                        </div>
                      </CardContent>
                    </Card>
                  </div>

                  {/* Records Section */}
                  <div className="lg:col-span-2">
                    <div className="flex items-center justify-between mb-4">
                      <h3 className="text-lg font-medium">Medical Records</h3>
                      <div className="flex gap-2">
                        <Link href={`/dashboard/provider/visit-record?patient=${patientIdentifier}`}>
                          <Button>
                            <Plus className="w-4 h-4 mr-2" />
                            Add New Record
                          </Button>
                        </Link>
                        <Button variant="outline" onClick={() => { setAccessStep("request"); setRecords([]); setPatientIdentifier(""); setOtp("") }}>
                          Start New Search
                        </Button>
                      </div>
                    </div>
                    
                    <Card>
                      <CardContent className="p-6">
                        {recordsLoading ? (
                          <div className="text-center py-8">
                            <div className="w-8 h-8 border-2 border-blue-500 border-t-transparent rounded-full animate-spin mx-auto mb-4"></div>
                            <p>Loading records...</p>
                          </div>
                        ) : records.length > 0 ? (
                          <div className="space-y-4">
                            {records.map((record, index) => (
                              <div key={`${record.id}-${index}`} className="p-4 border rounded-lg hover:shadow-sm transition-shadow">
                                <div className="flex items-start justify-between">
                                  <div className="flex-1">
                                    <h4 className="font-medium text-lg">{record.title}</h4>
                                    <p className="text-sm text-gray-600 mt-1">{record.description}</p>
                                    <div className="flex items-center gap-4 mt-2 text-xs text-gray-500">
                                      <span>{record.visit_date}</span>
                                    </div>
                                  </div>
                                  <Button variant="ghost" size="sm">
                                    <Eye className="w-4 h-4" />
                                  </Button>
                                </div>
                              </div>
                            ))}
                          </div>
                        ) : (
                          <div className="text-center py-12">
                            <FileText className="w-12 h-12 text-gray-400 mx-auto mb-4" />
                            <h4 className="text-lg font-medium text-gray-900 mb-2">No Records Found</h4>
                            <p className="text-gray-600 mb-6">This patient doesn't have any medical records yet.</p>
                            <Link href={`/dashboard/provider/visit-record?patient=${patientIdentifier}`}>
                              <Button>
                                <Plus className="w-4 h-4 mr-2" />
                                Create First Record
                              </Button>
                            </Link>
                          </div>
                        )}
                      </CardContent>
                    </Card>
                  </div>
                </div>
              )}
            </CardContent>
          </Card>
        </TabsContent>

        {/* AI Health Tab */}
        <TabsContent value="ai" className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>AI Health Assistant</CardTitle>
              <CardDescription>AI-powered health analysis and recommendations</CardDescription>
            </CardHeader>
            <CardContent>
              <p className="text-gray-500">AI health interface will be implemented here.</p>
            </CardContent>
          </Card>
        </TabsContent>

        {/* Settings Tab */}
        <TabsContent value="settings" className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>Provider Settings</CardTitle>
              <CardDescription>Manage your account and preferences</CardDescription>
            </CardHeader>
            <CardContent>
              <p className="text-gray-500">Settings interface will be implemented here.</p>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </Navigation>
  )
}