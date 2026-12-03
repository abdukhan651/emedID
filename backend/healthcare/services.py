import json
import random
from datetime import datetime, timedelta
from typing import Dict, Optional, Any
from django.utils import timezone
from django.db import IntegrityError, transaction
from django.db.models import Q
from django.db.models import Sum, Count
from .models import Patient, HealthMetric, SymptomLog, EmergencyPlan, EmergencyContact, HealthcareFacility
from .models import Prescription, PrescriptionDispense
from django.conf import settings
from django.core.exceptions import ValidationError

class AIHealthService:
    """Service for AI-powered health analysis and recommendations"""
    
    def __init__(self):
        self.symptom_database = {
            'headache': {
                'possible_conditions': ['Tension headache', 'Migraine', 'Sinusitis', 'Dehydration'],
                'severity_levels': {
                    1: 'Mild - likely tension headache',
                    2: 'Moderate - may need pain relief',
                    3: 'Severe - consider medical attention',
                    4: 'Very severe - seek immediate care',
                    5: 'Critical - emergency care needed'
                }
            },
            'fever': {
                'possible_conditions': ['Viral infection', 'Bacterial infection', 'COVID-19', 'Flu'],
                'severity_levels': {
                    1: 'Low-grade fever - monitor',
                    2: 'Moderate fever - consider medication',
                    3: 'High fever - medical attention needed',
                    4: 'Very high fever - urgent care',
                    5: 'Critical fever - emergency care'
                }
            },
            'fatigue': {
                'possible_conditions': ['Stress', 'Anemia', 'Sleep disorder', 'Chronic fatigue'],
                'severity_levels': {
                    1: 'Mild fatigue - rest recommended',
                    2: 'Moderate fatigue - lifestyle changes needed',
                    3: 'Severe fatigue - medical evaluation',
                    4: 'Very severe fatigue - specialist consultation',
                    5: 'Critical fatigue - immediate medical attention'
                }
            },
            'cough': {
                'possible_conditions': ['Common cold', 'Bronchitis', 'Pneumonia', 'Allergies'],
                'severity_levels': {
                    1: 'Mild cough - home remedies',
                    2: 'Moderate cough - over-the-counter medication',
                    3: 'Severe cough - medical evaluation',
                    4: 'Very severe cough - urgent care',
                    5: 'Critical cough - emergency care'
                }
            }
        }
    
    def analyze_symptoms(self, symptoms_data):
        """Analyze symptoms and provide AI recommendations"""
        symptoms = symptoms_data.get('symptoms', [])
        severity = symptoms_data.get('severity', 1)
        
        # Analyze each symptom
        possible_conditions = []
        severity_assessments = []
        
        for symptom in symptoms:
            if symptom.lower() in self.symptom_database:
                symptom_info = self.symptom_database[symptom.lower()]
                possible_conditions.extend(symptom_info['possible_conditions'])
                severity_assessments.append(symptom_info['severity_levels'].get(severity, 'Monitor symptoms'))
        
        # Remove duplicates
        possible_conditions = list(set(possible_conditions))
        
        # Determine if urgent care is needed
        urgent_care_needed = severity >= 4 or any('emergency' in assessment.lower() for assessment in severity_assessments)
        
        # Generate recommendations
        recommendations = self._generate_recommendations(symptoms, severity, possible_conditions)
        
        # Calculate confidence score (mock implementation)
        confidence_score = min(0.95, 0.7 + (len(symptoms) * 0.05) + (severity * 0.02))
        
        return {
            'possible_conditions': possible_conditions,
            'severity_assessment': severity_assessments[0] if severity_assessments else 'Monitor symptoms',
            'recommendations': recommendations,
            'urgent_care_needed': urgent_care_needed,
            'follow_up_required': severity >= 3,
            'confidence_score': round(confidence_score, 2)
        }
    
    def _generate_recommendations(self, symptoms, severity, conditions):
        """Generate personalized health recommendations"""
        recommendations = []
        
        # General recommendations based on severity
        if severity <= 2:
            recommendations.extend([
                'Rest and stay hydrated',
                'Monitor symptoms for 24-48 hours',
                'Consider over-the-counter medications if needed'
            ])
        elif severity == 3:
            recommendations.extend([
                'Schedule a doctor appointment within 24-48 hours',
                'Continue monitoring symptoms',
                'Avoid strenuous activities'
            ])
        else:
            recommendations.extend([
                'Seek immediate medical attention',
                'Do not delay treatment',
                'Have someone accompany you to medical facility'
            ])
        
        # Symptom-specific recommendations
        if 'fever' in [s.lower() for s in symptoms]:
            recommendations.append('Monitor temperature every 4 hours')
            recommendations.append('Stay hydrated and rest')
        
        if 'headache' in [s.lower() for s in symptoms]:
            recommendations.append('Avoid bright lights and loud noises')
            recommendations.append('Consider pain relief medication')
        
        if 'cough' in [s.lower() for s in symptoms]:
            recommendations.append('Use honey or cough drops for relief')
            recommendations.append('Avoid smoking and second-hand smoke')
        
        return recommendations
    
    def get_health_recommendations(self, patient):
        """Get personalized health recommendations for a patient"""
        recommendations = []
        
        # Get recent health metrics
        recent_metrics = HealthMetric.objects.filter(
            patient=patient,
            measured_at__gte=timezone.now() - timedelta(days=30)
        ).order_by('-measured_at')
        
        # Analyze blood pressure
        bp_metrics = recent_metrics.filter(metric_type='blood_pressure')
        if bp_metrics.exists():
            latest_bp = bp_metrics.first()
            if latest_bp.systolic and latest_bp.diastolic:
                if latest_bp.systolic > 140 or latest_bp.diastolic > 90:
                    recommendations.append({
                        'category': 'Cardiovascular',
                        'title': 'High Blood Pressure Management',
                        'description': 'Your blood pressure is elevated. Consider lifestyle changes.',
                        'priority': 'High',
                        'impact': 'Reduce risk of heart disease and stroke',
                        'actionable_steps': [
                            'Reduce sodium intake to less than 2,300mg daily',
                            'Exercise for 30 minutes most days',
                            'Monitor blood pressure weekly',
                            'Consider stress management techniques'
                        ]
                    })
        
        # Analyze weight trends
        weight_metrics = recent_metrics.filter(metric_type='weight')
        if weight_metrics.count() >= 2:
            recent_weight = weight_metrics.first().value
            older_weight = weight_metrics.last().value
            if recent_weight and older_weight:
                weight_change = float(recent_weight) - float(older_weight)
                if abs(weight_change) > 2:  # More than 2kg change
                    recommendations.append({
                        'category': 'Lifestyle',
                        'title': 'Weight Management',
                        'description': f'Significant weight change detected ({weight_change:.1f}kg)',
                        'priority': 'Medium',
                        'impact': 'Maintain healthy weight for overall health',
                        'actionable_steps': [
                            'Consult with healthcare provider about weight changes',
                            'Review diet and exercise routine',
                            'Monitor weight weekly'
                        ]
                    })
        
        # General health recommendations
        recommendations.extend([
            {
                'category': 'Preventive',
                'title': 'Regular Health Check-ups',
                'description': 'Schedule annual physical examination',
                'priority': 'Medium',
                'impact': 'Early detection of health issues',
                'actionable_steps': ['Schedule appointment with primary care physician']
            },
            {
                'category': 'Lifestyle',
                'title': 'Physical Activity',
                'description': 'Aim for 150 minutes of moderate exercise per week',
                'priority': 'High',
                'impact': 'Improve cardiovascular health and overall fitness',
                'actionable_steps': [
                    'Start with 30 minutes of walking daily',
                    'Gradually increase intensity',
                    'Include strength training 2-3 times per week'
                ]
            }
        ])
        
        return recommendations
    
    def check_medication_interactions(self, medications):
        """Check for potential medication interactions"""
        # Mock medication interaction database
        interaction_database = {
            'aspirin': {
                'warfarin': {
                    'interaction': 'Increased bleeding risk',
                    'severity': 'High',
                    'recommendation': 'Avoid combination, consult doctor',
                    'contraindicated': True
                },
                'ibuprofen': {
                    'interaction': 'Increased stomach irritation risk',
                    'severity': 'Medium',
                    'recommendation': 'Take with food, monitor for side effects',
                    'contraindicated': False
                }
            },
            'lisinopril': {
                'ibuprofen': {
                    'interaction': 'May reduce blood pressure control',
                    'severity': 'Medium',
                    'recommendation': 'Monitor blood pressure closely',
                    'contraindicated': False
                }
            }
        }
        
        interactions = []
        
        # Check for interactions between medications
        for i, med1 in enumerate(medications):
            for j, med2 in enumerate(medications[i+1:], i+1):
                med1_lower = med1.lower()
                med2_lower = med2.lower()
                
                # Check if interaction exists
                if med1_lower in interaction_database and med2_lower in interaction_database[med1_lower]:
                    interaction = interaction_database[med1_lower][med2_lower]
                    interactions.append({
                        'medication': f"{med1} + {med2}",
                        'interaction': interaction['interaction'],
                        'severity': interaction['severity'],
                        'recommendation': interaction['recommendation'],
                        'contraindicated': interaction['contraindicated']
                    })
        
        # If no interactions found
        if not interactions:
            interactions.append({
                'medication': 'All medications',
                'interaction': 'No significant interactions detected',
                'severity': 'None',
                'recommendation': 'Safe to continue current medication regimen',
                'contraindicated': False
            })
        
        return interactions

