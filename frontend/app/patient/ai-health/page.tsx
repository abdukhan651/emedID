"use client"

import { useState } from "react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Input } from "@/components/ui/input"
import { Textarea } from "@/components/ui/textarea"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Alert, AlertDescription } from "@/components/ui/alert"
import { Progress } from "@/components/ui/progress"
import { Checkbox } from "@/components/ui/checkbox"
import { Label } from "@/components/ui/label"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import {
  Bot,
  Search,
  Heart,
  AlertTriangle,
  CheckCircle,
  Clock,
  Activity,
  Thermometer,
  Brain,
  Pill,
  Shield,
  TrendingUp,
  FileText,
  MessageSquare,
  ArrowLeft,
  Zap,
  Target,
  BarChart3,
} from "lucide-react"
import Link from "next/link"

export default function AIHealthPage() {
  const [currentStep, setCurrentStep] = useState(1)
  const [symptoms, setSymptoms] = useState("")
  const [selectedSymptoms, setSelectedSymptoms] = useState<string[]>([])
  const [analysisResult, setAnalysisResult] = useState<any>(null)
  const [isAnalyzing, setIsAnalyzing] = useState(false)
  const [activeTab, setActiveTab] = useState("symptom-checker")

  const commonSymptoms = [
    "Headache", "Fever", "Fatigue", "Cough", "Sore throat", "Nausea",
    "Dizziness", "Chest pain", "Shortness of breath", "Abdominal pain",
    "Joint pain", "Muscle weakness", "Rash", "Swelling", "Vision problems"
  ]

  const healthMetrics = [
    { name: "Blood Pressure", value: "120/80", status: "Normal", trend: "stable" },
    { name: "Heart Rate", value: "72 bpm", status: "Normal", trend: "stable" },
    { name: "Blood Sugar", value: "95 mg/dL", status: "Normal", trend: "improving" },
    { name: "Weight", value: "70 kg", status: "Healthy", trend: "stable" },
  ]

  const medicationInteractions = [
    {
      medication: "Lisinopril",
      interaction: "No significant interactions detected",
      severity: "None",
      recommendation: "Safe to continue"
    },
    {
      medication: "Amlodipine",
      interaction: "Monitor blood pressure when taking with NSAIDs",
      severity: "Low",
      recommendation: "Consult doctor if taking pain relievers"
    }
  ]

  const healthRecommendations = [
    {
      category: "Lifestyle",
      title: "Increase Physical Activity",
      description: "Aim for 150 minutes of moderate exercise per week",
      priority: "High",
      impact: "Improve cardiovascular health and blood pressure control"
    },
    {
      category: "Diet",
      title: "Reduce Sodium Intake",
      description: "Limit daily sodium to 2,300mg or less",
      priority: "Medium",
      impact: "Help control blood pressure"
    },
    {
      category: "Monitoring",
      title: "Regular Blood Pressure Checks",
      description: "Monitor BP at home weekly",
      priority: "High",
      impact: "Track treatment effectiveness"
    }
  ]

  const symptomHistory = [
    {
      date: "2024-01-15",
      symptoms: "Headache, fatigue",
      analysis: "Likely stress-related",
      severity: "Mild",
      resolved: true
    },
    {
      date: "2024-01-10",
      symptoms: "Chest pain",
      analysis: "Referred for cardiology evaluation",
      severity: "Moderate",
      resolved: false
    }
  ]

  const handleSymptomToggle = (symptom: string) => {
    setSelectedSymptoms(prev => 
      prev.includes(symptom) 
        ? prev.filter(s => s !== symptom)
        : [...prev, symptom]
    )
  }

  const handleAnalyzeSymptoms = async () => {
    setIsAnalyzing(true)
    
    // Simulate AI analysis
    setTimeout(() => {
      setAnalysisResult({
        possibleConditions: [
          { condition: "Tension Headache", probability: 75, severity: "Mild" },
          { condition: "Stress-related symptoms", probability: 60, severity: "Mild" },
          { condition: "Dehydration", probability: 40, severity: "Mild" }
        ],
        recommendations: [
          "Rest in a quiet, dark room",
          "Stay hydrated with water",
          "Practice stress management techniques",
          "Consider over-the-counter pain relievers"
        ],
        urgency: "Low",
        shouldSeeDoctor: false,
        followUp: "Monitor symptoms for 24-48 hours"
      })
      setIsAnalyzing(false)
      setCurrentStep(2)
    }, 3000)
  }

  const getUrgencyColor = (urgency: string) => {
    switch (urgency) {
      case "High": return "destructive"
      case "Medium": return "secondary"
      case "Low": return "default"
      default: return "outline"
    }
  }

  return (
    <div className="min-h-screen bg-gray-50">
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
                <h1 className="text-2xl font-semibold">AI Health Assistant</h1>
                <p className="text-gray-600">Get personalized health insights and recommendations</p>
              </div>
            </div>
            <div className="flex items-center gap-2">
              <Badge variant="outline" className="flex items-center gap-1">
                <Bot className="w-3 h-3" />
                AI Powered
              </Badge>
            </div>
          </div>
        </div>
      </div>

      <div className="container mx-auto px-4 py-6">
        <Tabs defaultValue="symptom-checker" className="space-y-6">
          <TabsList className="grid w-full grid-cols-5">
            <TabsTrigger value="symptom-checker">Symptom Checker</TabsTrigger>
            <TabsTrigger value="health-assessment">Health Assessment</TabsTrigger>
            <TabsTrigger value="medication-checker">Medication Checker</TabsTrigger>
            <TabsTrigger value="recommendations">Recommendations</TabsTrigger>
            <TabsTrigger value="history">History</TabsTrigger>
          </TabsList>

          <TabsContent value="symptom-checker" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Bot className="w-5 h-5" />
                  Symptom Checker
                </CardTitle>
                <CardDescription>
                  Describe your symptoms for AI-powered health insights and recommendations
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-6">
                {currentStep === 1 && (
                  <>
                    <div>
                      <Label htmlFor="symptoms" className="text-base font-medium">
                        Describe your symptoms in detail
                      </Label>
                      <Textarea
                        id="symptoms"
                        placeholder="e.g., I've been experiencing a dull headache for the past 2 days, along with fatigue and mild nausea..."
                        value={symptoms}
                        onChange={(e) => setSymptoms(e.target.value)}
                        className="mt-2 min-h-[100px]"
                      />
                    </div>

                    <div>
                      <Label className="text-base font-medium mb-3 block">
                        Select common symptoms (optional)
                      </Label>
                      <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
                        {commonSymptoms.map((symptom) => (
                          <div key={symptom} className="flex items-center space-x-2">
                            <Checkbox
                              id={symptom}
                              checked={selectedSymptoms.includes(symptom)}
                              onCheckedChange={() => handleSymptomToggle(symptom)}
                            />
                            <Label htmlFor={symptom} className="text-sm cursor-pointer">
                              {symptom}
                            </Label>
                          </div>
                        ))}
                      </div>
                    </div>

                    <div className="flex gap-3">
                      <Button 
                        onClick={handleAnalyzeSymptoms}
                        disabled={!symptoms.trim() && selectedSymptoms.length === 0}
                        className="flex-1"
                      >
                        {isAnalyzing ? (
                          <>
                            <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin mr-2"></div>
                            Analyzing...
                          </>
                        ) : (
                          <>
                            <Bot className="w-4 h-4 mr-2" />
                            Analyze Symptoms
                          </>
                        )}
                      </Button>
                    </div>
                  </>
                )}

                {currentStep === 2 && analysisResult && (
                  <div className="space-y-6">
                    <Alert className="border-blue-200 bg-blue-50">
                      <Bot className="h-4 w-4" />
                      <AlertDescription>
                        <strong>AI Analysis Complete:</strong> Based on your symptoms, here are the possible conditions and recommendations.
                      </AlertDescription>
                    </Alert>

                    <div className="grid md:grid-cols-2 gap-6">
                      <Card>
                        <CardHeader>
                          <CardTitle className="flex items-center gap-2">
                            <Activity className="w-5 h-5" />
                            Possible Conditions
                          </CardTitle>
                        </CardHeader>
                        <CardContent>
                          <div className="space-y-3">
                            {analysisResult.possibleConditions.map((condition: any, index: number) => (
                              <div key={index} className="p-3 border rounded-lg">
                                <div className="flex items-center justify-between mb-2">
                                  <h4 className="font-medium">{condition.condition}</h4>
                                  <Badge variant={condition.severity === "Mild" ? "default" : "secondary"}>
                                    {condition.severity}
                                  </Badge>
                                </div>
                                <div className="flex items-center gap-2">
                                  <Progress value={condition.probability} className="flex-1 h-2" />
                                  <span className="text-sm text-gray-600">{condition.probability}%</span>
                                </div>
                              </div>
                            ))}
                          </div>
                        </CardContent>
                      </Card>

                      <Card>
                        <CardHeader>
                          <CardTitle className="flex items-center gap-2">
                            <CheckCircle className="w-5 h-5" />
                            Recommendations
                          </CardTitle>
                        </CardHeader>
                        <CardContent>
                          <div className="space-y-3">
                            {analysisResult.recommendations.map((rec: string, index: number) => (
                              <div key={index} className="flex items-start gap-2">
                                <CheckCircle className="w-4 h-4 text-green-600 mt-0.5" />
                                <span className="text-sm">{rec}</span>
                              </div>
                            ))}
                          </div>
                        </CardContent>
                      </Card>
                    </div>

                    <Card>
                      <CardHeader>
                        <CardTitle className="flex items-center gap-2">
                          <AlertTriangle className="w-5 h-5" />
                          Urgency Assessment
                        </CardTitle>
                      </CardHeader>
                      <CardContent>
                        <div className="flex items-center justify-between">
                          <div>
                            <h4 className="font-medium">Urgency Level</h4>
                            <p className="text-sm text-gray-600">
                              {analysisResult.urgency === "Low" 
                                ? "No immediate medical attention required"
                                : "Consider seeking medical attention"
                              }
                            </p>
                          </div>
                          <Badge variant={getUrgencyColor(analysisResult.urgency)}>
                            {analysisResult.urgency} Urgency
                          </Badge>
                        </div>
                        <div className="mt-4 p-3 bg-yellow-50 border border-yellow-200 rounded-lg">
                          <p className="text-sm text-yellow-800">
                            <strong>Follow-up:</strong> {analysisResult.followUp}
                          </p>
                        </div>
                      </CardContent>
                    </Card>

                    <div className="flex gap-3">
                      <Button variant="outline" onClick={() => setCurrentStep(1)}>
                        Start New Analysis
                      </Button>
                      <Button>
                        <FileText className="w-4 h-4 mr-2" />
                        Save to Records
                      </Button>
                    </div>
                  </div>
                )}
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="health-assessment" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <BarChart3 className="w-5 h-5" />
                  Health Risk Assessment
                </CardTitle>
                <CardDescription>
                  AI-powered analysis of your health metrics and risk factors
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="grid md:grid-cols-2 gap-6">
                  <div className="space-y-4">
                    <h3 className="font-semibold">Current Health Metrics</h3>
                    {healthMetrics.map((metric, index) => (
                      <div key={index} className="p-3 border rounded-lg">
                        <div className="flex items-center justify-between mb-2">
                          <span className="font-medium">{metric.name}</span>
                          <Badge variant="outline">{metric.status}</Badge>
                        </div>
                        <div className="text-2xl font-bold text-blue-600">{metric.value}</div>
                        <div className="flex items-center gap-1 text-sm text-gray-600">
                          <TrendingUp className="w-3 h-3" />
                          {metric.trend}
                        </div>
                      </div>
                    ))}
                  </div>

                  <div className="space-y-4">
                    <h3 className="font-semibold">Risk Assessment</h3>
                    <div className="space-y-3">
                      <div className="p-3 border rounded-lg">
                        <div className="flex items-center justify-between mb-2">
                          <span className="font-medium">Cardiovascular Risk</span>
                          <Badge variant="default">Low</Badge>
                        </div>
                        <Progress value={25} className="h-2" />
                        <p className="text-sm text-gray-600 mt-1">Based on blood pressure and heart rate</p>
                      </div>
                      <div className="p-3 border rounded-lg">
                        <div className="flex items-center justify-between mb-2">
                          <span className="font-medium">Diabetes Risk</span>
                          <Badge variant="secondary">Moderate</Badge>
                        </div>
                        <Progress value={45} className="h-2" />
                        <p className="text-sm text-gray-600 mt-1">Monitor blood sugar levels regularly</p>
                      </div>
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="medication-checker" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Pill className="w-5 h-5" />
                  Medication Interaction Checker
                </CardTitle>
                <CardDescription>
                  Check for potential interactions between your medications
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {medicationInteractions.map((interaction, index) => (
                    <div key={index} className="p-4 border rounded-lg">
                      <div className="flex items-start justify-between mb-2">
                        <h4 className="font-semibold">{interaction.medication}</h4>
                        <Badge variant={interaction.severity === "None" ? "default" : "secondary"}>
                          {interaction.severity} Risk
                        </Badge>
                      </div>
                      <p className="text-sm text-gray-600 mb-2">{interaction.interaction}</p>
                      <p className="text-sm font-medium text-green-700">{interaction.recommendation}</p>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="recommendations" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Target className="w-5 h-5" />
                  Personalized Health Recommendations
                </CardTitle>
                <CardDescription>
                  AI-generated recommendations based on your health profile
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {healthRecommendations.map((rec, index) => (
                    <div key={index} className="p-4 border rounded-lg">
                      <div className="flex items-start justify-between mb-2">
                        <div>
                          <h4 className="font-semibold">{rec.title}</h4>
                          <Badge variant="outline" className="mt-1">{rec.category}</Badge>
                        </div>
                        <Badge variant={rec.priority === "High" ? "destructive" : "secondary"}>
                          {rec.priority} Priority
                        </Badge>
                      </div>
                      <p className="text-sm text-gray-600 mb-2">{rec.description}</p>
                      <p className="text-sm font-medium text-blue-700">Impact: {rec.impact}</p>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="history" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Clock className="w-5 h-5" />
                  Symptom Analysis History
                </CardTitle>
                <CardDescription>
                  Track your previous symptom analyses and outcomes
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {symptomHistory.map((entry, index) => (
                    <div key={index} className="p-4 border rounded-lg">
                      <div className="flex items-start justify-between mb-2">
                        <div>
                          <h4 className="font-semibold">{entry.symptoms}</h4>
                          <p className="text-sm text-gray-600">{entry.date}</p>
                        </div>
                        <div className="flex items-center gap-2">
                          <Badge variant={entry.severity === "Mild" ? "default" : "secondary"}>
                            {entry.severity}
                          </Badge>
                          {entry.resolved && (
                            <Badge variant="outline" className="text-green-700">
                              Resolved
                            </Badge>
                          )}
                        </div>
                      </div>
                      <p className="text-sm text-gray-700 mb-2">{entry.analysis}</p>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </div>
    </div>
  )
} 