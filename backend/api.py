import json
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel


# ---------------------------------------------------------
# APP SETUP
# ---------------------------------------------------------

app = FastAPI(
    title="AI Emergency Healthcare Routing Assistant"
)

# Allow our frontend to communicate with this backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------
# HOSPITAL DATA
# ---------------------------------------------------------

DATA_FILE = Path(__file__).parent / "hospitals.json"


def load_hospitals():
    """Load hospital information from hospitals.json."""
    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


# ---------------------------------------------------------
# REQUEST MODELS
# ---------------------------------------------------------

class EmergencyRequest(BaseModel):
    service: str
    location: str


class CallerRequest(BaseModel):
    message: str


# ---------------------------------------------------------
# HOSPITAL MATCHING
# ---------------------------------------------------------

def find_suitable_hospitals(required_service, location):
    """
    Find hospitals that satisfy the routing requirements.

    Current prototype checks:
    1. Same location
    2. Emergency service available
    3. Required service available
    4. Relevant doctor is on duty
    5. Hospital data is fresh
    """

    hospitals = load_hospitals()
    matches = []

    required_service = required_service.lower().strip()
    location = location.lower().strip()

    for hospital in hospitals:

        same_location = (
            hospital["location"].lower() == location
        )

        emergency_available = hospital["emergency"]

        service_available = required_service in [
            service.lower()
            for service in hospital["services"]
        ]

        doctor_available = hospital["doctor_on_duty"]

        # Prototype freshness rule:
        # information updated within 15 minutes is considered fresh
        fresh_information = (
            hospital["last_updated_minutes"] <= 15
        )

        if (
            same_location
            and emergency_available
            and service_available
            and doctor_available
            and fresh_information
        ):
            matches.append(hospital)

    # Nearest suitable hospital first
    matches.sort(
        key=lambda hospital: hospital["distance_km"]
    )

    return matches


# ---------------------------------------------------------
# HOME ENDPOINT
# ---------------------------------------------------------

@app.get("/")
def home():
    return {
        "project": "AI Emergency Healthcare Routing Assistant",
        "status": "running"
    }


# ---------------------------------------------------------
# BASIC HOSPITAL SEARCH ENDPOINT
# ---------------------------------------------------------

@app.post("/find-hospital")
def find_hospital(request: EmergencyRequest):

    matches = find_suitable_hospitals(
        request.service,
        request.location
    )

    if not matches:
        return {
            "found": False,
            "message": "No suitable fresh registered facility found.",
            "human_confirmation_required": True
        }

    hospital = matches[0]

    return {
        "found": True,
        "hospital": hospital["name"],
        "location": hospital["location"],
        "service": request.service,
        "doctor": hospital["doctor"],
        "doctor_on_duty": hospital["doctor_on_duty"],
        "emergency": hospital["emergency"],
        "distance_km": hospital["distance_km"],
        "timing": hospital["timing"],
        "contact": hospital["contact"],
        "last_updated_minutes": hospital["last_updated_minutes"],
        "human_confirmation_required": True
    }


# ---------------------------------------------------------
# CALLER MESSAGE -> ROUTING ENDPOINT
# ---------------------------------------------------------

@app.post("/route-emergency")
def route_emergency(request: CallerRequest):

    # Convert the caller's sentence to lowercase
    message = request.message.lower().strip()

    # For our prototype, this endpoint is intended for emergency routing.
    emergency = True

    # -----------------------------------------------------
    # SERVICE DETECTION
    # -----------------------------------------------------

    if (
        "cardiac" in message
        or "cardiology" in message
        or "heart" in message
        or "chest pain" in message
    ):
        service = "cardiology"

    elif (
        "neurology" in message
        or "neurological" in message
        or "stroke" in message
        or "brain" in message
    ):
        service = "neurology"

    elif (
        "orthopedic" in message
        or "orthopaedic" in message
        or "fracture" in message
        or "accident" in message
        or "trauma" in message
    ):
        service = "orthopedics"

    elif (
        "dermatology" in message
        or "skin" in message
        or "rash" in message
    ):
        service = "dermatology"

    else:
        service = None

    # -----------------------------------------------------
    # LOCATION DETECTION
    # -----------------------------------------------------

    if "hyderabad" in message:
        location = "Hyderabad"

    elif "secunderabad" in message:
        location = "Secunderabad"

    else:
        location = None

    # -----------------------------------------------------
    # IF INFORMATION IS MISSING
    # -----------------------------------------------------

    if service is None or location is None:

        return {
            "found": False,
            "emergency": emergency,
            "service": service,
            "location": location,
            "clarification_needed": True,
            "message": (
                "Required service or location "
                "could not be identified."
            ),
            "human_confirmation_required": True
        }

    # -----------------------------------------------------
    # SEARCH HOSPITALS
    # -----------------------------------------------------

    matches = find_suitable_hospitals(
        service,
        location
    )

    # -----------------------------------------------------
    # NO MATCH
    # -----------------------------------------------------

    if not matches:

        return {
            "found": False,
            "emergency": emergency,
            "service": service,
            "location": location,
            "clarification_needed": False,
            "message": (
                "No suitable fresh registered "
                "facility found."
            ),
            "human_confirmation_required": True
        }

    # -----------------------------------------------------
    # BEST MATCH
    # -----------------------------------------------------

    hospital = matches[0]

    return {
        "found": True,
        "emergency": emergency,
        "service": service,
        "location": location,
        "hospital": hospital["name"],
        "doctor": hospital["doctor"],
        "doctor_on_duty": hospital["doctor_on_duty"],
        "emergency_available": hospital["emergency"],
        "distance_km": hospital["distance_km"],
        "timing": hospital["timing"],
        "contact": hospital["contact"],
        "last_updated_minutes": (
            hospital["last_updated_minutes"]
        ),
        "human_confirmation_required": True
    }

class HospitalUpdate(BaseModel):
    hospital_name: str
    doctor_on_duty: bool
    emergency: bool
    timing: str


@app.put("/update-hospital")
def update_hospital(update: HospitalUpdate):

    hospitals = load_hospitals()

    hospital_found = False

    for hospital in hospitals:

        if hospital["name"].lower() == update.hospital_name.lower():

            hospital["doctor_on_duty"] = update.doctor_on_duty
            hospital["emergency"] = update.emergency
            hospital["timing"] = update.timing

            # Mark the information as freshly updated
            hospital["last_updated_minutes"] = 0

            hospital_found = True
            break

    if not hospital_found:

        return {
            "success": False,
            "message": "Hospital not found."
        }

    # Save updated hospital data
    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(hospitals, file, indent=2)

    return {
        "success": True,
        "message": "Hospital information updated successfully.",
        "hospital": update.hospital_name
    }