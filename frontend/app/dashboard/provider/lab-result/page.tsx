"use client"

import { useState } from "react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Textarea } from "@/components/ui/textarea"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Badge } from "@/components/ui/badge"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Alert, AlertDescription } from "@/components/ui/alert"
import { Breadcrumb } from "@/components/ui/breadcrumb"
import {
  TestTube,
  User,
  Calendar,
  Upload,
  FileText,
  AlertTriangle,
  Save,
  ArrowLeft,
  Plus,
  CheckCircle,
  Activity,
  TrendingUp,
  TrendingDown,
  Minus,
} from "lucide-react"
import Link from "next/link"
import { getBreadcrumbs } from "@/lib/breadcrumbs"

interface LabResultItem {
  name: string;
  value: string;
  unit: string;
  normal: string;
  status: string;
}

export default function LabResultPage() {
  const [isLoading, setIsLoading] = useState(false)
  const [patientData, setPatientData] = useState({
    name: "John Doe",
    age: 45,
    id: "P-2024-001",
    bloodType: "O+",
  })

  const [labData, setLabData] = useState({
    date: new Date().toISOString().split('T')[0],
    testType: "",
    labName: "",
    orderedBy: "Dr. Sarah Johnson",
    results: [] as LabResultItem[],
    notes: "",
    status: "completed",
  })

  const testTypes = [
    "Complete Blood Count (CBC)",
    "Comprehensive Metabolic Panel (CMP)",
    "Lipid Panel",
    "HbA1c",
    "Thyroid Function Tests",
    "Urinalysis",
    "Chest X-Ray",
    "ECG",
    "Echocardiogram",
    "CT Scan",
    "MRI",
    "Ultrasound",
  ]

  const labNames = [
    "City General Hospital Lab",
    "Community Health Center Lab",
    "Regional Medical Center Lab",
    "Private Diagnostic Center",
    "National Reference Laboratory",
  ]

  const commonResults = {
    "Complete Blood Count (CBC)": [
      { name: "Hemoglobin", unit: "g/dL", normal: "12.0-15.5" },
      { name: "White Blood Cells", unit: "/μL", normal: "4,500-11,000" },
      { name: "Platelets", unit: "/μL", normal: "150,000-450,000" },
      { name: "Red Blood Cells", unit: "M/μL", normal: "4.0-5.2" },
    ],
    "Lipid Panel": [
      { name: "Total Cholesterol", unit: "mg/dL", normal: "<200" },
      { name: "HDL", unit: "mg/dL", normal: ">40" },
      { name: "LDL", unit: "mg/dL", normal: "<100" },
      { name: "Triglycerides", unit: "mg/dL", normal: "<150" },
    ],
    "Comprehensive Metabolic Panel (CMP)": [
      { name: "Glucose", unit: "mg/dL", normal: "70-100" },
      { name: "Creatinine", unit: "mg/dL", normal: "0.6-1.2" },
      { name: "BUN", unit: "mg/dL", normal: "7-20" },
      { name: "Sodium", unit: "mEq/L", normal: "135-145" },
      { name: "Potassium", unit: "mEq/L", normal: "3.5-5.0" },
    ],
  }

  const handleSave = async () => {
    setIsLoading(true)
    // Simulate saving
    setTimeout(() => {
      setIsLoading(false)
      alert("Lab result saved successfully!")
    }, 2000)
  }

  const addResult = () => {
    setLabData(prev => ({
      ...prev,
      results: [...prev.results, { name: "", value: "", unit: "", normal: "", status: "normal" }]
    }))
  }

  const updateResult = (index: number, field: string, value: string) => {
    setLabData(prev => ({
      ...prev,
      results: prev.results.map((result, i) => 
        i === index ? { ...result, [field]: value } : result
      )
    }))
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case "normal":
        return "default"
      case "elevated":
        return "secondary"
      case "high":
        return "destructive"
      case "low":
        return "outline"
      default:
        return "secondary"
    }
  }

  const getTrendIcon = (value: string, normal: string) => {
    // Simple logic to determine trend based on value vs normal range
    if (!value || !normal) return <Minus className="w-4 h-4 text-gray-600" />
    
    const numValue = parseFloat(value)
    const normalRange = normal.replace(/[^0-9.-]/g, ' ').trim().split(' ').filter(Boolean)
    
    if (normalRange.length >= 2) {
      const min = parseFloat(normalRange[0])
      const max = parseFloat(normalRange[1])
      if (numValue > max) return <TrendingUp className="w-4 h-4 text-red-600" />
      if (numValue < min) return <TrendingDown className="w-4 h-4 text-blue-600" />
    }
    
    return <CheckCircle className="w-4 h-4 text-green-600" />
  }

  const handleTestTypeChange = (testType: string) => {
    setLabData(prev => ({ ...prev, testType }))
    // Auto-populate common results for selected test type
    if (commonResults[testType as keyof typeof commonResults]) {
      setLabData(prev => ({
        ...prev,
        results: commonResults[testType as keyof typeof commonResults].map(result => ({
          name: result.name,
          value: "",
          unit: result.unit,
          normal: result.normal,
          status: "normal"
        }))
      }))
    }
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Breadcrumb */}
      <div className="bg-white/80 backdrop-blur-sm border-b">
        <div className="container mx-auto px-4 py-2">
          <Breadcrumb items={getBreadcrumbs('providerLabResult')} />
        </div>
      </div>

      {/* Header */}
      <div className="bg-white shadow-sm border-b">
        <div className="container mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <Link href="/dashboard/provider">
                <Button variant="ghost" size="sm">
                  <ArrowLeft className="w-4 h-4 mr-2" />
                  Back to Dashboard
                </Button>
              </Link>
              <div>
                <h1 className="text-2xl font-semibold">Enter Lab Results</h1>
                <p className="text-gray-600">Record laboratory test results for patients</p>
              </div>
            </div>
            <div className="flex items-center gap-2">
              <Button variant="outline" size="sm">
                <Upload className="w-4 h-4 mr-2" />
                Upload Report
              </Button>
              <Button onClick={handleSave} disabled={isLoading}>
                {isLoading ? (
                  <div className="flex items-center gap-2">
                    <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                    Saving...
                  </div>
                ) : (
                  <>
                    <Save className="w-4 h-4 mr-2" />
                    Save Results
                  </>
                )}
              </Button>
            </div>
          </div>
        </div>
      </div>

      <div className="container mx-auto px-4 py-6">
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
                  <Label className="text-sm font-medium">Patient Name</Label>
                  <p className="text-lg font-semibold">{patientData.name}</p>
                </div>
                <div>
                  <Label className="text-sm font-medium">Patient ID</Label>
                  <p className="text-sm text-gray-600">{patientData.id}</p>
                </div>
                <div>
                  <Label className="text-sm font-medium">Age</Label>
                  <p className="text-sm text-gray-600">{patientData.age} years</p>
                </div>
                <div>
                  <Label className="text-sm font-medium">Blood Type</Label>
                  <p className="text-sm text-gray-600">{patientData.bloodType}</p>
                </div>
              </CardContent>
            </Card>

            {/* Quick Stats */}
            <Card className="mt-4">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Activity className="w-5 h-5" />
                  Recent Results
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                <div className="flex items-center justify-between">
                  <span className="text-sm">CBC</span>
                  <Badge variant="default">Normal</Badge>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-sm">Lipid Panel</span>
                  <Badge variant="secondary">Elevated</Badge>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-sm">HbA1c</span>
                  <Badge variant="destructive">High</Badge>
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Lab Result Form */}
          <div className="lg:col-span-2">
            <Tabs defaultValue="basic" className="space-y-6">
              <TabsList className="grid w-full grid-cols-3">
                <TabsTrigger value="basic">Basic Info</TabsTrigger>
                <TabsTrigger value="results">Test Results</TabsTrigger>
                <TabsTrigger value="notes">Notes</TabsTrigger>
              </TabsList>

              <TabsContent value="basic" className="space-y-6">
                <Card>
                  <CardHeader>
                    <CardTitle>Test Information</CardTitle>
                    <CardDescription>Basic information about the laboratory test</CardDescription>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    <div className="grid md:grid-cols-2 gap-4">
                      <div>
                        <Label htmlFor="date">Test Date</Label>
                        <Input
                          id="date"
                          type="date"
                          value={labData.date}
                          onChange={(e) => setLabData(prev => ({ ...prev, date: e.target.value }))}
                        />
                      </div>
                      <div>
                        <Label htmlFor="status">Status</Label>
                        <Select value={labData.status} onValueChange={(value) => setLabData(prev => ({ ...prev, status: value }))}>
                          <SelectTrigger>
                            <SelectValue />
                          </SelectTrigger>
                          <SelectContent>
                            <SelectItem value="pending">Pending</SelectItem>
                            <SelectItem value="in-progress">In Progress</SelectItem>
                            <SelectItem value="completed">Completed</SelectItem>
                            <SelectItem value="cancelled">Cancelled</SelectItem>
                          </SelectContent>
                        </Select>
                      </div>
                    </div>
                    <div>
                      <Label htmlFor="testType">Test Type</Label>
                      <Select value={labData.testType} onValueChange={handleTestTypeChange}>
                        <SelectTrigger>
                          <SelectValue placeholder="Select test type" />
                        </SelectTrigger>
                        <SelectContent>
                          {testTypes.map((type) => (
                            <SelectItem key={type} value={type}>{type}</SelectItem>
                          ))}
                        </SelectContent>
                      </Select>
                    </div>
                    <div>
                      <Label htmlFor="labName">Laboratory</Label>
                      <Select value={labData.labName} onValueChange={(value) => setLabData(prev => ({ ...prev, labName: value }))}>
                        <SelectTrigger>
                          <SelectValue placeholder="Select laboratory" />
                        </SelectTrigger>
                        <SelectContent>
                          {labNames.map((lab) => (
                            <SelectItem key={lab} value={lab}>{lab}</SelectItem>
                          ))}
                        </SelectContent>
                      </Select>
                    </div>
                    <div>
                      <Label htmlFor="orderedBy">Ordered By</Label>
                      <Input
                        id="orderedBy"
                        value={labData.orderedBy}
                        onChange={(e) => setLabData(prev => ({ ...prev, orderedBy: e.target.value }))}
                      />
                    </div>
                  </CardContent>
                </Card>
              </TabsContent>

              <TabsContent value="results" className="space-y-6">
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center justify-between">
                      <span>Test Results</span>
                      <Button onClick={addResult} size="sm">
                        <Plus className="w-4 h-4 mr-2" />
                        Add Result
                      </Button>
                    </CardTitle>
                    <CardDescription>Enter individual test result values</CardDescription>
                  </CardHeader>
                  <CardContent>
                    {labData.results.length === 0 ? (
                      <div className="text-center py-8 text-gray-500">
                        No results added yet. Select a test type above or click "Add Result" to start.
                      </div>
                    ) : (
                      <div className="space-y-4">
                        {labData.results.map((result, index) => (
                          <div key={index} className="p-4 border rounded-lg space-y-4">
                            <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-4">
                              <div>
                                <Label>Test Name</Label>
                                <Input
                                  placeholder="e.g., Hemoglobin"
                                  value={result.name}
                                  onChange={(e) => updateResult(index, 'name', e.target.value)}
                                />
                              </div>
                              <div>
                                <Label>Value</Label>
                                <Input
                                  placeholder="e.g., 14.2"
                                  value={result.value}
                                  onChange={(e) => updateResult(index, 'value', e.target.value)}
                                />
                              </div>
                              <div>
                                <Label>Unit</Label>
                                <Input
                                  placeholder="e.g., g/dL"
                                  value={result.unit}
                                  onChange={(e) => updateResult(index, 'unit', e.target.value)}
                                />
                              </div>
                              <div>
                                <Label>Normal Range</Label>
                                <Input
                                  placeholder="e.g., 12.0-15.5"
                                  value={result.normal}
                                  onChange={(e) => updateResult(index, 'normal', e.target.value)}
                                />
                              </div>
                            </div>
                            <div className="flex items-center gap-4">
                              <div className="flex items-center gap-2">
                                <span className="text-sm font-medium">Status:</span>
                                <Select 
                                  value={result.status} 
                                  onValueChange={(value) => updateResult(index, 'status', value)}
                                >
                                  <SelectTrigger className="w-32">
                                    <SelectValue />
                                  </SelectTrigger>
                                  <SelectContent>
                                    <SelectItem value="normal">Normal</SelectItem>
                                    <SelectItem value="elevated">Elevated</SelectItem>
                                    <SelectItem value="high">High</SelectItem>
                                    <SelectItem value="low">Low</SelectItem>
                                  </SelectContent>
                                </Select>
                              </div>
                              <div className="flex items-center gap-2">
                                <span className="text-sm font-medium">Trend:</span>
                                {getTrendIcon(result.value, result.normal)}
                              </div>
                              <Badge variant={getStatusColor(result.status)}>
                                {result.status}
                              </Badge>
                            </div>
                          </div>
                        ))}
                      </div>
                    )}
                  </CardContent>
                </Card>

                {/* Results Summary */}
                {labData.results.length > 0 && (
                  <Card>
                    <CardHeader>
                      <CardTitle>Results Summary</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="grid md:grid-cols-3 gap-4">
                        <div className="text-center p-4 bg-green-50 rounded-lg">
                          <div className="text-2xl font-bold text-green-600">
                            {labData.results.filter(r => r.status === 'normal').length}
                          </div>
                          <div className="text-sm text-green-600">Normal</div>
                        </div>
                        <div className="text-center p-4 bg-yellow-50 rounded-lg">
                          <div className="text-2xl font-bold text-yellow-600">
                            {labData.results.filter(r => r.status === 'elevated').length}
                          </div>
                          <div className="text-sm text-yellow-600">Elevated</div>
                        </div>
                        <div className="text-center p-4 bg-red-50 rounded-lg">
                          <div className="text-2xl font-bold text-red-600">
                            {labData.results.filter(r => r.status === 'high' || r.status === 'low').length}
                          </div>
                          <div className="text-sm text-red-600">Abnormal</div>
                        </div>
                      </div>
                    </CardContent>
                  </Card>
                )}
              </TabsContent>

              <TabsContent value="notes" className="space-y-6">
                <Card>
                  <CardHeader>
                    <CardTitle>Clinical Notes</CardTitle>
                    <CardDescription>Additional clinical notes and interpretation</CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div>
                      <Label htmlFor="notes">Notes</Label>
                      <Textarea
                        id="notes"
                        placeholder="Clinical interpretation, recommendations, or additional notes..."
                        className="min-h-[200px]"
                        value={labData.notes}
                        onChange={(e) => setLabData(prev => ({ ...prev, notes: e.target.value }))}
                      />
                    </div>
                  </CardContent>
                </Card>

                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                      <AlertTriangle className="w-5 h-5" />
                      Critical Values Alert
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <Alert className="border-red-200 bg-red-50">
                      <AlertTriangle className="h-4 w-4 text-red-600" />
                      <AlertDescription className="text-red-800">
                        <strong>Important:</strong> If any results show critical values, ensure immediate 
                        notification to the ordering physician and document the communication.
                      </AlertDescription>
                    </Alert>
                  </CardContent>
                </Card>
              </TabsContent>
            </Tabs>
          </div>
        </div>
      </div>
    </div>
  )
} 