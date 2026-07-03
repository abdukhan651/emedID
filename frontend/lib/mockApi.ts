// frontend/lib/mockApi.ts

import { ApiResponse, UserProfile, FacilityPatient, MedicalRecord, ProviderDashboardStats, ProviderRecentPatient, ProviderTodaySchedule, UserRolesData, CurrentRoleData, Appointment, Prescription, HealthMetric, PatientDashboardData } from "./api";

// --- Mock Data ---

const MOCK_OTP = "620788"; // Hardcoded OTP for demo purposes

const mockDoctorUser: UserProfile = {
  id: "doc-1",
  full_name: "Dr. Almaz Kebede",
  email: "almaz.kebede@emedid.com",
  emed_id: "EMD-DOC-001",
  fayda_id: "FAYDA-DOC-001",
  phone_number: "+251911223344",
  date_of_birth: "1980-05-15",
  gender: "Female",
  address: "Addis Ababa, Ethiopia",
  emergency_contacts: [],
  pin_set: true, // Assume PIN is set for the demo doctor
  roles: ["doctor", "patient"], // Added roles for doctor
};

const mockPatientLoginUser: UserProfile = {
  id: "pat-1",
  full_name: "Aisha Mohammed",
  email: "aisha.mohammed@example.com",
  emed_id: "EMD-PAT-001",
  fayda_id: "FAYDA-PAT-001",
  phone_number: "+251911111111",
  date_of_birth: "1990-01-01",
  gender: "Female",
  address: "Addis Ababa, Ethiopia",
  emergency_contacts: [],
  pin_set: true, // Assume PIN is set for the demo patient
  roles: ["patient"], // Added roles for patient
};

const mockPatientUsers: FacilityPatient[] = [
  {
    id: 101,
    full_name: "Aisha Mohammed",
    emed_id: "EMD-PAT-001",
    blood_type: "A+",
    last_visit: "2025-07-20",
  },
  {
    id: 102,
    full_name: "Bereket Lemma",
    emed_id: "EMD-PAT-002",
    blood_type: "O-",
    last_visit: "2025-07-25",
  },
  {
    id: 103,
    full_name: "Chaltu Tesfaye",
    emed_id: "EMD-PAT-003",
    blood_type: "B+",
    last_visit: "2025-08-01",
  },
  {
    id: 104,
    full_name: "Dawit Abebe",
    emed_id: "EMD-PAT-004",
    blood_type: "AB-",
    last_visit: null,
  },
  // New detailed patient
  {
    id: 105,
    full_name: "Fatuma Said",
    emed_id: "EMD-PAT-005",
    blood_type: "A-",
    last_visit: "2025-08-04",
    date_of_birth: "1992-11-20",
    gender: "Female",
    address: "Gulele, Addis Ababa, Ethiopia",
    phone_number: "+251923456789",
    emergency_contacts: [
      {
        name: "Ahmed Said",
        relationship: "Brother",
        phone_number: "+251912345678",
        email: "ahmed.said@example.com",
      },
    ],
    allergies: ["Penicillin", "Dust Mites"],
    chronic_conditions: ["Asthma"],
    current_medications: ["Salbutamol Inhaler"],
  },
];

