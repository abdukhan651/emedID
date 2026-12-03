Base commit: 8b79582ea788affbac1d88cfc455abc027ec69e8

Feature: Prescription dispense ledger and refill control.

Public API contract
===================

Endpoint: POST /api/healthcare/prescriptions/{prescription_id}/dispense/

Authentication and authorization:
- Unauthenticated requests return HTTP 401 using the existing DRF authentication behavior.
- Authenticated users with an active pharmacist role or admin role may dispense.
- Authenticated users without pharmacist or admin role return HTTP 403 with:
  {"success": false, "error": "Only pharmacists and administrators can dispense prescriptions."}

Request JSON:
{
  "facility": <integer facility primary key>,
  "quantity_dispensed": <positive integer>,
  "dispensed_by_name": <non-empty string>,
  "batch_number": <non-empty string>,
  "notes": <optional string>
}

Successful response:
- HTTP 201
- Shape:
{
  "success": true,
  "data": {
    "prescription": {
      "id": "<uuid string>",
      "status": "active",
      "refills_remaining": <integer>,
      "dispense_count": <integer>,
      "last_dispensed_at": "<ISO-8601 datetime string>"
    },
    "dispense": {
      "id": <integer>,
      "prescription": "<uuid string>",
      "facility": <integer>,
      "facility_name": "<facility name>",
      "quantity_dispensed": <integer>,
      "dispensed_by": <integer actor id or null>,
      "dispensed_by_name": "<string>",
      "batch_number": "<string>",
      "notes": "<string>",
      "dispensed_at": "<ISO-8601 datetime string>"
    }
  }
}

Validation and error behavior:
- Unknown prescription id returns HTTP 404 using the existing ViewSet object lookup behavior.
- Missing facility returns HTTP 400 with a field error for "facility".
- Facility id that does not exist returns HTTP 400 with a field error for "facility".
- Missing quantity_dispensed returns HTTP 400 with a field error for "quantity_dispensed".
- quantity_dispensed <= 0 returns HTTP 400 with a field error for "quantity_dispensed".
- Missing or blank dispensed_by_name returns HTTP 400 with a field error for "dispensed_by_name".
- Missing or blank batch_number returns HTTP 400 with a field error for "batch_number".
- Prescription status other than "active" returns HTTP 400 with:
  {"success": false, "error": "Only active prescriptions can be dispensed."}
- Prescription expiry_date before the current date returns HTTP 400 with:
  {"success": false, "error": "Expired prescriptions cannot be dispensed."}
- Prescription refills_remaining <= 0 returns HTTP 400 with:
  {"success": false, "error": "No refills remaining for this prescription."}
- Duplicate prescription, facility, and batch_number submissions return HTTP 409 with:
  {"success": false, "error": "This prescription batch has already been dispensed at this facility."}

State changes:
- A successful dispense creates one durable dispense event.
- A successful dispense decrements prescription.refills_remaining by exactly 1.
- The successful response after the final refill is allowed and shows refills_remaining as 0.
- A later dispense attempt against that exhausted prescription returns HTTP 400 and creates no event.
- Duplicate submissions must not decrement refills_remaining and must not create another event.

Prescription serializer contract:
- Existing prescription list/detail responses include:
  "dispense_count": <integer>
  "last_dispensed_at": "<ISO-8601 datetime string or null>"
  "dispense_history": [<dispense objects newest first>]
- Each dispense_history item uses the same dispense object shape listed in the POST success response.

Endpoint: GET /api/healthcare/prescriptions/dispense-history/

Authentication and authorization:
- Unauthenticated requests return HTTP 401 using the existing DRF authentication behavior.
- Patients receive only dispense events for their own prescriptions.
- Pharmacists and admins may request all dispense events, or filter by patient profile id with ?patient_id=<id>.
- Other authenticated roles return HTTP 403 with:
  {"success": false, "error": "Only patients, pharmacists, and administrators can view dispense history."}

