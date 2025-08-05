"use client"

import { useState, useEffect } from "react"
import Image from 'next/image'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Navigation } from "@/components/Navigation"
import { User, Mail, Phone, Lock, Edit, Save, X, Loader2, AlertTriangle, Calendar, Key, AtSign } from "lucide-react"
import { apiService, UserProfile } from "@/lib/apiService"
import { toast } from "@/hooks/use-toast"

export default function PatientProfilePage() {
  const [userProfile, setUserProfile] = useState<UserProfile | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [isEditing, setIsEditing] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [formData, setFormData] = useState({ 
    first_name: '', 
    last_name: '', 
    email: '', 
    phone_number: '' 
  })

  useEffect(() => {
    const fetchUserProfile = async () => {
      try {
        setIsLoading(true)
        const response = await apiService.getUserProfile()
        if (response.success && response.data) {
          setUserProfile(response.data)
          const fullName = response.data.full_name || ''
          const [firstName, ...lastNameParts] = fullName.split(' ')
          setFormData({ 
            first_name: firstName || '',
            last_name: lastNameParts.join(' ') || '',
            email: response.data.email || '',
            phone_number: response.data.phone_number || ''
          })
        } else {
          setError(response.error || 'Failed to load user profile')
        }
      } catch (error) {
        setError('An unexpected error occurred.')
        console.error('Error fetching user profile:', error)
      } finally {
        setIsLoading(false)
      }
    }

    fetchUserProfile()
  }, [])

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const { name, value } = e.target
    setFormData(prev => ({ ...prev, [name]: value }))
  }

  const handleEditToggle = () => {
    if (isEditing) {
        if (userProfile) {
            const fullName = userProfile.full_name || ''
            const [firstName, ...lastNameParts] = fullName.split(' ')
            setFormData({ 
                first_name: firstName || '',
                last_name: lastNameParts.join(' ') || '',
                email: userProfile.email || '',
                phone_number: userProfile.phone_number || ''
            })
        }
    }
    setIsEditing(!isEditing)
  }

  const handleSaveChanges = async () => {
    if (!userProfile) return;

    setIsLoading(true);
    try {
        const updatedProfileData = { 
            full_name: `${formData.first_name} ${formData.last_name}`.trim(),
            email: formData.email,
            phone_number: formData.phone_number
        }
        const response = await apiService.updateUserProfile(updatedProfileData);
        if (response.success && response.data) {
            setUserProfile(response.data);
            toast({ title: "Success", description: "Your profile has been updated." });
            setIsEditing(false);
        } else {
            toast({ title: "Error", description: response.error || "Failed to update profile.", variant: "destructive" });
        }
    } catch (error) {
        toast({ title: "Error", description: "An unexpected error occurred.", variant: "destructive" });
    } finally {
        setIsLoading(false);
    }
  }

  if (isLoading && !userProfile) {
    return (
        <Navigation breadcrumbKey="patientProfile" title="Profile">
            <div className="flex items-center justify-center py-20">
                <div className="text-center">
                <Loader2 className="w-8 h-8 animate-spin mx-auto mb-4 text-blue-600" />
                <p className="text-gray-600">Loading your profile...</p>
                </div>
            </div>
        </Navigation>
    )
  }

  if (error) {
    return (
        <Navigation breadcrumbKey="patientProfile" title="Profile">
            <div className="flex items-center justify-center py-20">
                <div className="text-center max-w-md mx-auto p-6">
                <AlertTriangle className="w-12 h-12 text-red-500 mx-auto mb-4" />
                <h2 className="text-xl font-semibold mb-2">Unable to Load Profile</h2>
                <p className="text-gray-600 mb-4">{error}</p>
                <Button onClick={() => window.location.reload()}>
                    Try Again
                </Button>
                </div>
            </div>
        </Navigation>
    )
  }

  return (
    <Navigation breadcrumbKey="patientProfile" title="My Profile" subtitle="Manage your personal information and settings">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Left Column - Profile Picture and IDs */}
          <div className="lg:col-span-1 space-y-6">
            <Card>
              <CardContent className="pt-6 flex flex-col items-center text-center">
                <div className="relative w-32 h-32 mb-4">
                    <Image 
                        src={userProfile?.profile_picture_url || '/placeholder-user.jpg'}
                        alt="Profile Picture"
                        width={128}
                        height={128}
                        className="rounded-full object-cover border-4 border-white shadow-lg"
                    />
                </div>
                <h2 className="text-2xl font-bold">{userProfile?.full_name}</h2>
                <p className="text-sm text-gray-500">Patient</p>
              </CardContent>
            </Card>
            <Card>
                <CardHeader>
                    <CardTitle className="text-lg flex items-center gap-2"><Key className="w-5 h-5"/> Identifiers</CardTitle>
                </CardHeader>
                <CardContent className="space-y-3">
                    <div className="flex justify-between items-center">
                        <Label>eMedID</Label>
                        <p className="font-mono text-sm text-gray-700 bg-gray-100 px-2 py-1 rounded">{userProfile?.emed_id}</p>
                    </div>
                    <div className="flex justify-between items-center">
                        <Label>Fayda ID</Label>
                        <p className="font-mono text-sm text-gray-700 bg-gray-100 px-2 py-1 rounded">{userProfile?.fayda_id}</p>
                    </div>
                </CardContent>
            </Card>
          </div>

          {/* Right Column - Profile Details and Settings */}
          <div className="lg:col-span-2">
            <Card>
              <CardHeader>
                <div className="flex justify-between items-center">
                    <div>
                        <CardTitle className="text-2xl flex items-center gap-2">
                            <User className="w-6 h-6" />
                            Profile Details
                        </CardTitle>
                        <CardDescription>Manage your personal and contact information.</CardDescription>
                    </div>
                    <Button onClick={handleEditToggle} variant={isEditing ? "secondary" : "default"}>
                        {isEditing ? <X className="w-4 h-4 mr-2" /> : <Edit className="w-4 h-4 mr-2" />}
                        {isEditing ? 'Cancel' : 'Edit'}
                    </Button>
                </div>
              </CardHeader>
              <CardContent className="space-y-8">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <div>
                        <Label htmlFor="first_name">First Name</Label>
                        {isEditing ? (
                            <Input id="first_name" name="first_name" value={formData.first_name} onChange={handleInputChange} />
                        ) : (
                            <p className="font-medium text-gray-800 pt-2">{formData.first_name}</p>
                        )}
                    </div>
                    <div>
                        <Label htmlFor="last_name">Last Name</Label>
                        {isEditing ? (
                            <Input id="last_name" name="last_name" value={formData.last_name} onChange={handleInputChange} />
                        ) : (
                            <p className="font-medium text-gray-800 pt-2">{formData.last_name}</p>
                        )}
                    </div>
                    <div>
                        <Label htmlFor="email">Email Address</Label>
                        {isEditing ? (
                            <Input id="email" name="email" type="email" value={formData.email} onChange={handleInputChange} />
                        ) : (
                            <p className="font-medium text-gray-800 pt-2 flex items-center gap-2"><AtSign className="w-4 h-4 text-gray-500"/>{userProfile?.email}</p>
                        )}
                    </div>
                    <div>
                        <Label htmlFor="phone_number">Phone Number</Label>
                        {isEditing ? (
                            <Input id="phone_number" name="phone_number" type="tel" value={formData.phone_number} onChange={handleInputChange} />
                        ) : (
                            <p className="font-medium text-gray-800 pt-2 flex items-center gap-2"><Phone className="w-4 h-4 text-gray-500"/>{userProfile?.phone_number}</p>
                        )}
                    </div>
                    <div>
                        <Label>Date of Birth</Label>
                        <p className="font-medium text-gray-800 pt-2 flex items-center gap-2"><Calendar className="w-4 h-4 text-gray-500"/>{userProfile?.date_of_birth}</p>
                    </div>
                </div>

                {isEditing && (
                    <div className="flex justify-end gap-2 border-t pt-6">
                        <Button onClick={handleSaveChanges} disabled={isLoading}>
                            {isLoading ? <Loader2 className="w-4 h-4 mr-2 animate-spin" /> : <Save className="w-4 h-4 mr-2" />}
                            Save Changes
                        </Button>
                        <Button onClick={handleEditToggle} variant="outline">Cancel</Button>
                    </div>
                )}
              </CardContent>
            </Card>
          </div>
        </div>
    </Navigation>
  )
}
