import json
from pathlib import Path

from fastapi import FastAPI
from pydantic import BaseModel


app = FastAPI(title="AI Emergency Healthcare Routing Assistant")

DATA_FILE = Path(__file__).parent / "hospitals.json"


class EmergencyRequest(BaseModel):
    service: str
    location: str


def load_hospitals():
    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def find_suitable_hospitals(required_service, location):
    hospitals = load_hospitals()
    matches = []

    required_service = required_service.lower().strip()
    location = location.lower().strip()

    for hospital in hospitals:
        same_location = hospital["location"].lower() == location

        emergency_available = hospital["emergency"]

        service_available = required_service in [
            service.lower()
            for service in hospital["services"]
        ]

        doctor_available = hospital["doctor_on_duty"]

        fresh_information = hospital["last_updated_minutes"] <= 15

        if (
            same_location
            and emergency_available
            and service_available
            and doctor_available
            and fresh_information
        ):
            matches.append(hospital)

    matches.sort(key=lambda hospital: hospital["distance_km"])

    return matches


@app.get("/")
def home():
    return {
        "project": "AI Emergency Healthcare Routing Assistant",
        "status": "running"
    }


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