class PrescriptionDispenseService:
    """Public service for validating and recording pharmacy dispenses."""

    class DuplicateDispenseError(Exception):
        pass

    @staticmethod
    def dispense_prescription(
        prescription,
        *,
        facility,
        quantity_dispensed,
        dispensed_by_name,
        batch_number,
        notes='',
        actor=None,
    ):
        PrescriptionDispenseService._validate_input(
            prescription=prescription,
            quantity_dispensed=quantity_dispensed,
            dispensed_by_name=dispensed_by_name,
            batch_number=batch_number,
        )

        try:
            with transaction.atomic():
                locked_prescription = Prescription.objects.select_for_update().get(pk=prescription.pk)
                PrescriptionDispenseService._validate_prescription_state(locked_prescription)

                if PrescriptionDispense.objects.filter(
                    prescription=locked_prescription,
                    facility=facility,
                    batch_number=batch_number.strip(),
                ).exists():
                    raise PrescriptionDispenseService.DuplicateDispenseError(
                        'This prescription batch has already been dispensed at this facility.'
                    )

                dispense = PrescriptionDispense.objects.create(
                    prescription=locked_prescription,
                    facility=facility,
                    quantity_dispensed=quantity_dispensed,
                    dispensed_by=actor,
                    dispensed_by_name=dispensed_by_name.strip(),
                    batch_number=batch_number.strip(),
                    notes=notes or '',
                )
                locked_prescription.refills_remaining -= 1
                locked_prescription.save(update_fields=['refills_remaining', 'updated_at'])
        except IntegrityError as exc:
            raise PrescriptionDispenseService.DuplicateDispenseError(
                'This prescription batch has already been dispensed at this facility.'
            ) from exc

        return {
            'prescription': locked_prescription,
            'dispense': dispense,
            'refills_remaining': locked_prescription.refills_remaining,
            'dispense_count': locked_prescription.dispenses.count(),
        }

    @staticmethod
    def get_dispense_summary(*, facility=None, patient=None):
        dispenses = PrescriptionDispense.objects.select_related(
            'prescription', 'prescription__patient', 'prescription__patient__user', 'facility'
        )
        prescriptions = Prescription.objects.select_related('patient', 'patient__user')

        if facility is not None:
            dispenses = dispenses.filter(facility=facility)
            prescriptions = prescriptions.filter(dispenses__facility=facility)
        if patient is not None:
            dispenses = dispenses.filter(prescription__patient=patient)
            prescriptions = prescriptions.filter(patient=patient)

        aggregate = dispenses.aggregate(
            total_quantity_dispensed=Sum('quantity_dispensed'),
            unique_prescriptions_dispensed=Count('prescription', distinct=True),
            unique_patients_served=Count('prescription__patient', distinct=True),
        )

        low_refill_prescriptions = []
        low_refill_queryset = prescriptions.filter(
            status='active',
            refills_remaining__in=[0, 1],
        ).distinct().order_by('refills_remaining', 'medication_name')
        for item in low_refill_queryset:
            low_refill_prescriptions.append({
                'id': str(item.id),
                'patient': item.patient_id,
                'patient_name': item.patient.user.get_full_name(),
                'medication_name': item.medication_name,
                'refills_remaining': item.refills_remaining,
                'status': item.status,
            })

        recent_batches = []
        for dispense in dispenses.order_by('-dispensed_at', '-id')[:5]:
            recent_batches.append({
                'batch_number': dispense.batch_number,
                'facility': dispense.facility_id,
                'facility_name': dispense.facility.name,
                'dispensed_at': dispense.dispensed_at.isoformat(),
            })

        return {
            'total_dispenses': dispenses.count(),
            'total_quantity_dispensed': aggregate['total_quantity_dispensed'] or 0,
            'unique_prescriptions_dispensed': aggregate['unique_prescriptions_dispensed'],
            'unique_patients_served': aggregate['unique_patients_served'],
            'low_refill_prescriptions': low_refill_prescriptions,
            'recent_batches': recent_batches,
        }
    @staticmethod
    def _validate_input(prescription, quantity_dispensed, dispensed_by_name, batch_number):
        if prescription is None:
            raise ValidationError('Prescription is required.')
        if quantity_dispensed <= 0:
            raise ValidationError('Quantity dispensed must be a positive integer.')
        if not dispensed_by_name or not dispensed_by_name.strip():
            raise ValidationError('Dispensed by name is required.')
        if not batch_number or not batch_number.strip():
            raise ValidationError('Batch number is required.')
        PrescriptionDispenseService._validate_prescription_state(prescription)

    @staticmethod
    def _validate_prescription_state(prescription):
        if prescription.status != 'active':
            raise ValidationError('Only active prescriptions can be dispensed.')
        if prescription.expiry_date and prescription.expiry_date < timezone.now().date():
            raise ValidationError('Expired prescriptions cannot be dispensed.')
        if prescription.refills_remaining <= 0:
            raise ValidationError('No refills remaining for this prescription.')
