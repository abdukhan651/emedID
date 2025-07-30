"use client"

import { useState } from "react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Textarea } from "@/components/ui/textarea"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Badge } from "@/components/ui/badge"
import { Calendar } from "@/components/ui/calendar"
import { Checkbox } from "@/components/ui/checkbox"
import { RadioGroup, RadioGroupItem } from "@/components/ui/radio-group"
import { Clock, MapPin, Video, Search, Star, CheckCircle } from "lucide-react"
import { format } from "date-fns"
import { Breadcrumb } from "@/components/ui/breadcrumb"
import { getBreadcrumbs } from "@/lib/breadcrumbs"

export default function BookAppointmentPage() {
  const [selectedDate, setSelectedDate] = useState<Date>()
  const [selectedDoctor, setSelectedDoctor] = useState<any>(null)
  const [selectedTime, setSelectedTime] = useState("")
  const [appointmentType, setAppointmentType] = useState("")
  const [isVirtual, setIsVirtual] = useState(false)
  const [step, setStep] = useState(1)

  const specialties = [
    "General Practice",
    "Cardiology",
    "Dermatology",
    "Orthopedics",
    "Neurology",
    "Pediatrics",
    "Gynecology",
    "Psychiatry",
    "Ophthalmology",
    "ENT",
  ]

  const doctors = [
    {
      id: 1,
      name: "Dr. Sarah Johnson",
      specialty: "Cardiology",
      rating: 4.9,
      reviews: 127,
      experience: "15 years",
      location: "City General Hospital",
      nextAvailable: "Tomorrow",
      virtualAvailable: true,
      languages: ["English", "Amharic"],
      education: "MD, Harvard Medical School",
      image: "/placeholder.svg?height=80&width=80",
    },
    {
      id: 2,
      name: "Dr. Michael Chen",
      specialty: "General Practice",
      rating: 4.8,
      reviews: 89,
      experience: "12 years",
      location: "Community Health Center",
      nextAvailable: "Today",
      virtualAvailable: true,
      languages: ["English", "Oromo"],
      education: "MD, Johns Hopkins University",
      image: "/placeholder.svg?height=80&width=80",
    },
    {
      id: 3,
      name: "Dr. Emily Rodriguez",
      specialty: "Dermatology",
      rating: 4.7,
      reviews: 156,
      experience: "10 years",
      location: "Skin Care Clinic",
      nextAvailable: "In 2 days",
      virtualAvailable: true,
      languages: ["English", "Spanish"],
      education: "MD, Stanford University",
      image: "/placeholder.svg?height=80&width=80",
    },
  ]

  const timeSlots = [
    "9:00 AM",
    "9:30 AM",
    "10:00 AM",
    "10:30 AM",
    "11:00 AM",
    "11:30 AM",
    "2:00 PM",
    "2:30 PM",
    "3:00 PM",
    "3:30 PM",
    "4:00 PM",
    "4:30 PM",
  ]

  const appointmentTypes = [
    { value: "consultation", label: "New Patient Consultation", duration: "45 min" },
    { value: "followup", label: "Follow-up Visit", duration: "30 min" },
    { value: "checkup", label: "Routine Checkup", duration: "30 min" },
    { value: "urgent", label: "Urgent Care", duration: "20 min" },
    { value: "screening", label: "Health Screening", duration: "60 min" },
  ]

  const handleBookAppointment = () => {
    // Simulate booking process
    alert("Appointment booked successfully! You will receive a confirmation email shortly.")
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Breadcrumb */}
      <div className="bg-white/80 backdrop-blur-sm border-b">
        <div className="container mx-auto px-4 py-2">
          <Breadcrumb items={getBreadcrumbs('patientBookAppointment')} />
        </div>
      </div>

      {/* Header */}
      <div className="bg-white shadow-sm border-b">
        <div className="container mx-auto px-4 py-4">
          <div>
            <h1 className="text-2xl font-semibold">Book an Appointment</h1>
            <p className="text-gray-600">Schedule your healthcare visit</p>
          </div>
        </div>
      </div>

      <div className="container mx-auto px-4 py-6">
        {/* Progress Steps */}
        <div className="mb-8">
          <div className="flex items-center justify-center space-x-8">
            {[1, 2, 3, 4].map((stepNumber) => (
              <div key={stepNumber} className="flex items-center">
                <div
                  className={`w-8 h-8 rounded-full flex items-center justify-center ${
                    step >= stepNumber ? "bg-blue-600 text-white" : "bg-gray-200 text-gray-600"
                  }`}
                >
                  {step > stepNumber ? <CheckCircle className="w-4 h-4" /> : stepNumber}
                </div>
                <span className="ml-2 text-sm font-medium">
                  {stepNumber === 1 && "Select Specialty"}
                  {stepNumber === 2 && "Choose Doctor"}
                  {stepNumber === 3 && "Pick Date & Time"}
                  {stepNumber === 4 && "Confirm Details"}
                </span>
                {stepNumber < 4 && <div className="w-16 h-0.5 bg-gray-200 ml-4" />}
              </div>
            ))}
          </div>
        </div>

        {/* Step 1: Select Specialty */}
        {step === 1 && (
          <Card>
            <CardHeader>
              <CardTitle>Select Medical Specialty</CardTitle>
              <CardDescription>Choose the type of healthcare service you need</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
                {specialties.map((specialty) => (
                  <div
                    key={specialty}
                    className="p-4 border rounded-lg hover:shadow-md cursor-pointer transition-shadow"
                    onClick={() => setStep(2)}
                  >
                    <h3 className="font-medium">{specialty}</h3>
                    <p className="text-sm text-gray-600 mt-1">Available doctors and appointments</p>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        )}

        {/* Step 2: Choose Doctor */}
        {step === 2 && (
          <div className="space-y-6">
            <div className="flex items-center gap-4">
              <div className="relative flex-1">
                <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-4 h-4" />
                <Input placeholder="Search doctors by name or specialty..." className="pl-10" />
              </div>
              <Select>
                <SelectTrigger className="w-48">
                  <SelectValue placeholder="Filter by location" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">All Locations</SelectItem>
                  <SelectItem value="hospital">City General Hospital</SelectItem>
                  <SelectItem value="clinic">Community Health Center</SelectItem>
                </SelectContent>
              </Select>
            </div>

            <div className="space-y-4">
              {doctors.map((doctor) => (
                <Card
                  key={doctor.id}
                  className={`cursor-pointer transition-all ${
                    selectedDoctor?.id === doctor.id ? "ring-2 ring-blue-500" : "hover:shadow-md"
                  }`}
                  onClick={() => setSelectedDoctor(doctor)}
                >
                  <CardContent className="p-6">
                    <div className="flex items-start gap-4">
                      <img
                        src={doctor.image || "/placeholder.svg"}
                        alt={doctor.name}
                        className="w-20 h-20 rounded-full object-cover"
                      />
                      <div className="flex-1">
                        <div className="flex items-start justify-between">
                          <div>
                            <h3 className="font-semibold text-lg">{doctor.name}</h3>
                            <p className="text-gray-600">{doctor.specialty}</p>
                            <p className="text-sm text-gray-500">{doctor.education}</p>
                          </div>
                          <div className="text-right">
                            <div className="flex items-center gap-1">
                              <Star className="w-4 h-4 fill-yellow-400 text-yellow-400" />
                              <span className="font-medium">{doctor.rating}</span>
                              <span className="text-gray-500">({doctor.reviews})</span>
                            </div>
                            <p className="text-sm text-gray-500">{doctor.experience} experience</p>
                          </div>
                        </div>

                        <div className="mt-3 space-y-2">
                          <div className="flex items-center gap-4 text-sm">
                            <span className="flex items-center gap-1">
                              <MapPin className="w-4 h-4" />
                              {doctor.location}
                            </span>
                            <span className="flex items-center gap-1">
                              <Clock className="w-4 h-4" />
                              Next available: {doctor.nextAvailable}
                            </span>
                          </div>
                          <div className="flex items-center gap-2">
                            <span className="text-sm text-gray-600">Languages:</span>
                            {doctor.languages.map((lang) => (
                              <Badge key={lang} variant="outline" className="text-xs">
                                {lang}
                              </Badge>
                            ))}
                            {doctor.virtualAvailable && (
                              <Badge variant="outline" className="text-xs">
                                <Video className="w-3 h-3 mr-1" />
                                Virtual Available
                              </Badge>
                            )}
                          </div>
                        </div>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>

            <div className="flex justify-between">
              <Button variant="outline" onClick={() => setStep(1)}>
                Back
              </Button>
              <Button onClick={() => setStep(3)} disabled={!selectedDoctor}>
                Continue
              </Button>
            </div>
          </div>
        )}

        {/* Step 3: Pick Date & Time */}
        {step === 3 && (
          <div className="grid md:grid-cols-2 gap-6">
            <Card>
              <CardHeader>
                <CardTitle>Select Date</CardTitle>
                <CardDescription>Choose your preferred appointment date</CardDescription>
              </CardHeader>
              <CardContent>
                <Calendar
                  mode="single"
                  selected={selectedDate}
                  onSelect={setSelectedDate}
                  className="rounded-md border"
                  disabled={(date) => date < new Date()}
                />
              </CardContent>
            </Card>

            <div className="space-y-6">
              <Card>
                <CardHeader>
                  <CardTitle>Appointment Type</CardTitle>
                  <CardDescription>Select the type of visit</CardDescription>
                </CardHeader>
                <CardContent>
                  <RadioGroup value={appointmentType} onValueChange={setAppointmentType}>
                    {appointmentTypes.map((type) => (
                      <div key={type.value} className="flex items-center space-x-2">
                        <RadioGroupItem value={type.value} id={type.value} />
                        <Label htmlFor={type.value} className="flex-1 cursor-pointer">
                          <div className="flex justify-between">
                            <span>{type.label}</span>
                            <span className="text-gray-500">{type.duration}</span>
                          </div>
                        </Label>
                      </div>
                    ))}
                  </RadioGroup>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle>Visit Format</CardTitle>
                  <CardDescription>Choose between in-person or virtual consultation</CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    <div className="flex items-center space-x-2">
                      <Checkbox
                        id="virtual"
                        checked={isVirtual}
                        onCheckedChange={(checked) => setIsVirtual(checked as boolean)}
                      />
                      <Label htmlFor="virtual" className="flex items-center gap-2">
                        <Video className="w-4 h-4" />
                        Virtual Consultation
                      </Label>
                    </div>
                    {isVirtual && (
                      <div className="p-3 bg-blue-50 border border-blue-200 rounded-lg">
                        <p className="text-sm text-blue-700">
                          You'll receive a video call link via email 15 minutes before your appointment.
                        </p>
                      </div>
                    )}
                  </div>
                </CardContent>
              </Card>

              {selectedDate && (
                <Card>
                  <CardHeader>
                    <CardTitle>Available Times</CardTitle>
                    <CardDescription>{format(selectedDate, "EEEE, MMMM d, yyyy")}</CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div className="grid grid-cols-3 gap-2">
                      {timeSlots.map((time) => (
                        <Button
                          key={time}
                          variant={selectedTime === time ? "default" : "outline"}
                          size="sm"
                          onClick={() => setSelectedTime(time)}
                        >
                          {time}
                        </Button>
                      ))}
                    </div>
                  </CardContent>
                </Card>
              )}
            </div>

            <div className="md:col-span-2 flex justify-between">
              <Button variant="outline" onClick={() => setStep(2)}>
                Back
              </Button>
              <Button onClick={() => setStep(4)} disabled={!selectedDate || !selectedTime || !appointmentType}>
                Continue
              </Button>
            </div>
          </div>
        )}

        {/* Step 4: Confirm Details */}
        {step === 4 && (
          <div className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle>Appointment Summary</CardTitle>
                <CardDescription>Please review your appointment details</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="grid md:grid-cols-2 gap-6">
                  <div>
                    <h4 className="font-medium mb-2">Doctor Information</h4>
                    <div className="space-y-1 text-sm">
                      <p>
                        <strong>Doctor:</strong> {selectedDoctor?.name}
                      </p>
                      <p>
                        <strong>Specialty:</strong> {selectedDoctor?.specialty}
                      </p>
                      <p>
                        <strong>Location:</strong> {selectedDoctor?.location}
                      </p>
                    </div>
                  </div>
                  <div>
                    <h4 className="font-medium mb-2">Appointment Details</h4>
                    <div className="space-y-1 text-sm">
                      <p>
                        <strong>Date:</strong> {selectedDate && format(selectedDate, "EEEE, MMMM d, yyyy")}
                      </p>
                      <p>
                        <strong>Time:</strong> {selectedTime}
                      </p>
                      <p>
                        <strong>Type:</strong> {appointmentTypes.find((t) => t.value === appointmentType)?.label}
                      </p>
                      <p>
                        <strong>Format:</strong> {isVirtual ? "Virtual Consultation" : "In-Person Visit"}
                      </p>
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Additional Information</CardTitle>
                <CardDescription>Help us prepare for your visit</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div>
                  <Label htmlFor="reason">Reason for Visit</Label>
                  <Textarea
                    id="reason"
                    placeholder="Please describe your symptoms or reason for the appointment..."
                    className="mt-1"
                  />
                </div>
                <div>
                  <Label htmlFor="medications">Current Medications</Label>
                  <Textarea
                    id="medications"
                    placeholder="List any medications you're currently taking..."
                    className="mt-1"
                  />
                </div>
                <div>
                  <Label htmlFor="allergies">Allergies</Label>
                  <Input id="allergies" placeholder="List any known allergies..." className="mt-1" />
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Contact Information</CardTitle>
                <CardDescription>Confirm your contact details</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="grid md:grid-cols-2 gap-4">
                  <div>
                    <Label htmlFor="phone">Phone Number</Label>
                    <Input id="phone" placeholder="+251-911-123456" />
                  </div>
                  <div>
                    <Label htmlFor="email">Email Address</Label>
                    <Input id="email" type="email" placeholder="john.doe@email.com" />
                  </div>
                </div>
              </CardContent>
            </Card>

            <div className="flex items-center space-x-2">
              <Checkbox id="terms" />
              <Label htmlFor="terms" className="text-sm">
                I agree to the terms and conditions and privacy policy
              </Label>
            </div>

            <div className="flex justify-between">
              <Button variant="outline" onClick={() => setStep(3)}>
                Back
              </Button>
              <Button onClick={handleBookAppointment}>Book Appointment</Button>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