const mockMedicalRecords: MedicalRecord[] = [
  {
    id: "rec-1",
    record_type: "consultation",
    title: "Initial Consultation - Fever and Cough",
    description: "Patient presented with high fever and persistent cough for 3 days. Prescribed antibiotics and advised rest.",
    visit_date: "2025-07-20",
    patient_emed_id: "EMD-PAT-001", // Link to patient
    provider_name: "Dr. Almaz Kebede", // Link to doctor
    provider_emed_id: "EMD-DOC-001", // Link to doctor
    diagnosis: "Acute Bronchitis",
    symptoms: ["Fever", "Cough", "Sore throat"],
    treatment: "Amoxicillin 250mg, rest, fluids",
    notes: "Patient advised to complete full course of antibiotics.",
    attachments: [],
    created_at: "2025-07-20T10:00:00Z",
    updated_at: "2025-07-20T10:30:00Z",
  },
  {
    id: "rec-2",
    record_type: "lab_result",
    title: "Blood Test Results - Hematology",
    description: "Complete Blood Count (CBC) results. All parameters within normal range.",
    provider_name: "Ethio Lab",
    provider_emed_id: "EMD-DOC-001", // Link to doctor
    visit_date: "2025-07-18",
    diagnosis: "Normal blood work",
    symptoms: [],
    treatment: "",
    notes: "Patient's hemoglobin and white blood cell counts are healthy.",
    attachments: ["CBC_Report_EMD-PAT-001_20250718.pdf"],
    created_at: "2025-07-19T09:00:00Z",
    updated_at: "2025-07-19T09:00:00Z",
  },
  {
    id: "rec-3",
    record_type: "prescription",
    title: "Prescription for Amoxicillin",
    description: "Prescribed for bacterial infection. Take 250mg twice daily for 7 days.",
    provider_name: "Dr. Solomon Bekele",
    provider_emed_id: "EMD-DOC-001", // Link to doctor
    visit_date: "2025-07-22",
    diagnosis: "Bacterial Tonsillitis",
    symptoms: ["Sore throat", "Fever"],
    treatment: "Antibiotics",
    notes: "Advised to complete the full course of antibiotics.",
    attachments: [],
    created_at: "2025-07-22T14:00:00Z",
    updated_at: "2025-07-22T14:00:00Z",
  },
  {
    id: "rec-4",
    record_type: "vaccination",
    title: "COVID-19 Vaccine - Dose 2",
    description: "Second dose of Pfizer-BioNTech COVID-19 vaccine administered.",
    provider_name: "Ministry of Health Vaccination Center",
    provider_emed_id: "EMD-DOC-001", // Link to doctor
    visit_date: "2025-03-10",
    diagnosis: "Vaccination",
    symptoms: [],
    treatment: "",
    notes: "Next dose (booster) due in 6 months.",
    attachments: ["Vaccination_Card_EMD-PAT-001.jpg"],
    created_at: "2025-03-10T11:00:00Z",
    updated_at: "2025-03-10T11:00:00Z",
  },
  {
    id: "rec-5",
    record_type: "emergency",
    title: "Emergency Visit - Ankle Sprain",
    description: "Patient presented with acute ankle pain after a fall. RICE protocol initiated.",
    provider_name: "St. Paul's Hospital Emergency",
    provider_emed_id: "EMD-DOC-001", // Link to doctor
    visit_date: "2025-06-01",
    diagnosis: "Right ankle sprain, Grade II",
    symptoms: ["Ankle pain", "Swelling", "Difficulty walking"],
    treatment: "Rest, Ice, Compression, Elevation (RICE)",
    notes: "Advised follow-up with orthopedics if pain persists.",
    attachments: ["Ankle_Xray_EMD-PAT-001_20250601.png"],
    created_at: "2025-06-01T18:30:00Z",
    updated_at: "2025-06-01T19:45:00Z",
  },
  {
    id: "rec-6",
    record_type: "surgery",
    title: "Appendectomy Procedure",
    description: "Laparoscopic appendectomy performed due to acute appendicitis.",
    provider_name: "Dr. Tigist Hailu (Surgeon)",
    provider_emed_id: "EMD-DOC-001", // Link to doctor
    visit_date: "2020-11-15",
    diagnosis: "Acute Appendicitis",
    symptoms: ["Abdominal pain", "Nausea", "Vomiting"],
    treatment: "Surgical removal of appendix",
    notes: "Post-operative recovery was uneventful. Discharged after 3 days.",
    attachments: ["Surgical_Report_EMD-PAT-001_20201115.pdf"],
    created_at: "2020-11-15T10:00:00Z",
    updated_at: "2020-11-18T10:00:00Z",
  },
  {
    id: "rec-7",
    record_type: "imaging",
    title: "Chest X-ray Report",
    description: "Chest X-ray performed to investigate persistent cough. No significant findings.",
    provider_name: "Black Lion Hospital Radiology",
    provider_emed_id: "EMD-DOC-001", // Link to doctor
    visit_date: "2025-01-25",
    diagnosis: "Normal chest X-ray",
    symptoms: ["Persistent cough"],
    treatment: "",
    notes: "Further investigation for cough recommended if symptoms continue.",
    attachments: ["Chest_Xray_EMD-PAT-001_20250125.jpg"],
    created_at: "2025-01-26T08:00:00Z",
    updated_at: "2025-01-26T08:00:00Z",
  },
];

let mockEmergencyPlan: any = {
  id: "mock-plan-1",
  blood_type: "O+",
  allergies: ["Peanuts", "Dust"],
  chronic_conditions: ["Asthma", "Hypertension"],
  emergency_instructions: "Patient carries insulin. Administer if blood sugar is low. Has asthma, use inhaler if breathing difficulty occurs.",
  do_not_resuscitate: false,
  organ_donor: true,
  current_medications: ["Metformin", "Insulin", "Salbutamol Inhaler"],
  recent_surgeries: ["Appendectomy (2010)", "Tonsillectomy (2005)"],
  allow_emergency_access: true,
  emergency_contacts: [
    {
      id: "mock-contact-1",
      name: "Abebe Kebede",
      relationship: "Father",
      phone_number: "+251911000000",
      email: "abebe.k@example.com",
      address: "Addis Ababa",
      is_primary: true,
      can_access_medical_info: true,
    },
    {
      id: "mock-contact-2",
      name: "Chaltu Lemma",
      relationship: "Sister",
      phone_number: "+251911000001",
      email: "chaltu.l@example.com",
      address: "Adama",
      is_primary: false,
      can_access_medical_info: false,
    },
  ],
};

// --- Mock API Service ---

