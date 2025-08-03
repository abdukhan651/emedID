"use client"

import { useState, useEffect } from "react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Input } from "@/components/ui/input"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Alert, AlertDescription } from "@/components/ui/alert"
import { Breadcrumb } from "@/components/ui/breadcrumb"
import {
  FileText,
  Download,
  Search,
  Filter,
  Calendar,
  User,
  Heart,
  TestTube,
  Pill,
  Shield,
  Eye,
  Share,
  Lock,
  AlertTriangle,
  Loader2,
} from "lucide-react"
import { getBreadcrumbs } from "@/lib/breadcrumbs"
import { apiService } from "@/lib/apiService"

interface MedicalRecord {
  id: string;
  record_type: string;
  title: string;
  description: string;
  provider_name: string;
  visit_date: string;
  diagnosis?: string;
  symptoms?: string[];
  treatment?: string;
  notes?: string;
  attachments?: string[];
  created_at: string;
  updated_at: string;
}

interface HealthMetric {
  id: string;
  metric_type: string;
  value: string;
  unit: string;
  status: string;
  measured_at: string;
  notes?: string;
}

export default function MedicalRecordsPage() {
  const [searchQuery, setSearchQuery] = useState("")
  const [selectedRecord, setSelectedRecord] = useState<MedicalRecord | null>(null)
  const [medicalRecords, setMedicalRecords] = useState<MedicalRecord[]>([])
  const [healthMetrics, setHealthMetrics] = useState<HealthMetric[]>([])
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [activeTab, setActiveTab] = useState("all")

  // Fetch medical records and health metrics on component mount
  useEffect(() => {
    const fetchData = async () => {
      try {
        setIsLoading(true)
        setError(null)
        
        // Fetch both medical records and health metrics
        const [recordsResponse, metricsResponse] = await Promise.all([
          apiService.getPatientMedicalRecords(),
          apiService.getPatientHealthMetrics()
        ])
        
        if (recordsResponse.success && recordsResponse.data) {
          // Handle paginated response - extract results array
          const records = Array.isArray(recordsResponse.data) 
            ? recordsResponse.data 
            : recordsResponse.data.results || recordsResponse.data.data || [];
          setMedicalRecords(records)
        } else {
          setError(recordsResponse.error || 'Failed to load medical records')
          setMedicalRecords([]) // Ensure it's always an array
        }
        
        if (metricsResponse.success && metricsResponse.data) {
          // Handle paginated response - extract results array
          const metrics = Array.isArray(metricsResponse.data) 
            ? metricsResponse.data 
            : metricsResponse.data.results || metricsResponse.data.data || [];
          setHealthMetrics(metrics)
        } else {
          setHealthMetrics([]) // Ensure it's always an array
        }
        
      } catch (error) {
        console.error('Error fetching medical records:', error)
        setError('Failed to load medical records')
        setMedicalRecords([]) // Ensure it's always an array
        setHealthMetrics([]) // Ensure it's always an array
      } finally {
        setIsLoading(false)
      }
    }

    fetchData()
  }, [])

  // Filter records based on search query and active tab
  const filteredRecords = medicalRecords.filter(record => {
    const matchesSearch = record.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
                         record.description.toLowerCase().includes(searchQuery.toLowerCase()) ||
                         record.provider_name.toLowerCase().includes(searchQuery.toLowerCase())
    
    const matchesTab = activeTab === "all" || record.record_type === activeTab
    
    return matchesSearch && matchesTab
  })

  // Group records by type for statistics
  const recordStats = {
    total: medicalRecords.length,
    consultation: medicalRecords.filter(r => r.record_type === 'consultation').length,
    test_result: medicalRecords.filter(r => r.record_type === 'test_result').length,
    prescription: medicalRecords.filter(r => r.record_type === 'prescription').length,
    vaccination: medicalRecords.filter(r => r.record_type === 'vaccination').length,
    surgery: medicalRecords.filter(r => r.record_type === 'surgery').length,
    imaging: medicalRecords.filter(r => r.record_type === 'imaging').length,
    lab_result: medicalRecords.filter(r => r.record_type === 'lab_result').length,
    emergency: medicalRecords.filter(r => r.record_type === 'emergency').length,
  }

  const getRecordIcon = (type: string) => {
    switch (type) {
      case 'consultation':
        return User
      case 'test_result':
      case 'lab_result':
        return TestTube
      case 'prescription':
        return Pill
      case 'vaccination':
        return Shield
      case 'surgery':
        return Heart
      case 'imaging':
        return Eye
      case 'emergency':
        return AlertTriangle
      default:
        return FileText
    }
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'completed':
      case 'reviewed':
        return 'default'
      case 'pending':
        return 'secondary'
      case 'critical':
        return 'destructive'
      default:
        return 'outline'
    }
  }

  const getRecordTypeDisplay = (type: string) => {
    switch (type) {
      case 'consultation':
        return 'Consultation'
      case 'test_result':
        return 'Test Result'
      case 'prescription':
        return 'Prescription'
      case 'vaccination':
        return 'Vaccination'
      case 'surgery':
        return 'Surgery'
      case 'imaging':
        return 'Imaging'
      case 'lab_result':
        return 'Lab Result'
      case 'emergency':
        return 'Emergency'
      default:
        return type.replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase())
    }
  }

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <Loader2 className="w-8 h-8 animate-spin mx-auto mb-4 text-blue-600" />
          <p className="text-gray-600">Loading your medical records...</p>
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center max-w-md mx-auto p-6">
          <AlertTriangle className="w-12 h-12 text-red-500 mx-auto mb-4" />
          <h2 className="text-xl font-semibold mb-2">Unable to Load Records</h2>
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
          <Breadcrumb items={getBreadcrumbs('patientRecords')} />
        </div>
      </div>

      {/* Header */}
      <div className="bg-white shadow-sm border-b">
        <div className="container mx-auto px-4 py-6">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-2xl font-bold">Medical Records</h1>
              <p className="text-gray-600">Your complete health history and medical information</p>
            </div>
            <div className="flex items-center gap-2">
              <Button variant="outline" size="sm">
                <Download className="w-4 h-4 mr-2" />
                Export
              </Button>
              <Button variant="outline" size="sm">
                <Share className="w-4 h-4 mr-2" />
                Share
              </Button>
            </div>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="container mx-auto px-4 py-6">
        {/* Statistics Cards */}
        <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-9 gap-4 mb-6">
          <Card>
            <CardContent className="p-4">
              <div className="text-2xl font-bold">{recordStats.total}</div>
              <p className="text-sm text-gray-600">Total Records</p>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="p-4">
              <div className="text-2xl font-bold">{recordStats.consultation}</div>
              <p className="text-sm text-gray-600">Consultations</p>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="p-4">
              <div className="text-2xl font-bold">{recordStats.test_result + recordStats.lab_result}</div>
              <p className="text-sm text-gray-600">Test Results</p>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="p-4">
              <div className="text-2xl font-bold">{recordStats.prescription}</div>
              <p className="text-sm text-gray-600">Prescriptions</p>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="p-4">
              <div className="text-2xl font-bold">{recordStats.vaccination}</div>
              <p className="text-sm text-gray-600">Vaccinations</p>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="p-4">
              <div className="text-2xl font-bold">{recordStats.surgery}</div>
              <p className="text-sm text-gray-600">Surgeries</p>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="p-4">
              <div className="text-2xl font-bold">{recordStats.imaging}</div>
              <p className="text-sm text-gray-600">Imaging</p>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="p-4">
              <div className="text-2xl font-bold">{recordStats.emergency}</div>
              <p className="text-sm text-gray-600">Emergency</p>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="p-4">
              <div className="text-2xl font-bold">{healthMetrics.length}</div>
              <p className="text-sm text-gray-600">Health Metrics</p>
            </CardContent>
          </Card>
        </div>

        {/* Search and Filter */}
        <div className="flex flex-col md:flex-row gap-4 mb-6">
          <div className="flex-1">
            <div className="relative">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-4 h-4" />
              <Input
                placeholder="Search medical records..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="pl-10"
              />
            </div>
          </div>
          <Button variant="outline">
            <Filter className="w-4 h-4 mr-2" />
            Filter
          </Button>
        </div>

        {/* Records Tabs */}
        <Tabs value={activeTab} onValueChange={setActiveTab} className="space-y-6">
          <TabsList className="grid w-full grid-cols-9">
            <TabsTrigger value="all">All</TabsTrigger>
            <TabsTrigger value="consultation">Consultations</TabsTrigger>
            <TabsTrigger value="test_result">Tests</TabsTrigger>
            <TabsTrigger value="prescription">Prescriptions</TabsTrigger>
            <TabsTrigger value="vaccination">Vaccinations</TabsTrigger>
            <TabsTrigger value="surgery">Surgeries</TabsTrigger>
            <TabsTrigger value="imaging">Imaging</TabsTrigger>
            <TabsTrigger value="lab_result">Lab Results</TabsTrigger>
            <TabsTrigger value="emergency">Emergency</TabsTrigger>
          </TabsList>

          <TabsContent value={activeTab} className="space-y-4">
            {filteredRecords.length === 0 ? (
              <Card>
                <CardContent className="p-8 text-center">
                  <FileText className="w-12 h-12 text-gray-400 mx-auto mb-4" />
                  <h3 className="text-lg font-medium mb-2">No records found</h3>
                  <p className="text-gray-600">
                    {searchQuery ? 'Try adjusting your search terms.' : 'No medical records available yet.'}
                  </p>
                </CardContent>
              </Card>
            ) : (
              <div className="grid gap-4">
                {filteredRecords.map((record) => {
                  const IconComponent = getRecordIcon(record.record_type)
                  return (
                    <Card key={record.id} className="hover:shadow-md transition-shadow cursor-pointer" onClick={() => setSelectedRecord(record)}>
                      <CardContent className="p-6">
                        <div className="flex items-start justify-between">
                          <div className="flex items-start gap-4">
                            <div className="w-12 h-12 bg-blue-100 rounded-full flex items-center justify-center">
                              <IconComponent className="w-6 h-6 text-blue-600" />
                            </div>
                            <div className="flex-1">
                              <div className="flex items-center gap-2 mb-2">
                                <h3 className="font-semibold">{record.title}</h3>
                                <Badge variant="outline">{getRecordTypeDisplay(record.record_type)}</Badge>
                              </div>
                              <p className="text-gray-600 mb-2">{record.description}</p>
                              <div className="flex items-center gap-4 text-sm text-gray-500">
                                <span className="flex items-center gap-1">
                                  <User className="w-4 h-4" />
                                  {record.provider_name}
                                </span>
                                <span className="flex items-center gap-1">
                                  <Calendar className="w-4 h-4" />
                                  {new Date(record.visit_date).toLocaleDateString()}
                                </span>
                              </div>
                              {record.diagnosis && (
                                <div className="mt-2">
                                  <span className="text-sm font-medium">Diagnosis: </span>
                                  <span className="text-sm text-gray-600">{record.diagnosis}</span>
                                </div>
                              )}
                            </div>
                          </div>
                          <div className="flex items-center gap-2">
                            <Button variant="outline" size="sm">
                              <Eye className="w-4 h-4" />
                            </Button>
                            <Button variant="outline" size="sm">
                              <Download className="w-4 h-4" />
                            </Button>
                          </div>
                        </div>
                      </CardContent>
                    </Card>
                  )
                })}
              </div>
            )}
          </TabsContent>
        </Tabs>

        {/* Health Metrics Section */}
        {healthMetrics.length > 0 && (
          <Card className="mt-8">
            <CardHeader>
              <CardTitle>Recent Health Metrics</CardTitle>
              <CardDescription>Your latest health measurements and vital signs</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {healthMetrics.slice(0, 6).map((metric) => (
                  <div key={metric.id} className="p-4 border rounded-lg">
                    <div className="flex items-center justify-between mb-2">
                      <h4 className="font-medium capitalize">{metric.metric_type.replace('_', ' ')}</h4>
                      <Badge variant={metric.status === 'normal' ? 'default' : 'destructive'}>
                        {metric.status}
                      </Badge>
                    </div>
                    <p className="text-2xl font-bold">{metric.value} {metric.unit}</p>
                    <p className="text-sm text-gray-600">
                      {new Date(metric.measured_at).toLocaleDateString()}
                    </p>
                    {metric.notes && (
                      <p className="text-sm text-gray-500 mt-1">{metric.notes}</p>
                    )}
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        )}
      </div>

      {/* Record Detail Modal */}
      {selectedRecord && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-lg max-w-2xl w-full max-h-[90vh] overflow-y-auto">
            <div className="p-6">
              <div className="flex items-center justify-between mb-4">
                <h2 className="text-xl font-semibold">{selectedRecord.title}</h2>
                <Button variant="outline" size="sm" onClick={() => setSelectedRecord(null)}>
                  ×
                </Button>
              </div>
              
              <div className="space-y-4">
                <div>
                  <h3 className="font-medium mb-2">Record Details</h3>
                  <div className="grid grid-cols-2 gap-4 text-sm">
                    <div>
                      <span className="text-gray-600">Type: </span>
                      <Badge variant="outline">{getRecordTypeDisplay(selectedRecord.record_type)}</Badge>
                    </div>
                    <div>
                      <span className="text-gray-600">Provider: </span>
                      <span>{selectedRecord.provider_name}</span>
                    </div>
                    <div>
                      <span className="text-gray-600">Date: </span>
                      <span>{new Date(selectedRecord.visit_date).toLocaleDateString()}</span>
                    </div>
                    <div>
                      <span className="text-gray-600">Created: </span>
                      <span>{new Date(selectedRecord.created_at).toLocaleDateString()}</span>
                    </div>
                  </div>
                </div>

                <div>
                  <h3 className="font-medium mb-2">Description</h3>
                  <p className="text-gray-700">{selectedRecord.description}</p>
                </div>

                {selectedRecord.diagnosis && (
                  <div>
                    <h3 className="font-medium mb-2">Diagnosis</h3>
                    <p className="text-gray-700">{selectedRecord.diagnosis}</p>
                  </div>
                )}

                {selectedRecord.symptoms && (
                  (Array.isArray(selectedRecord.symptoms) && selectedRecord.symptoms.length > 0) ||
                  (typeof selectedRecord.symptoms === 'string' && selectedRecord.symptoms.trim() !== '')
                ) && (
                  <div>
                    <h3 className="font-medium mb-2">Symptoms</h3>
                    <ul className="list-disc list-inside text-gray-700">
                      {Array.isArray(selectedRecord.symptoms) 
                        ? selectedRecord.symptoms.map((symptom, index) => (
                            <li key={index}>{symptom}</li>
                          ))
                        : typeof selectedRecord.symptoms === 'string'
                        ? selectedRecord.symptoms.split(',').map((symptom, index) => (
                            <li key={index}>{symptom.trim()}</li>
                          ))
                        : null
                      }
                    </ul>
                  </div>
                )}

                {selectedRecord.treatment && (
                  <div>
                    <h3 className="font-medium mb-2">Treatment</h3>
                    <p className="text-gray-700">{selectedRecord.treatment}</p>
                  </div>
                )}

                {selectedRecord.notes && (
                  <div>
                    <h3 className="font-medium mb-2">Notes</h3>
                    <p className="text-gray-700">{selectedRecord.notes}</p>
                  </div>
                )}

                {selectedRecord.attachments && selectedRecord.attachments.length > 0 && (
                  <div>
                    <h3 className="font-medium mb-2">Attachments</h3>
                    <div className="space-y-2">
                      {selectedRecord.attachments.map((attachment, index) => (
                        <Button key={index} variant="outline" size="sm" className="w-full justify-start">
                          <FileText className="w-4 h-4 mr-2" />
                          {attachment}
                        </Button>
                      ))}
                    </div>
                  </div>
                )}
              </div>

              <div className="flex gap-2 mt-6">
                <Button className="flex-1">
                  <Download className="w-4 h-4 mr-2" />
                  Download Record
                </Button>
                <Button variant="outline" className="flex-1">
                  <Share className="w-4 h-4 mr-2" />
                  Share Record
                </Button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
