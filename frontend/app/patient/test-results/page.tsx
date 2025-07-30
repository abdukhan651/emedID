"use client"

import { useState } from "react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Input } from "@/components/ui/input"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Alert, AlertDescription } from "@/components/ui/alert"
import { Progress } from "@/components/ui/progress"
import { Breadcrumb } from "@/components/ui/breadcrumb"
import {
  FileText,
  Download,
  Search,
  Filter,
  Calendar,
  Activity,
  TrendingUp,
  TrendingDown,
  Minus,
  AlertTriangle,
  CheckCircle,
  Eye,
  Share,
  ArrowLeft,
  TestTube,
  Heart,
  Brain,
  Bone,
  Eye as EyeIcon,
  X,
} from "lucide-react"
import Link from "next/link"
import { getBreadcrumbs } from "@/lib/breadcrumbs"

export default function TestResultsPage() {
  const [searchQuery, setSearchQuery] = useState("")
  const [selectedCategory, setSelectedCategory] = useState("all")

  const testResults = [
    {
      id: 1,
      date: "2024-01-15",
      type: "Blood Test",
      category: "laboratory",
      title: "Complete Blood Count (CBC)",
      doctor: "Dr. Sarah Johnson",
      lab: "City General Hospital Lab",
      status: "completed",
      results: {
        hemoglobin: { value: "14.2", unit: "g/dL", normal: "12.0-15.5", status: "normal" },
        whiteBloodCells: { value: "6,800", unit: "/μL", normal: "4,500-11,000", status: "normal" },
        platelets: { value: "280,000", unit: "/μL", normal: "150,000-450,000", status: "normal" },
        redBloodCells: { value: "4.8", unit: "M/μL", normal: "4.0-5.2", status: "normal" },
      },
      notes: "All values within normal range. No abnormalities detected.",
      trend: "stable",
    },
    {
      id: 2,
      date: "2024-01-10",
      type: "Blood Test",
      category: "laboratory",
      title: "Lipid Panel",
      doctor: "Dr. Michael Chen",
      lab: "Community Health Center Lab",
      status: "completed",
      results: {
        totalCholesterol: { value: "185", unit: "mg/dL", normal: "<200", status: "normal" },
        hdl: { value: "55", unit: "mg/dL", normal: ">40", status: "normal" },
        ldl: { value: "110", unit: "mg/dL", normal: "<100", status: "elevated" },
        triglycerides: { value: "120", unit: "mg/dL", normal: "<150", status: "normal" },
      },
      notes: "LDL cholesterol slightly elevated. Consider dietary modifications.",
      trend: "improving",
    },
    {
      id: 3,
      date: "2024-01-05",
      type: "Imaging",
      category: "imaging",
      title: "Chest X-Ray",
      doctor: "Dr. Emily Davis",
      lab: "Radiology Department",
      status: "completed",
      results: {
        impression: { value: "Normal cardiac silhouette and clear lung fields", status: "normal" },
        findings: { value: "No evidence of pneumonia, pleural effusion, or cardiomegaly", status: "normal" },
      },
      notes: "Normal chest X-ray. No acute cardiopulmonary disease.",
      trend: "stable",
    },
    {
      id: 4,
      date: "2023-12-20",
      type: "Blood Test",
      category: "laboratory",
      title: "HbA1c Test",
      doctor: "Dr. Michael Chen",
      lab: "Community Health Center Lab",
      status: "completed",
      results: {
        hba1c: { value: "6.2", unit: "%", normal: "<5.7", status: "elevated" },
      },
      notes: "HbA1c indicates prediabetes. Monitor blood sugar levels closely.",
      trend: "improving",
    },
  ]

  const categories = [
    { id: "all", name: "All Tests", icon: FileText },
    { id: "laboratory", name: "Laboratory", icon: TestTube },
    { id: "imaging", name: "Imaging", icon: EyeIcon },
    { id: "cardiac", name: "Cardiac", icon: Heart },
    { id: "neurological", name: "Neurological", icon: Brain },
  ]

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

  const getTrendIcon = (trend: string) => {
    switch (trend) {
      case "improving":
        return <TrendingDown className="w-4 h-4 text-green-600" />
      case "worsening":
        return <TrendingUp className="w-4 h-4 text-red-600" />
      case "stable":
        return <Minus className="w-4 h-4 text-gray-600" />
      default:
        return <Minus className="w-4 h-4 text-gray-600" />
    }
  }

  const getCategoryIcon = (category: string) => {
    switch (category) {
      case "laboratory":
        return <TestTube className="w-5 h-5" />
      case "imaging":
        return <EyeIcon className="w-5 h-5" />
      case "cardiac":
        return <Heart className="w-5 h-5" />
      case "neurological":
        return <Brain className="w-5 h-5" />
      default:
        return <FileText className="w-5 h-5" />
    }
  }

  const filteredResults = testResults.filter(result => {
    const matchesSearch = result.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
                         result.doctor.toLowerCase().includes(searchQuery.toLowerCase())
    const matchesCategory = selectedCategory === "all" || result.category === selectedCategory
    return matchesSearch && matchesCategory
  })

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Breadcrumb */}
      <div className="bg-white/80 backdrop-blur-sm border-b">
        <div className="container mx-auto px-4 py-2">
          <Breadcrumb items={getBreadcrumbs('patientTestResults')} />
        </div>
      </div>

      {/* Header */}
      <div className="bg-white shadow-sm border-b">
        <div className="container mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <Link href="/patient/dashboard">
                <Button variant="ghost" size="sm">
                  <ArrowLeft className="w-4 h-4 mr-2" />
                  Back to Dashboard
                </Button>
              </Link>
              <div>
                <h1 className="text-2xl font-semibold">Test Results</h1>
                <p className="text-gray-600">View your laboratory and diagnostic test results</p>
              </div>
            </div>
            <div className="flex items-center gap-2">
              <Button variant="outline" size="sm">
                <Share className="w-4 h-4 mr-2" />
                Share Results
              </Button>
              <Button variant="outline" size="sm">
                <Download className="w-4 h-4 mr-2" />
                Export PDF
              </Button>
            </div>
          </div>
        </div>
      </div>

      <div className="container mx-auto px-4 py-6">
        <Tabs defaultValue="all" className="space-y-6">
          <TabsList className="grid w-full grid-cols-5">
            {categories.map((category) => (
              <TabsTrigger key={category.id} value={category.id} className="flex items-center gap-2">
                <category.icon className="w-4 h-4" />
                {category.name}
              </TabsTrigger>
            ))}
          </TabsList>

          <TabsContent value="all" className="space-y-6">
            {/* Search and Filter */}
            <div className="flex items-center gap-4">
              <div className="relative flex-1">
                <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-4 h-4" />
                <Input
                  placeholder="Search test results..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  className="pl-10"
                />
              </div>
              <Button variant="outline" size="sm">
                <Filter className="w-4 h-4 mr-2" />
                Filter
              </Button>
            </div>

            {/* Test Results List */}
            <div className="space-y-4">
              {filteredResults.map((result) => (
                <Card key={result.id} className="hover:shadow-md transition-shadow">
                  <CardContent className="p-6">
                    <div className="flex items-start justify-between mb-4">
                      <div className="flex items-start gap-4">
                        <div className="w-12 h-12 bg-blue-100 rounded-full flex items-center justify-center">
                          {getCategoryIcon(result.category)}
                        </div>
                        <div>
                          <h3 className="font-semibold text-lg">{result.title}</h3>
                          <p className="text-gray-600">
                            {result.doctor} • {result.lab}
                          </p>
                          <div className="flex items-center gap-2 mt-1 text-sm text-gray-500">
                            <Calendar className="w-4 h-4" />
                            {result.date}
                            {getTrendIcon(result.trend)}
                            <span className="capitalize">{result.trend}</span>
                          </div>
                        </div>
                      </div>
                      <div className="flex items-center gap-2">
                        <Badge variant="outline">{result.status}</Badge>
                        <Button variant="ghost" size="sm">
                          <Eye className="w-4 h-4" />
                        </Button>
                      </div>
                    </div>

                    {/* Results Summary */}
                    <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4 mb-4">
                      {Object.entries(result.results).map(([key, value]) => (
                        <div key={key} className="p-3 border rounded-lg">
                          <div className="flex items-center justify-between mb-1">
                            <span className="font-medium text-sm capitalize">
                              {key.replace(/([A-Z])/g, " $1").trim()}
                            </span>
                            <Badge variant={getStatusColor(value.status)} className="text-xs">
                              {value.status}
                            </Badge>
                          </div>
                          <div className="text-lg font-bold text-blue-600">
                            {value.value} {value.unit}
                          </div>
                          <div className="text-xs text-gray-500">
                            Normal: {value.normal}
                          </div>
                        </div>
                      ))}
                    </div>

                    {/* Notes */}
                    <div className="p-3 bg-gray-50 rounded-lg mb-4">
                      <h4 className="font-medium text-sm mb-1">Notes</h4>
                      <p className="text-sm text-gray-700">{result.notes}</p>
                    </div>

                    {/* Actions */}
                    <div className="flex items-center gap-2 pt-4 border-t">
                      <Button size="sm" variant="outline">
                        <Download className="w-3 h-3 mr-1" />
                        Download
                      </Button>
                      <Button size="sm" variant="outline">
                        <Share className="w-3 h-3 mr-1" />
                        Share
                      </Button>
                      <Button size="sm" variant="outline">
                        <Eye className="w-3 h-3 mr-1" />
                        View Details
                      </Button>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>

            {/* No Results */}
            {filteredResults.length === 0 && (
              <Card>
                <CardContent className="p-8 text-center">
                  <FileText className="w-16 h-16 text-gray-400 mx-auto mb-4" />
                  <h3 className="text-lg font-semibold mb-2">No test results found</h3>
                  <p className="text-gray-600 mb-4">
                    {searchQuery ? "Try adjusting your search terms" : "You don't have any test results yet"}
                  </p>
                  <Button variant="outline">
                    <Calendar className="w-4 h-4 mr-2" />
                    Schedule a Test
                  </Button>
                </CardContent>
              </Card>
            )}
          </TabsContent>

          {/* Individual Category Tabs */}
          {categories.slice(1).map((category) => (
            <TabsContent key={category.id} value={category.id} className="space-y-6">
              <div className="flex items-center gap-4">
                <div className="relative flex-1">
                  <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-4 h-4" />
                  <Input
                    placeholder={`Search ${category.name.toLowerCase()} results...`}
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                    className="pl-10"
                  />
                </div>
                <Button variant="outline" size="sm">
                  <Filter className="w-4 h-4 mr-2" />
                  Filter
                </Button>
              </div>

              <div className="space-y-4">
                {filteredResults
                  .filter(result => result.category === category.id)
                  .map((result) => (
                    <Card key={result.id} className="hover:shadow-md transition-shadow">
                      <CardContent className="p-6">
                        <div className="flex items-start justify-between mb-4">
                          <div className="flex items-start gap-4">
                            <div className="w-12 h-12 bg-blue-100 rounded-full flex items-center justify-center">
                              {getCategoryIcon(result.category)}
                            </div>
                            <div>
                              <h3 className="font-semibold text-lg">{result.title}</h3>
                              <p className="text-gray-600">
                                {result.doctor} • {result.lab}
                              </p>
                              <div className="flex items-center gap-2 mt-1 text-sm text-gray-500">
                                <Calendar className="w-4 h-4" />
                                {result.date}
                                {getTrendIcon(result.trend)}
                                <span className="capitalize">{result.trend}</span>
                              </div>
                            </div>
                          </div>
                          <div className="flex items-center gap-2">
                            <Badge variant="outline">{result.status}</Badge>
                            <Button variant="ghost" size="sm">
                              <Eye className="w-4 h-4" />
                            </Button>
                          </div>
                        </div>

                        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4 mb-4">
                          {Object.entries(result.results).map(([key, value]) => (
                            <div key={key} className="p-3 border rounded-lg">
                              <div className="flex items-center justify-between mb-1">
                                <span className="font-medium text-sm capitalize">
                                  {key.replace(/([A-Z])/g, " $1").trim()}
                                </span>
                                <Badge variant={getStatusColor(value.status)} className="text-xs">
                                  {value.status}
                                </Badge>
                              </div>
                              <div className="text-lg font-bold text-blue-600">
                                {value.value} {value.unit}
                              </div>
                              <div className="text-xs text-gray-500">
                                Normal: {value.normal}
                              </div>
                            </div>
                          ))}
                        </div>

                        <div className="p-3 bg-gray-50 rounded-lg mb-4">
                          <h4 className="font-medium text-sm mb-1">Notes</h4>
                          <p className="text-sm text-gray-700">{result.notes}</p>
                        </div>

                        <div className="flex items-center gap-2 pt-4 border-t">
                          <Button size="sm" variant="outline">
                            <Download className="w-3 h-3 mr-1" />
                            Download
                          </Button>
                          <Button size="sm" variant="outline">
                            <Share className="w-3 h-3 mr-1" />
                            Share
                          </Button>
                          <Button size="sm" variant="outline">
                            <Eye className="w-3 h-3 mr-1" />
                            View Details
                          </Button>
                        </div>
                      </CardContent>
                    </Card>
                  ))}
              </div>
            </TabsContent>
          ))}
        </Tabs>
      </div>
    </div>
  )
} 