class MockApiService {
  async getUserProfile(): Promise<ApiResponse<UserProfile>> {
    const lastLoggedInUser = localStorage.getItem('mockLoggedInUser');
    if (lastLoggedInUser === 'patient') {
      return { success: true, data: mockPatientLoginUser };
    } else {
      return { success: true, data: mockDoctorUser };
    }
  }

  async login(credentials: { emed_id?: string; pin?: string; username?: string; password?: string }): Promise<ApiResponse<any>> {
    // Simulate eMedID and PIN login
    if (credentials.emed_id === "EMD-DOC-001" && credentials.pin === "123456") {
      localStorage.setItem('mockLoggedInUser', 'doctor');
      return { success: true, data: { access_token: "mock-doctor-token", refresh_token: "mock-doctor-refresh", user: mockDoctorUser } };
    } else if (credentials.emed_id === "EMD-PAT-001" && credentials.pin === "654321") {
      localStorage.setItem('mockLoggedInUser', 'patient');
      return { success: true, data: { access_token: "mock-patient-token", refresh_token: "mock-patient-refresh", user: mockPatientLoginUser } };
    } else {
      // Fallback for generic username/password login (e.g., if Fayda login is simulated)
      // This part remains for compatibility if your login page still sends username/password
      if (credentials.username === "doctor" && credentials.password === "doctorpass") {
        localStorage.setItem('mockLoggedInUser', 'doctor');
        return { success: true, data: { access_token: "mock-doctor-token", refresh_token: "mock-doctor-refresh", user: mockDoctorUser } };
      } else if (credentials.username === "patient" && credentials.password === "patientpass") {
        localStorage.setItem('mockLoggedInUser', 'patient');
        return { success: true, data: { access_token: "mock-patient-token", refresh_token: "mock-patient-refresh", user: mockPatientLoginUser } };
      } else {
        return { success: false, error: "Invalid eMedID/PIN or username/password." };
      }
    }
  }

  async getUserRoles(): Promise<ApiResponse<UserRolesData>> {
    const lastLoggedInUser = localStorage.getItem('mockLoggedInUser');
    let roles: any[] = [];
    let primaryRole: string | null = null;

    if (lastLoggedInUser === 'patient') {
      roles = [{ id: "patient", title: "Patient", is_primary: true, is_verified: true, route: "/patient/dashboard", assigned_date: new Date().toISOString() }];
      primaryRole = "patient";
    } else if (lastLoggedInUser === 'doctor') {
      roles = [
        { id: "doctor", title: "Doctor", is_primary: true, is_verified: true, route: "/dashboard/provider", assigned_date: new Date().toISOString() },
        { id: "patient", title: "Patient", is_primary: false, is_verified: true, route: "/patient/dashboard", assigned_date: new Date().toISOString() },
      ];
      primaryRole = "doctor";
    }

    return {
      success: true,
      data: {
        roles: roles,
        has_multiple_roles: roles.length > 1,
        primary_role: primaryRole || 'patient',
        role_count: roles.length,
      },
    };
  }

  async getFacilityPatients(): Promise<ApiResponse<FacilityPatient[]>> {
    const patientsWithRecordsByDoctor = mockMedicalRecords
      .filter(record => record.provider_emed_id === mockDoctorUser.emed_id)
      .map(record => mockPatientUsers.find(p => p.emed_id === record.patient_emed_id))
      .filter(Boolean) as FacilityPatient[];

    const uniquePatients = Array.from(new Set(patientsWithRecordsByDoctor.map(p => p.id)))
      .map(id => patientsWithRecordsByDoctor.find(p => p.id === id))
      .filter(Boolean) as FacilityPatient[];

    return { success: true, data: uniquePatients };
  }

  async requestRecordAccess(patientIdentifier: string): Promise<ApiResponse<any>> {
    const patientExists = mockPatientUsers.some(
      (p) => p.emed_id === patientIdentifier || p.full_name.toLowerCase().includes(patientIdentifier.toLowerCase())
    );
    if (patientExists) {
      console.log(`[MOCK API] OTP ${MOCK_OTP} sent to patient ${patientIdentifier}`);
      return { success: true, message: "OTP sent successfully." };
    }
    return { success: false, error: "Patient not found." };
  }

  async validateFaydaId(data: { fayda_id: string; accessor_id?: string; location?: string; reason?: string; }): Promise<ApiResponse<any>> {
    if (data.fayda_id === "FAYDA-PAT-001" || data.fayda_id.length > 3) {
      return { success: true, data: { message: "Fayda ID is valid.", patient_id: "EMD-PAT-001", consent_granted: true } };
    } else {
      return { success: false, error: "Invalid Fayda ID." };
    }
  }

  async getEmergencyAccessByFayda(faydaId: string): Promise<ApiResponse<any>> {
    return {
      success: true,
      data: {
        patient_info: {
          patient_name: "Demo Patient",
          emed_id: "EMD-PAT-001",
          fayda_id: faydaId,
          blood_type: "O+",
          allergies: ["Penicillin"],
          chronic_conditions: ["Hypertension"],
          emergency_contacts: [],
          emergency_instructions: "Contact primary physician immediately",
        }
      }
    };
  }

