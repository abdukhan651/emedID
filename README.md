# eMedID — Fayda-Linked Portable Health Records System

> 🩺 Empowering equitable, secure, and accessible healthcare for all Ethiopians through digital identity

## 🚀 Contributors

- **Abdrehim Shemsu** -**email** **abdukhan651@gmail.com**
- **Efrem Alemnew**
- **Abdlhamid Heyredin**

## 📘 Project Synopsis

### ✅ Problem Statement

In Ethiopia, especially in rural areas, millions of people lack portable, consistent medical records. This leads to:

- **Fragmented care**
- **Duplicate testing**
- **Treatment delays**
- **Poor visibility into patient history**

In emergencies, responders often have no access to vital health information. Health workers are overburdened with paper-based systems, and patients must verbally recount incomplete histories at each clinic.

### 💡 Planned Solution

eMedID is a Fayda-integrated digital health record system that gives every Ethiopian citizen a secure, portable, and consent-based medical profile. By linking patient data to their Fayda digital identity, the platform ensures continuity of care, prevents fraud, and empowers both patients and providers.

**eMedID will:**

- Link patient records to Fayda ID (biometric or OIDC-based auth)
- Store medical history, treatments, allergies, vaccinations, lab results
- Work offline for rural health workers and sync when online
- Allow controlled access by hospitals, pharmacies, and first responders
- Provide audit logs and security via encrypted records
- Be accessible via mobile, tablet, and web for wide reach

### 🔐 Fayda's Role

Fayda acts as the digital trust layer:

- Verifies patient identity securely (biometric or ID-based)
- Ensures records are unique and not duplicated
- Enables cross-clinic visibility and accurate record-keeping
- Provides OpenID Connect integration via VeriFayda

## 🛠️ Tech Stack

| Layer | Technology |
|-------|------------|
| **Frontend** | React (Tailwind or Ant Design) |
| **Backend** | Django |
| **Database** | PostgreSQL |
| **Identity** | Fayda OIDC (VeriFayda) |
| **Auth & API** | JWT, Role-based Access Control |
| **Hosting** | GitHub + (TBD: Render/Railway) |
| **Dev Tools** | Postman, GitHub Projects, Docker |

## ✨ Key Features

| Feature | Description |
|---------|-------------|
| **Fayda-Based Login** | Patients, clinics, and pharmacies authenticate securely using biometric or ID number via VeriFayda (OIDC) |
| **Unified Health Records** | Stores medical history: diagnoses, prescriptions, chronic conditions, lab results, and vaccinations |
| **Emergency Mode** | View critical info (e.g., allergies, blood type) via fingerprint during emergencies |
| **Offline Mode** | Health extension workers in rural areas can use the app offline and sync later |
| **Consent-Based Access** | Patients control who can view/edit their data; clinics/pharmacies request access |
| **Pharmacy View** | Pharmacists verify prescriptions digitally to avoid overmedication or fraud |
| **Audit Trail** | Logs of all access and changes tied to user and timestamp for transparency |

## 🎯 Expected Project Outcomes

### 🚑 For Patients

- **Ownership of personal health records**
- **Better diagnosis and reduced repeat testing**
- **Trusted access to services across facilities and regions**

### 🏥 For Healthcare Providers

- **Accurate patient history leads to better care**
- **Less reliance on paper — improved efficiency**
- **Easier data sharing between rural and urban clinics**

### 💊 For Pharmacies

- **Validate prescriptions digitally**
- **Reduce risk of drug abuse or duplication**

## 🌍 National-Level Impact for Ethiopia 🇪🇹

| Area | Impact |
|------|--------|
| **Digital Health Equity** | Rural populations gain the same level of health record continuity as urban residents |
| **Public Health Insights** | Aggregated anonymized data can support disease tracking, immunization coverage, and resource planning |
| **Disaster Response** | Emergency responders can identify patients and access their critical data instantly |
| **Fayda Integration Use Case** | Strengthens trust and adoption of Fayda as the core national digital identity across sectors |
| **Platform for Growth** | Can evolve into a digital immunization card, chronic illness passport, or health insurance enrollment tool |

## 🚀 Why eMedID is the Right Project for Ethiopia

- 🌾 **Rural-friendly by design** (offline mode, mobile-first)
- 🆔 **Leverages existing infrastructure** (Fayda national ID)
- 🧑‍⚕️ **Supports health workers** at the frontlines of service delivery
- 📊 **Enables data-driven policy-making**
- 🔒 **Protects privacy & consent**, respecting Ethiopian values and norms

## 🛠️ Installation and Deployment

### 📋 Prerequisites

Before you begin, ensure you have the following installed on your system:

- **Python 3.12+** (recommended) or Python 3.11+
- **Node.js 18+** and **pnpm** (for frontend)
- **Git** for version control
- **PostgreSQL** (for production database)
- **Docker** (optional, for containerized deployment)

### 🚀 Quick Start

#### 1. Clone the Repository
```bash
git clone <repository-url>
cd eMedID
```

#### 2. Backend Setup

**Navigate to backend directory:**
```bash
cd backend
```

**Create and activate virtual environment:**
```bash
# Windows
py -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

**Install Python dependencies:**
```bash
pip install -r requirements.txt
```

**Set up environment variables:**
```bash
# Create .env file
cp .env.example .env
# Edit .env with your configuration
```

**Run database migrations:**
```bash
python manage.py makemigrations
python manage.py migrate
```

**Create superuser:**
```bash
python manage.py createsuperuser
```

**Start the backend server:**
```bash
python manage.py runserver
```

The backend API will be available at `http://localhost:8000`

#### 3. Frontend Setup

**Navigate to frontend directory:**
```bash
cd ../frontend
```

**Install Node.js dependencies:**
```bash
pnpm install
```

**Start the development server:**
```bash
pnpm dev
```

The frontend will be available at `http://localhost:3000`

### 🔧 Development Environment

#### Backend Development
```bash
# Run backend with auto-reload
cd backend
python manage.py runserver

# Run tests
python manage.py test

# Check for linting issues
python -m flake8
```

#### Frontend Development
```bash
# Run frontend with hot reload
cd frontend
pnpm dev

# Build for production
pnpm build

# Run tests
pnpm test
```