class EmergencyService:
    """Service for emergency-related functionality"""
    
    def get_emergency_contacts(self, patient):
        """Get emergency contacts for a patient"""
        return EmergencyContact.objects.filter(patient=patient, is_primary=True)
    
    def create_emergency_alert(self, patient, alert_type, description):
        """Create emergency alert"""
        # In a real implementation, this would send notifications
        # to emergency contacts and healthcare providers
        
        alert_data = {
            'patient_id': patient.id,
            'patient_name': patient.user.get_full_name(),
            'alert_type': alert_type,
            'description': description,
            'timestamp': timezone.now(),
            'location': 'GPS coordinates would be here',
            'emergency_contacts': list(self.get_emergency_contacts(patient).values())
        }
        
        return alert_data
    
    def get_emergency_plan(self, patient):
        """Get emergency plan for a patient"""
        try:
            return EmergencyPlan.objects.get(patient=patient)
        except EmergencyPlan.DoesNotExist:
            return None

# AuditService moved to users app to avoid conflicts

class OfflineSyncService:
    """Service for offline data synchronization"""
    
    def get_pending_changes(self, user):
        """Get changes that need to be synced"""
        # In a real implementation, this would track offline changes
        # and sync them when connection is restored
        return {
            'pending_uploads': [],
            'pending_downloads': [],
            'last_sync': timezone.now()
        }
    
    def sync_data(self, user, changes):
        """Sync offline changes with server"""
        # Process offline changes and update server
        synced_items = []
        
        for change in changes:
            # Process each change based on type
            if change['type'] == 'health_metric':
                # Sync health metric
                pass
            elif change['type'] == 'symptom_log':
                # Sync symptom log
                pass
        
        return {
            'synced_items': synced_items,
            'sync_timestamp': timezone.now()
        }