  async getPatientMedicalRecordsByOtp(patientIdentifier: string, otp: string): Promise<ApiResponse<MedicalRecord[]>> {
    if (otp !== MOCK_OTP) {
      return { success: false, error: "Invalid or expired OTP." };
    }

    const patient = mockPatientUsers.find(
      (p) => p.emed_id === patientIdentifier || p.full_name.toLowerCase().includes(patientIdentifier.toLowerCase())
    );

    if (!patient) {
      return { success: false, error: "Patient not found." };
    }

    const records = mockMedicalRecords.filter(
      (record) => record.patient_emed_id === patient.emed_id
    );

    return { success: true, data: records };
  }

  async getPatientDetailsByIdentifier(identifier: string): Promise<ApiResponse<any>> {
    const patient = mockPatientUsers.find(
      (p) => p.emed_id === identifier || p.full_name.toLowerCase().includes(identifier.toLowerCase())
    );
    if (patient) {
      const age = patient.id === 101 ? 35 : patient.id === 102 ? 42 : patient.id === 103 ? 28 : patient.id === 104 ? 50 : 33;
      return { success: true, data: { ...patient, age } };
    }
    return { success: false, error: "Patient details not found." };
  }

  async getProviderDashboardStats(): Promise<ApiResponse<ProviderDashboardStats>> {
    return {
      success: true,
      data: {
        today_patients: 5,
        pending_appointments: 2,
        active_cases: 10,
        pending_lab_results: 3,
        weekly_prescriptions: 15,
      },
    };
  }

  async getProviderRecentPatients(): Promise<ApiResponse<ProviderRecentPatient[]>> {
    const recentPatients = mockMedicalRecords
      .filter(record => record.provider_emed_id === mockDoctorUser.emed_id)
      .map(record => mockPatientUsers.find(p => p.emed_id === record.patient_emed_id))
      .filter(Boolean) as FacilityPatient[];

    const uniqueRecentPatients = Array.from(new Set(recentPatients.map(p => p.id)))
      .map(id => recentPatients.find(p => p.id === id))
      .filter(Boolean) as FacilityPatient[];

    return {
      success: true,
      data: uniqueRecentPatients.slice(0, 3).map(p => ({
        id: p.id,
        name: p.full_name,
        age: p.id === 101 ? 35 : p.id === 102 ? 42 : p.id === 105 ? 33 : 28, // Mock age
        last_visit: p.last_visit,
        condition: "Stable", // Mock condition
        status: "stable", // Mock status
      })),
    };
  }

  async getProviderTodaySchedule(): Promise<ApiResponse<ProviderTodaySchedule[]>> {
    return {
      success: true,
      data: [
        { id: 1, time: "09:00", patient: "Aisha Mohammed", type: "Consultation", status: "confirmed" },
        { id: 2, time: "10:30", patient: "Bereket Lemma", type: "Follow-up", status: "in-progress" },
        { id: 3, time: "11:00", patient: "Fatuma Said", type: "Review", status: "scheduled" },
      ],
    };
  }

  async getPatientDashboard(): Promise<ApiResponse<PatientDashboardData>> {
    return {
      success: true,
      data: {
        patient: {
          id: "pat-1",
          full_name: "Aisha Mohammed",
          emed_id: "EMD-PAT-001",
          date_of_birth: "1990-01-01",
          blood_type: "A+",
          emergency_contacts: [
            { name: "Fatuma Said", relationship: "Mother", phone_number: "+251911223344", email: "fatuma.said@example.com" },
            { name: "Ahmed Ali", relationship: "Brother", phone_number: "+251912345678", email: "ahmed.ali@example.com" },
          ],
        },
        recent_appointments: [
          {
            id: "app-1",
            doctor_name: "Dr. Almaz Kebede",
            specialty: "General Practice",
            scheduled_date: "2025-08-10",
            scheduled_time: "10:00 AM",
            status: "Scheduled",
            location: "Addis Ababa Clinic",
            appointment_type: "Follow-up",
            preparation_notes: "Bring recent test results.",
          },
          {
            id: "app-2",
            doctor_name: "Dr. Solomon Bekele",
            specialty: "Cardiology",
            scheduled_date: "2025-08-15",
            scheduled_time: "02:00 PM",
            status: "Confirmed",
            location: "Black Lion Hospital",
            appointment_type: "Consultation",
            preparation_notes: "Fasting required.",
          },
        ],
        active_prescriptions: [
          {
            id: "pres-1",
            medication_name: "Amoxicillin",
            dosage: "250mg",
            frequency: "Twice daily",
            prescribed_date: "2025-08-01",
            expiry_date: "2025-08-15",
            status: "Active",
            doctor_name: "Dr. Almaz Kebede",
            instructions: "Take with food.",
          },
          {
            id: "pres-2",
            medication_name: "Paracetamol",
            dosage: "500mg",
            frequency: "As needed",
            prescribed_date: "2025-07-20",
            expiry_date: "2025-08-20",
            status: "Active",
            doctor_name: "Dr. Tigist Hailu",
            instructions: "Do not exceed 4 doses in 24 hours.",
          },
        ],
        recent_health_metrics: [
          {
            id: "metric-1",
            metric_type: "Blood Pressure",
            value: "120/80",
            unit: "mmHg",
            status: "Normal",
            measured_at: "2025-08-05T10:00:00Z",
          },
          {
            id: "metric-2",
            metric_type: "Heart Rate",
            value: "72",
            unit: "bpm",
            status: "Normal",
            measured_at: "2025-08-05T10:05:00Z",
          },
          {
            id: "metric-3",
            metric_type: "Temperature",
            value: "36.8",
            unit: "°C",
            status: "Normal",
            measured_at: "2025-08-05T10:10:00Z",
          },
        ],
        emergency_plan: {
          blood_type: "A+",
          allergies: ["Penicillin", "Bee stings"],
          chronic_conditions: ["Asthma"],
          emergency_instructions: "Administer inhaler immediately if breathing difficulty occurs.",
          do_not_resuscitate: false,
          organ_donor: true,
          current_medications: ["Salbutamol Inhaler"],
          recent_surgeries: ["Appendectomy (2020)"],
          allow_emergency_access: true,
        },
        upcoming_appointments_count: 2,
        overdue_medications_count: 0,
        health_alerts: ["Annual check-up due in 2 weeks."],
      },
    };
  }