Successful response:
- HTTP 200
- Shape:
{
  "success": true,
  "data": [
    {
      "id": <integer>,
      "prescription": "<uuid string>",
      "medication_name": "<string>",
      "facility": <integer>,
      "facility_name": "<facility name>",
      "quantity_dispensed": <integer>,
      "dispensed_by": <integer actor id or null>,
      "dispensed_by_name": "<string>",
      "batch_number": "<string>",
      "notes": "<string>",
      "dispensed_at": "<ISO-8601 datetime string>"
    }
  ],
  "count": <integer>
}

Ordering:
- dispense_history arrays are ordered newest first by dispensed_at.
- The dispense-history endpoint returns events newest first by dispensed_at.
Endpoint: GET /api/healthcare/prescriptions/dispense-summary/

Authentication and authorization:
- Unauthenticated requests return HTTP 401 using the existing DRF authentication behavior.
- Pharmacists and admins may view summary data.
- Other authenticated roles return HTTP 403 with:
  {"success": false, "error": "Only pharmacists and administrators can view dispense summaries."}

Query parameters:
- Optional facility_id limits dispense events and low-refill prescription calculations to one facility.
- Optional patient_id limits dispense events and low-refill prescription calculations to one patient profile.

Successful response:
- HTTP 200
- Shape:
{
  "success": true,
  "data": {
    "total_dispenses": <integer>,
    "total_quantity_dispensed": <integer>,
    "unique_prescriptions_dispensed": <integer>,
    "unique_patients_served": <integer>,
    "low_refill_prescriptions": [
      {
        "id": "<uuid string>",
        "patient": <integer patient profile id>,
        "patient_name": "<string>",
        "medication_name": "<string>",
        "refills_remaining": <integer>,
        "status": "active"
      }
    ],
    "recent_batches": [
      {
        "batch_number": "<string>",
        "facility": <integer>,
        "facility_name": "<facility name>",
        "dispensed_at": "<ISO-8601 datetime string>"
      }
    ]
  }
}

Summary rules:
- low_refill_prescriptions includes active prescriptions with refills_remaining in [0, 1].
- low_refill_prescriptions is ordered by refills_remaining ascending, then medication_name ascending.
- recent_batches contains at most five dispense events, newest first.
- total_quantity_dispensed is 0 when no dispense events match the filters.

Service contract
================

Public callable:
PrescriptionDispenseService.get_dispense_summary(*, facility=None, patient=None)

Return shape:
{
  "total_dispenses": <integer>,
  "total_quantity_dispensed": <integer>,
  "unique_prescriptions_dispensed": <integer>,
  "unique_patients_served": <integer>,
  "low_refill_prescriptions": <list of low refill dicts>,
  "recent_batches": <list of recent batch dicts>
}
Public callable:
PrescriptionDispenseService.dispense_prescription(
    prescription,
    *,
    facility,
    quantity_dispensed,
    dispensed_by_name,
    batch_number,
    notes="",
    actor=None
)

Return shape:
{
  "prescription": <Prescription instance after decrement>,
  "dispense": <PrescriptionDispense instance>,
  "refills_remaining": <integer>,
  "dispense_count": <integer>
}

Service errors:
- Raises django.core.exceptions.ValidationError with message "Only active prescriptions can be dispensed." for inactive status.
- Raises django.core.exceptions.ValidationError with message "Expired prescriptions cannot be dispensed." for expired prescriptions.
- Raises django.core.exceptions.ValidationError with message "No refills remaining for this prescription." for exhausted prescriptions.
- Raises django.core.exceptions.ValidationError with message "Quantity dispensed must be a positive integer." for non-positive quantity.
- Raises django.core.exceptions.ValidationError with message "Dispensed by name is required." for blank dispensed_by_name.
- Raises django.core.exceptions.ValidationError with message "Batch number is required." for blank batch_number.
- Raises PrescriptionDispenseService.DuplicateDispenseError with message "This prescription batch has already been dispensed at this facility." for duplicate prescription, facility, and batch_number.