class ConsentService:
    """Service for managing patient consent"""
    
    @staticmethod
    def check_consent(patient, consent_type):
        """Check if patient has given consent for specific action"""
        if consent_type == 'data_sharing':
            return patient.data_sharing_consent
        elif consent_type == 'emergency_access':
            return patient.emergency_access_consent
        return False
    
    @staticmethod
    def grant_consent(patient, consent_type, granted_by=None):
        """Grant consent for specific action"""
        if consent_type == 'data_sharing':
            patient.data_sharing_consent = True
        elif consent_type == 'emergency_access':
            patient.emergency_access_consent = True
        
        patient.save()
        
        # Log consent action - moved to users app
        pass
    
    @staticmethod
    def revoke_consent(patient, consent_type, revoked_by=None):
        """Revoke consent for specific action"""
        if consent_type == 'data_sharing':
            patient.data_sharing_consent = False
        elif consent_type == 'emergency_access':
            patient.emergency_access_consent = False
        
        patient.save()
        
        # Log consent revocation - moved to users app
        pass 

class FaydaQRService:
    """Service for parsing and validating Fayda ID card QR codes"""
    
    @staticmethod
    def parse_fayda_qr(qr_data: str) -> Dict[str, Any]:
        """
        Parse existing Fayda ID card QR code
        Expected format: Fayda://{fayda_id}/{name}/{other_info}/{timestamp}
        """
        try:
            # Remove any whitespace and validate format
            qr_data = qr_data.strip()
            
            # Check if it's a Fayda QR code
            if not qr_data.startswith('Fayda://'):
                raise ValidationError("Invalid Fayda QR code format")
            
            # Parse the QR data
            parts = qr_data.replace('Fayda://', '').split('/')
            
            if len(parts) < 4:
                raise ValidationError("Incomplete Fayda QR code data")
            
            fayda_id = parts[0]
            name = parts[1]
            other_info = parts[2]
            timestamp = parts[3]
            
            # Validate Fayda ID format (allow alphanumeric)
            if not fayda_id or not fayda_id.strip():
                raise ValidationError("Invalid Fayda ID format")
            
            # Parse timestamp
            try:
                qr_timestamp = datetime.fromisoformat(timestamp.replace('T', ' '))
            except ValueError:
                raise ValidationError("Invalid timestamp in QR code")
            
            return {
                'fayda_id': fayda_id,
                'name': name,
                'other_info': other_info,
                'timestamp': qr_timestamp,
                'qr_data': qr_data
            }
            
        except Exception as e:
            raise ValidationError(f"Failed to parse Fayda QR code: {str(e)}")
    
    @staticmethod
    def validate_fayda_id(identifier: str) -> bool:
        """Check if Fayda ID or eMedID is valid and active"""
        try:
            if not identifier or not identifier.strip():
                return False
            
            from users.models import User
            try:
                # Try to find by fayda_id first
                user = User.objects.get(fayda_id=identifier.strip())
                return user.is_active
            except User.DoesNotExist:
                try:
                    # If not found by fayda_id, try by emed_id
                    user = User.objects.get(emed_id=identifier.strip())
                    return user.is_active
                except User.DoesNotExist:
                    return False
                
        except Exception:
            return False
    
    @staticmethod
    def get_patient_by_fayda_id(identifier: str) -> Optional[Patient]:
        """Get patient by Fayda ID or eMedID"""
        try:
            from users.models import User
            try:
                user = User.objects.get(fayda_id=identifier)
            except User.DoesNotExist:
                user = User.objects.get(emed_id=identifier)
            return user.patient_profile
        except (User.DoesNotExist, AttributeError):
            return None
    
    @staticmethod
    def check_emergency_consent(patient: Patient) -> bool:
        """Check if patient has enabled emergency access"""
        try:
            # Check emergency plan consent
            if hasattr(patient, 'emergency_plan'):
                return patient.emergency_plan.allow_emergency_access
            return False
        except Exception:
            return False 