  async getPatientAppointments(): Promise<ApiResponse<Appointment[]>> {
    return {
      success: true,
      data: [
        {
          id: "app-1",
          doctor_name: "Dr. Almaz Kebede",
          specialty: "General Practice",
          scheduled_date: "2025-08-10",
          scheduled_time: "10:00 AM",
          status: "confirmed",
          location: "Addis Ababa Clinic, Room 3",
          appointment_type: "Follow-up",
          preparation_notes: "Bring recent test results and medication list.",
        },
        {
          id: "app-2",
          doctor_name: "Dr. Solomon Bekele",
          specialty: "Cardiology",
          scheduled_date: "2025-08-15",
          scheduled_time: "02:00 PM",
          status: "pending",
          location: "Black Lion Hospital, Cardiology Dept.",
          appointment_type: "Consultation",
          preparation_notes: "Fasting required for 12 hours prior.",
        },
        {
          id: "app-3",
          doctor_name: "Dr. Tigist Hailu",
          specialty: "Dermatology",
          scheduled_date: "2025-08-20",
          scheduled_time: "09:30 AM",
          status: "confirmed",
          location: "Virtual Consultation",
          appointment_type: "Telemedicine",
          preparation_notes: "Ensure good lighting for skin examination.",
        },
        {
          id: "app-4",
          doctor_name: "Dr. Almaz Kebede",
          specialty: "General Practice",
          scheduled_date: "2025-07-01",
          scheduled_time: "11:00 AM",
          status: "completed",
          location: "Addis Ababa Clinic",
          appointment_type: "Annual Checkup",
          preparation_notes: "",
        },
        {
          id: "app-5",
          doctor_name: "Dr. James Wilson",
          specialty: "Orthopedics",
          scheduled_date: "2025-06-15",
          scheduled_time: "03:00 PM",
          status: "completed",
          location: "Sports Medicine Clinic",
          appointment_type: "Follow-up",
          preparation_notes: "",
        },
      ],
    };
  }

  async getPatientPrescriptions(): Promise<ApiResponse<Prescription[]>> {
    return {
      success: true,
      data: [
        {
          id: "pres-1",
          medication_name: "Lisinopril",
          dosage: "10mg",
          frequency: "Once daily",
          prescribed_date: "2025-01-15",
          expiry_date: "2025-04-15",
          status: "Active",
          doctor_name: "Dr. Sarah Johnson",
          instructions: "Take with food in the morning",
        },
        {
          id: "pres-2",
          medication_name: "Amlodipine",
          dosage: "5mg",
          frequency: "Once daily",
          prescribed_date: "2025-01-15",
          expiry_date: "2025-03-20",
          status: "refill-due",
          doctor_name: "Dr. Sarah Johnson",
          instructions: "Take at the same time each day",
        },
        {
          id: "pres-3",
          medication_name: "Metformin",
          dosage: "500mg",
          frequency: "Twice daily",
          prescribed_date: "2025-01-10",
          expiry_date: "2025-04-10",
          status: "Active",
          doctor_name: "Dr. Michael Chen",
          instructions: "Take with meals to reduce stomach upset",
        },
        {
          id: "pres-4",
          medication_name: "Atorvastatin",
          dosage: "20mg",
          frequency: "Once daily",
          prescribed_date: "2024-06-15",
          expiry_date: "2024-12-15",
          status: "completed",
          doctor_name: "Dr. Sarah Johnson",
          instructions: "Completed course",
        },
        {
          id: "pres-5",
          medication_name: "Amoxicillin",
          dosage: "500mg",
          frequency: "Three times daily",
          prescribed_date: "2024-11-20",
          expiry_date: "2024-11-30",
          status: "completed",
          doctor_name: "Dr. Michael Chen",
          instructions: "Antibiotic course completed",
        },
      ],
    };
  }

