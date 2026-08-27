import json
import re
from pathlib import Path
from typing import Optional

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel


# =========================================================
# APPLICATION
# =========================================================

app = FastAPI(
    title="AI Emergency Healthcare Routing Assistant"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =========================================================
# DATABASE
# =========================================================

DATA_FILE = Path(__file__).parent / "hospitals.json"


def load_hospitals():
    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


# =========================================================
# REQUEST MODELS
# =========================================================

class EmergencyRequest(BaseModel):
    service: str
    location: str


class CallerRequest(BaseModel):
    message: str


class HospitalUpdate(BaseModel):
    hospital_name: str
    doctor_on_duty: bool
    emergency: bool
    timing: str


# =========================================================
# TEXT NORMALIZATION
# =========================================================

def normalize_text(text: str) -> str:
    text = text.lower().strip()
    text = text.replace("’", "'")
    text = re.sub(r"[^a-z0-9\s']", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text


# =========================================================
# LOCATION UNDERSTANDING
# =========================================================

LOCATION_ALIASES = {
    "hyderabad": "Hyderabad",
    "secunderabad": "Secunderabad",
}


def detect_location(text: str) -> Optional[str]:
    text = normalize_text(text)

    for phrase, location in LOCATION_ALIASES.items():
        if phrase in text:
            return location

    return None


# =========================================================
# SPECIALTY UNDERSTANDING
# =========================================================

SPECIALTY_PATTERNS = {

    "cardiology": [
        "cardiology",
        "cardiologist",
        "cardiac",
        "heart problem",
        "heart issue",
        "heart attack",
        "chest pain",
        "chest pressure",
        "pain in chest",
        "pressure in chest",
        "tightness in chest",
        "racing heart",
        "irregular heartbeat",
        "palpitations",
        "shortness of breath",
        "difficulty breathing",
        "breathing difficulty",
        "breathlessness",
    ],

    "neurology": [
        "neurology",
        "neurologist",
        "neurological",
        "neuron problem",
        "neurons problem",
        "brain problem",
        "brain issue",
        "stroke",
        "paralysis",
        "paralyzed",
        "paralysed",
        "one side weakness",
        "weakness on one side",
        "weakness in one side",
        "one side is weak",
        "cannot speak",
        "can't speak",
        "unable to speak",
        "cannot talk",
        "can't talk",
        "unable to talk",
        "speech problem",
        "speech difficulty",
        "difficulty speaking",
        "difficulty talking",
        "slurred speech",
        "seizure",
        "seizures",
        "convulsion",
        "sudden confusion",
        "sudden dizziness",
        "loss of consciousness",
    ],

    "orthopedics": [
        "orthopedic",
        "orthopaedic",
        "orthopedics",
        "orthopaedics",
        "orthopedic doctor",
        "bone doctor",
        "bone specialist",
        "leg pain",
        "pain in leg",
        "severe leg pain",
        "bad leg pain",
        "leg injury",
        "injury to leg",
        "injured leg",
        "hurt leg",
        "hurt her leg",
        "hurt his leg",
        "leg problem",
        "leg issue",
        "problem with leg",
        "issue with leg",
        "arm pain",
        "pain in arm",
        "arm injury",
        "injured arm",
        "hurt arm",
        "bone pain",
        "broken bone",
        "broken leg",
        "broken arm",
        "bone injury",
        "fracture",
        "fractured",
        "joint pain",
        "joint injury",
        "knee pain",
        "knee injury",
        "ankle pain",
        "ankle injury",
        "shoulder pain",
        "shoulder injury",
        "hip pain",
        "hip injury",
        "dislocation",
        "dislocated",
        "sprain",
        "sprained",
        "cannot walk",
        "can't walk",
        "unable to walk",
        "cannot put weight",
        "can't put weight",
        "unable to put weight",
        "fall",
        "fell",
        "fell down",
        "fallen",
        "fallen down",
        "slipped",
        "slipped and fell",
        "fell from stairs",
        "fell off",
    ],

    "general trauma": [
        "accident",
        "road accident",
        "car accident",
        "bike accident",
        "motorcycle accident",
        "major injury",
        "severe injury",
        "trauma",
        "heavy bleeding",
        "severe bleeding",
    ],

    "pediatrics": [
        "child",
        "children",
        "baby",
        "infant",
        "newborn",
        "pediatric",
        "paediatric",
    ],
}


def detect_specialty(text: str) -> Optional[str]:
    text = normalize_text(text)

    scores = {
        specialty: 0
        for specialty in SPECIALTY_PATTERNS
    }

    # Direct phrase scoring
    for specialty, phrases in SPECIALTY_PATTERNS.items():
        for phrase in phrases:
            if phrase in text:
                scores[specialty] += 1

    # Orthopedic contextual understanding
    body_parts = [
        "leg",
        "ankle",
        "knee",
        "hip",
        "foot",
        "bone",
        "joint",
        "arm",
        "shoulder",
        "wrist",
    ]

    injury_words = [
        "pain",
        "injury",
        "injured",
        "hurt",
        "issue",
        "problem",
        "swelling",
        "fracture",
        "broken",
        "sprain",
        "fall",
        "fell",
        "fallen",
        "slipped",
        "cannot walk",
        "can't walk",
        "unable to walk",
    ]

    has_body_part = any(
        word in text
        for word in body_parts
    )

    has_injury_context = any(
        word in text
        for word in injury_words
    )

    if has_body_part and has_injury_context:
        scores["orthopedics"] += 4

    # Neurology contextual understanding
    speech_words = [
        "speak",
        "speaking",
        "talk",
        "talking",
        "speech",
    ]

    neurological_words = [
        "weakness",
        "paralysis",
        "paralyzed",
        "paralysed",
        "confusion",
        "dizzy",
        "dizziness",
        "seizure",
        "stroke",
        "brain",
        "one side",
    ]

    has_speech_issue = any(
        word in text
        for word in speech_words
    )

    has_neuro_context = any(
        word in text
        for word in neurological_words
    )

    if has_speech_issue and has_neuro_context:
        scores["neurology"] += 5

    if any(
        phrase in text
        for phrase in [
            "can't speak",
            "cannot speak",
            "unable to speak",
            "difficulty speaking",
            "slurred speech",
        ]
    ):
        scores["neurology"] += 4

    # Trauma contextual understanding
    if any(
        word in text
        for word in [
            "accident",
            "collision",
            "crash",
            "road accident",
        ]
    ):
        scores["general trauma"] += 5

    if any(
        phrase in text
        for phrase in [
            "heavy bleeding",
            "severe bleeding",
            "unconscious",
            "major injury",
        ]
    ):
        scores["general trauma"] += 4

    # Pediatrics
    if any(
        word in text
        for word in [
            "baby",
            "child",
            "infant",
            "newborn",
        ]
    ):
        scores["pediatrics"] += 3

    best_specialty = max(
        scores,
        key=scores.get
    )

    if scores[best_specialty] == 0:
        return None

    return best_specialty


# =========================================================
# URGENCY
# =========================================================

CRITICAL_PATTERNS = [
    "not breathing",
    "cannot breathe",
    "can't breathe",
    "unconscious",
    "not conscious",
    "severe chest pain",
    "heart attack",
    "major bleeding",
    "heavy bleeding",
    "stroke",
    "paralysis",
    "seizure",
]


HIGH_URGENCY_PATTERNS = [
    "urgent",
    "severe",
    "serious",
    "critical",
    "emergency",
    "immediately",
    "sudden",
    "extreme pain",
    "bad pain",
    "cannot walk",
    "can't walk",
    "unable to walk",
]


def detect_urgency(text: str) -> str:
    text = normalize_text(text)

    for phrase in CRITICAL_PATTERNS:
        if phrase in text:
            return "critical"

    for phrase in HIGH_URGENCY_PATTERNS:
        if phrase in text:
            return "high"

    return "normal"


# =========================================================
# SYMPTOM EXTRACTION
# =========================================================

SYMPTOM_PATTERNS = [
    "chest pain",
    "chest pressure",
    "heart problem",
    "heart issue",
    "shortness of breath",
    "difficulty breathing",
    "breathlessness",
    "palpitations",
    "can't speak",
    "cannot speak",
    "difficulty speaking",
    "slurred speech",
    "speech problem",
    "speech difficulty",
    "one side weakness",
    "weakness on one side",
    "paralysis",
    "paralyzed",
    "stroke",
    "seizure",
    "confusion",
    "dizziness",
    "severe leg pain",
    "leg pain",
    "leg injury",
    "leg issue",
    "leg problem",
    "injured leg",
    "hurt leg",
    "arm pain",
    "arm injury",
    "fracture",
    "fractured",
    "broken bone",
    "broken leg",
    "broken arm",
    "joint pain",
    "knee pain",
    "knee injury",
    "ankle pain",
    "ankle injury",
    "shoulder pain",
    "hip pain",
    "cannot walk",
    "can't walk",
    "unable to walk",
    "fall",
    "fell",
    "fell down",
    "fallen",
    "fallen down",
    "slipped",
    "accident",
    "trauma",
    "heavy bleeding",
    "severe bleeding",
]


def extract_symptoms(text: str) -> list:
    text = normalize_text(text)

    found = []

    for phrase in SYMPTOM_PATTERNS:
        if phrase in text:
            found.append(phrase)

    return found


# =========================================================
# EXPLANATION
# =========================================================

def build_reason(
    specialty: Optional[str],
    symptoms: list,
    urgency: str,
) -> str:

    parts = []

    if symptoms:
        parts.append(
            "Reported symptoms: "
            + ", ".join(symptoms[:5])
            + "."
        )

    if specialty:
        specialty_name = specialty.title()

        parts.append(
            "The reported symptoms suggest that "
            f"{specialty_name} evaluation may be appropriate."
        )

    if urgency == "critical":
        parts.append(
            "Critical emergency indicators were detected."
        )

    elif urgency == "high":
        parts.append(
            "The reported situation appears urgent."
        )

    return " ".join(parts)


# =========================================================
# COMPLETE CALLER UNDERSTANDING
# =========================================================

def understand_caller(
    message: str
) -> dict:

    normalized = normalize_text(
        message
    )

    specialty = detect_specialty(
        normalized
    )

    location = detect_location(
        normalized
    )

    urgency = detect_urgency(
        normalized
    )

    symptoms = extract_symptoms(
        normalized
    )

    emergency = urgency in {
        "critical",
        "high",
    }

    reason = build_reason(
        specialty,
        symptoms,
        urgency,
    )

    return {
        "symptoms": symptoms,
        "urgency": urgency,
        "emergency": emergency,
        "suggested_specialty": specialty,
        "location": location,
        "reason": reason,
    }


# =========================================================
# HOSPITAL MATCHING
# =========================================================

def find_suitable_hospitals(
    required_service: str,
    location: str,
) -> list:

    hospitals = load_hospitals()

    matches = []

    required_service = (
        required_service
        .lower()
        .strip()
    )

    location = (
        location
        .lower()
        .strip()
    )

    for hospital in hospitals:

        hospital_location = (
            hospital.get("location", "")
            .lower()
            .strip()
        )

        services = [
            service.lower().strip()
            for service in hospital.get(
                "services",
                []
            )
        ]

        same_location = (
            hospital_location == location
        )

        service_available = (
            required_service in services
        )

        emergency_available = bool(
            hospital.get(
                "emergency",
                False
            )
        )

        doctor_available = bool(
            hospital.get(
                "doctor_on_duty",
                False
            )
        )

        updated_minutes = hospital.get(
            "last_updated_minutes",
            999
        )

        fresh_information = (
            updated_minutes <= 15
        )

        if (
            same_location
            and service_available
            and emergency_available
            and doctor_available
            and fresh_information
        ):
            matches.append(hospital)

    return matches


# =========================================================
# HOSPITAL SCORING
# =========================================================

def hospital_score(
    hospital: dict
) -> float:

    distance = hospital.get(
        "distance_km",
        999
    )

    score = max(
        0,
        100 - (distance * 10)
    )

    if hospital.get(
        "doctor_on_duty",
        False
    ):
        score += 40

    if hospital.get(
        "emergency",
        False
    ):
        score += 40

    updated = hospital.get(
        "last_updated_minutes",
        999
    )

    if updated <= 5:
        score += 20

    elif updated <= 15:
        score += 10

    return round(
        score,
        2
    )


# =========================================================
# HOME
# =========================================================

@app.get("/")
def home():

    return {
        "project":
            "AI Emergency Healthcare Routing Assistant",

        "status":
            "running",
    }


# =========================================================
# HOSPITALS
# =========================================================

@app.get("/hospitals")
def get_hospitals():

    return load_hospitals()


# =========================================================
# FIND HOSPITAL
# =========================================================

@app.post("/find-hospital")
def find_hospital(
    request: EmergencyRequest
):

    matches = find_suitable_hospitals(
        request.service,
        request.location,
    )

    if not matches:

        return {
            "found": False,
            "message":
                "No suitable fresh registered "
                "facility found.",
            "human_confirmation_required":
                True,
        }

    hospital = matches[0]

    return {

        "found": True,

        "hospital":
            hospital["name"],

        "location":
            hospital["location"],

        "service":
            request.service,

        "doctor":
            hospital["doctor"],

        "doctor_on_duty":
            hospital[
                "doctor_on_duty"
            ],

        "emergency":
            hospital["emergency"],

        "distance_km":
            hospital["distance_km"],

        "timing":
            hospital["timing"],

        "contact":
            hospital["contact"],

        "last_updated_minutes":
            hospital[
                "last_updated_minutes"
            ],

        "human_confirmation_required":
            True,
    }


# =========================================================
# ADVANCED EMERGENCY ROUTING
# =========================================================

@app.post("/route-emergency")
def route_emergency(
    request: CallerRequest
):

    understanding = (
        understand_caller(
            request.message
        )
    )

    service = understanding[
        "suggested_specialty"
    ]

    location = understanding[
        "location"
    ]

    # Missing specialty or location
    if (
        service is None
        or location is None
    ):

        return {

            "found": False,

            "understanding":
                understanding,

            "recommended":
                None,

            "alternatives":
                [],

            "message":
                "The system could not confidently "
                "identify the required specialty "
                "or location.",

            "clarification_needed":
                True,

            "human_confirmation_required":
                True,
        }


    matches = find_suitable_hospitals(
        service,
        location,
    )


    # No matching facility
    if not matches:

        return {

            "found":
                False,

            "understanding":
                understanding,

            "recommended":
                None,

            "alternatives":
                [],

            "message":
                "No suitable fresh registered "
                "facility found.",

            "clarification_needed":
                False,

            "human_confirmation_required":
                True,
        }


    # Rank hospitals
    ranked = sorted(
        matches,
        key=hospital_score,
        reverse=True,
    )


    recommended = ranked[0]

    alternatives = ranked[1:4]


    return {

        "found":
            True,

        "understanding":
            understanding,

        "recommended": {

            "hospital":
                recommended["name"],

            "location":
                recommended["location"],

            "service":
                service,

            "doctor":
                recommended["doctor"],

            "doctor_on_duty":
                recommended[
                    "doctor_on_duty"
                ],

            "emergency_available":
                recommended[
                    "emergency"
                ],

            "distance_km":
                recommended[
                    "distance_km"
                ],

            "timing":
                recommended[
                    "timing"
                ],

            "contact":
                recommended[
                    "contact"
                ],

            "last_updated_minutes":
                recommended[
                    "last_updated_minutes"
                ],

            "score":
                hospital_score(
                    recommended
                ),

            "why_selected": {

                "specialty_available":
                    service.title(),

                "doctor_available":
                    recommended[
                        "doctor_on_duty"
                    ],

                "emergency_available":
                    recommended[
                        "emergency"
                    ],

                "data_fresh":
                    recommended[
                        "last_updated_minutes"
                    ] <= 15,

                "distance_km":
                    recommended[
                        "distance_km"
                    ],
            },
        },


        "alternatives": [

            {

                "hospital":
                    hospital["name"],

                "location":
                    hospital["location"],

                "service":
                    service,

                "doctor":
                    hospital["doctor"],

                "doctor_on_duty":
                    hospital[
                        "doctor_on_duty"
                    ],

                "emergency_available":
                    hospital[
                        "emergency"
                    ],

                "distance_km":
                    hospital[
                        "distance_km"
                    ],

                "timing":
                    hospital["timing"],

                "contact":
                    hospital["contact"],

                "last_updated_minutes":
                    hospital[
                        "last_updated_minutes"
                    ],

                "score":
                    hospital_score(
                        hospital
                    ),

            }

            for hospital
            in alternatives
        ],


        "human_confirmation_required":
            True,
    }


# =========================================================
# UPDATE HOSPITAL
# =========================================================

@app.put("/update-hospital")
def update_hospital(
    update: HospitalUpdate
):

    hospitals = load_hospitals()


    for hospital in hospitals:

        if (
            hospital["name"].lower()
            == update.hospital_name.lower()
        ):

            hospital[
                "doctor_on_duty"
            ] = (
                update.doctor_on_duty
            )


            hospital[
                "emergency"
            ] = (
                update.emergency
            )


            hospital[
                "timing"
            ] = (
                update.timing
            )


            hospital[
                "last_updated_minutes"
            ] = 0


            with open(
                DATA_FILE,
                "w",
                encoding="utf-8",
            ) as file:

                json.dump(
                    hospitals,
                    file,
                    indent=2,
                )


            return {

                "success":
                    True,

                "message":
                    "Hospital information "
                    "updated successfully.",

                "hospital":
                    hospital["name"],
            }


    return {

        "success":
            False,

        "message":
            "Hospital not found.",
    }