  async getPatientMedicalRecords(): Promise<ApiResponse<MedicalRecord[]>> {
    return {
      success: true,
      data: mockMedicalRecords,
    };
  }

  async getPatientHealthMetrics(): Promise<ApiResponse<HealthMetric[]>> {
    return {
      success: true,
      data: [
        {
          id: "hm-1",
          metric_type: "Blood Pressure",
          value: "120/80",
          unit: "mmHg",
          status: "normal",
          measured_at: "2025-08-05T10:00:00Z",
          notes: "Taken after 5 minutes rest.",
        },
        {
          id: "hm-2",
          metric_type: "Heart Rate",
          value: "72",
          unit: "bpm",
          status: "normal",
          measured_at: "2025-08-05T10:05:00Z",
          notes: "Resting heart rate.",
        },
        {
          id: "hm-3",
          metric_type: "Temperature",
          value: "36.8",
          unit: "°C",
          status: "normal",
          measured_at: "2025-08-05T10:10:00Z",
          notes: "Oral temperature.",
        },
        {
          id: "hm-4",
          metric_type: "Blood Glucose",
          value: "98",
          unit: "mg/dL",
          status: "normal",
          measured_at: "2025-08-04T08:00:00Z",
          notes: "Fasting glucose level.",
        },
        {
          id: "hm-5",
          metric_type: "Weight",
          value: "65",
          unit: "kg",
          status: "normal",
          measured_at: "2025-08-01T07:30:00Z",
          notes: "Morning weight.",
        },
        {
          id: "hm-6",
          metric_type: "Oxygen Saturation",
          value: "99",
          unit: "%",
          status: "normal",
          measured_at: "2025-08-05T10:15:00Z",
          notes: "Pulse oximetry reading.",
        },
      ],
    };
  }

  async createEmergencyPlan(data: any): Promise<ApiResponse<any>> {
    mockEmergencyPlan = { ...mockEmergencyPlan, ...data, id: "mock-plan-1" };
    return { success: true, data: mockEmergencyPlan };
  }

  async updateEmergencyPlan(planId: number, data: any): Promise<ApiResponse<any>> {
    if (planId.toString() === mockEmergencyPlan.id || !mockEmergencyPlan.id) {
      mockEmergencyPlan = { ...mockEmergencyPlan, ...data };
      return { success: true, data: mockEmergencyPlan };
    }
    return { success: false, error: "Mock emergency plan not found." };
  }

  async getPatientEmergencyPlan(): Promise<ApiResponse<any>> {
    return { success: true, data: mockEmergencyPlan };
  }

  async getPatientEmergencyContacts(): Promise<ApiResponse<any[]>> {
    return { success: true, data: mockEmergencyPlan.emergency_contacts };
  }

  async createEmergencyContact(data: any): Promise<ApiResponse<any>> {
    const newContact = { ...data, id: `mock-contact-${mockEmergencyPlan.emergency_contacts.length + 1}` };
    mockEmergencyPlan.emergency_contacts.push(newContact);
    return { success: true, data: newContact };
  }

  async updateEmergencyContact(contactId: number, data: any): Promise<ApiResponse<any>> {
    const index = mockEmergencyPlan.emergency_contacts.findIndex((c: any) => c.id === contactId.toString());
    if (index !== -1) {
      mockEmergencyPlan.emergency_contacts[index] = { ...mockEmergencyPlan.emergency_contacts[index], ...data };
      return { success: true, data: mockEmergencyPlan.emergency_contacts[index] };
    }
    return { success: false, error: "Mock emergency contact not found." };
  }

  async deleteEmergencyContact(contactId: number): Promise<ApiResponse<any>> {
    const initialLength = mockEmergencyPlan.emergency_contacts.length;
    mockEmergencyPlan.emergency_contacts = mockEmergencyPlan.emergency_contacts.filter((c: any) => c.id !== contactId.toString());
    if (mockEmergencyPlan.emergency_contacts.length < initialLength) {
      return { success: true, message: "Contact deleted." };
    }
    return { success: false, error: "Mock emergency contact not found." };
  }

  async getPatientTestResults(): Promise<ApiResponse<any[]>> {
    return {
      success: true,
      data: [
        {
          id: "tr-1",
          test_name: "Complete Blood Count (CBC)",
          result: "Normal",
          date: "2025-07-18",
          provider: "Ethio Lab",
          notes: "All parameters within healthy range.",
          attachments: ["CBC_Report_20250718.pdf"],
        },
        {
          id: "tr-2",
          test_name: "Urine Analysis",
          result: "Normal",
          date: "2025-07-10",
          provider: "Ethio Lab",
          notes: "No abnormalities detected.",
          attachments: [],
        },
        {
          id: "tr-3",
          test_name: "Blood Glucose Test",
          result: "98 mg/dL",
          date: "2025-08-04",
          provider: "St. Paul's Hospital Lab",
          notes: "Fasting blood glucose. Within normal limits.",
          attachments: [],
        },
      ],
    };
  }

  async bookAppointment(appointmentData: any): Promise<ApiResponse<any>> {
    console.log("Mock API: Booking appointment", appointmentData);
    return { success: true, message: "Appointment booked successfully (mock)." };
  }

  async requestPrescriptionRefill(prescriptionId: string): Promise<ApiResponse<any>> {
    console.log("Mock API: Requesting refill for", prescriptionId);
    return { success: true, message: "Prescription refill requested (mock)." };
  }

  async analyzeSymptoms(symptoms: string[]): Promise<ApiResponse<any>> {
    // Simulate AI analysis based on provided symptoms
    const mockAnalysisResult = {
      possibleConditions: [
        { condition: "Common Cold", probability: 70, severity: "Mild" },
        { condition: "Seasonal Allergy", probability: 50, severity: "Mild" },
        { condition: "Flu", probability: 30, severity: "Moderate" },
      ],
      recommendations: [
        "Get plenty of rest.",
        "Stay hydrated with warm fluids.",
        "Consider over-the-counter cold medication.",
      ],
      urgency: "Low",
      shouldSeeDoctor: false,
      followUp: "Monitor symptoms for 3-5 days. Consult a doctor if symptoms worsen or persist.",
    };

    if (symptoms.includes("Chest pain") || symptoms.includes("Shortness of breath")) {
      mockAnalysisResult.possibleConditions.unshift({ condition: "Cardiac Concern", probability: 80, severity: "High" });
      mockAnalysisResult.recommendations.unshift("Seek immediate medical attention.");
      mockAnalysisResult.urgency = "High";
      mockAnalysisResult.shouldSeeDoctor = true;
    }

    return { success: true, data: mockAnalysisResult };
  }

  async getHealthRecommendations(): Promise<ApiResponse<any[]>> {
    return {
      success: true,
      data: [
        {
          category: "Lifestyle",
          title: "Increase Physical Activity",
          description: "Aim for 150 minutes of moderate exercise per week",
          priority: "High",
          impact: "Improve cardiovascular health and blood pressure control",
        },
        {
          category: "Diet",
          title: "Reduce Sodium Intake",
          description: "Limit daily sodium to 2,300mg or less",
          priority: "Medium",
          impact: "Help control blood pressure",
        },
        {
          category: "Monitoring",
          title: "Regular Blood Pressure Checks",
          description: "Monitor BP at home weekly",
          priority: "High",
          impact: "Track treatment effectiveness",
        },
        {
          category: "Prevention",
          title: "Annual Flu Vaccination",
          description: "Get your flu shot every year to protect against seasonal influenza.",
          priority: "High",
          impact: "Reduce risk of severe illness and complications.",
        },
      ],
    };
  }

  async checkMedicationInteractions(medications: string[]): Promise<ApiResponse<any>> {
    return {
      success: true,
      data: [
        {
          medication: "Lisinopril",
          interaction: "No significant interactions detected",
          severity: "None",
          recommendation: "Safe to continue",
        },
        {
          medication: "Amlodipine",
          interaction: "Monitor blood pressure when taking with NSAIDs",
          severity: "Low",
          recommendation: "Consult doctor if taking pain relievers",
        },
        {
          medication: "Warfarin",
          interaction: "Avoid leafy green vegetables (Vitamin K) as they can reduce effectiveness.",
          severity: "High",
          recommendation: "Maintain consistent Vitamin K intake and regular INR monitoring.",
        },
      ],
    };
  }

  async getSymptomHistory(): Promise<ApiResponse<any[]>> {
    return {
      success: true,
      data: [
        {
          date: "2025-07-15",
          symptoms: "Headache, fatigue",
          analysis: "Likely stress-related",
          severity: "Mild",
          resolved: true,
        },
        {
          date: "2025-07-10",
          symptoms: "Chest pain, shortness of breath",
          analysis: "Referred for cardiology evaluation",
          severity: "Moderate",
          resolved: false,
        },
        {
          date: "2025-06-20",
          symptoms: "Fever, cough, sore throat",
          analysis: "Common cold, advised rest and fluids",
          severity: "Mild",
          resolved: true,
        },
      ],
    };
  }

  async getUsers(params?: any): Promise<ApiResponse<any>> {
    return { success: true, data: { results: mockPatientUsers, count: mockPatientUsers.length } };
  }

  async getFacilities(params?: any): Promise<ApiResponse<any>> {
    return { success: true, data: { results: [], count: 0 } };
  }

  async getAuditLogs(params?: any): Promise<ApiResponse<any>> {
    return { success: true, data: { results: [], count: 0 } };
  }

  async getPendingVerifications(): Promise<ApiResponse<any>> {
    return { success: true, data: { results: [], count: 0 } };
  }

  async getRoleVerifications(): Promise<ApiResponse<any>> {
    return { success: true, data: { results: [], count: 0 } };
  }

  async getSystemStats(): Promise<ApiResponse<any>> {
    return {
      success: true,
      data: {
        totalUsers: mockPatientUsers.length,
        activeProviders: 1,
        registeredInstitutions: 1,
        dailyTransactions: 5,
        systemHealth: { database: 99, api: 100, security: 100 }
      }
    };
  }

  async deleteUser(userId: string | number): Promise<ApiResponse<any>> {
    return { success: true, message: "User deleted successfully" };
  }

  async approveInstitution(id: string | number): Promise<ApiResponse<any>> {
    return { success: true, message: "Institution approved" };
  }

  async rejectInstitution(id: string | number): Promise<ApiResponse<any>> {
    return { success: true, message: "Institution rejected" };
  }

  async bulkActivateUsers(userIds: (string | number)[]): Promise<ApiResponse<any>> {
    return { success: true, message: "Users activated" };
  }

  async bulkDeactivateUsers(userIds: (string | number)[]): Promise<ApiResponse<any>> {
    return { success: true, message: "Users deactivated" };
  }

  async bulkDeleteUsers(userIds: (string | number)[]): Promise<ApiResponse<any>> {
    return { success: true, message: "Users deleted" };
  }

  async exportUsers(filters?: any): Promise<ApiResponse<any>> {
    return { success: true, data: [] };
  }

  async exportAuditLogs(filters?: any): Promise<ApiResponse<any>> {
    return { success: true, data: [] };
  }

  async exportVerifications(filters?: any): Promise<ApiResponse<any>> {
    return { success: true, data: [] };
  }

  async exportSystemStats(filters?: any): Promise<ApiResponse<any>> {
    return { success: true, data: {} };
  }

  async approveVerification(requestId: number, data?: { notes?: string }): Promise<ApiResponse<any>> {
    return { success: true, message: "Verification approved" };
  }

  async rejectVerification(requestId: number, data?: { reason?: string; notes?: string }): Promise<ApiResponse<any>> {
    return { success: true, message: "Verification rejected" };
  }

  async createInstitution(data: any): Promise<ApiResponse<any>> {
    return { success: true, data: { id: "inst-1", ...data } };
  }

  async createUser(data: any): Promise<ApiResponse<any>> {
    return { success: true, data: { id: "usr-1", ...data } };
  }

  async updateUserProfile(data: any): Promise<ApiResponse<any>> {
    return { success: true, data: { ...mockDoctorUser, ...data } };
  }

  async createVisitRecord(data: any): Promise<ApiResponse<any>> {
    return { success: true, message: "Visit record created successfully" };
  }

  async getEmergencyAccesses(filters?: any): Promise<ApiResponse<any>> {
    return { success: true, data: { results: [], count: 0 } };
  }

  async request(endpoint: string, options?: RequestInit): Promise<ApiResponse<any>> {
    // Mock the request method for roleManagement.ts
    if (endpoint === '/api/users/roles/') {
      return this.getUserRoles();
    } else if (endpoint === '/api/users/current-role/') {
      // Simulate current role based on logged in user
      const lastLoggedInUser = localStorage.getItem('mockLoggedInUser');
      if (lastLoggedInUser === 'patient') {
        return { success: true, data: { current_role: "patient", role_data: { id: "patient", title: "Patient", is_primary: true, is_verified: true, route: "/patient/dashboard", assigned_date: new Date().toISOString() }, route: "/patient/dashboard" } };
      } else if (lastLoggedInUser === 'doctor') {
        return { success: true, data: { current_role: "doctor", role_data: { id: "doctor", title: "Doctor", is_primary: true, is_verified: true, route: "/dashboard/provider", assigned_date: new Date().toISOString() }, route: "/dashboard/provider" } };
      }
      return { success: false, error: "No current role found." };
    } else if (endpoint === '/api/users/switch-role/' && options?.method === 'POST') {
      const body = JSON.parse(options.body as string);
      const roleId = body.role;
      // Simulate role switch
      localStorage.setItem('mockLoggedInUser', roleId);
      const newRoleData = { id: roleId, title: roleId.charAt(0).toUpperCase() + roleId.slice(1), is_primary: true, is_verified: true, route: `/${roleId}/dashboard`, assigned_date: new Date().toISOString() };
      return { success: true, data: { message: `Switched to ${roleId} role`, current_role: roleId, role_data: newRoleData, route: newRoleData.route, access_token: "mock-new-token", refresh_token: "mock-new-refresh" } };
    }
    // Fallback for other requests not explicitly mocked
    return { success: false, error: `Mock API does not support: ${endpoint}` };
  }
}

export const mockApiService = new MockApiService();
