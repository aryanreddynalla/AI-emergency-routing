

hospitals = [
    {
        "name": "CityCare Hospital",
        "location": "Hyderabad",
        "emergency": True,
        "services": ["cardiology", "orthopedics"],
        "doctor": "Dr. Ravi",
        "doctor_specialty": "cardiology",
        "doctor_on_duty": True,
        "timing": "6 PM - 10 PM",
        "contact": "9000000001",
        "last_updated_minutes": 5,
    },
    {
        "name": "Apollo Demo Hospital",
        "location": "Hyderabad",
        "emergency": True,
        "services": ["dermatology", "neurology"],
        "doctor": "Dr. Meera",
        "doctor_specialty": "neurology",
        "doctor_on_duty": True,
        "timing": "5 PM - 9 PM",
        "contact": "9000000002",
        "last_updated_minutes": 7,
    },
]


def find_hospital(required_service, location):
    matches = []

    for hospital in hospitals:
        service_available = required_service.lower() in hospital["services"]

        if (
            hospital["location"].lower() == location.lower()
            and hospital["emergency"]
            and service_available
            and hospital["doctor_on_duty"]
            and hospital["last_updated_minutes"] <= 15
        ):
            matches.append(hospital)

    return matches


required_service = input("Required service: ")
location = input("Location: ")

matches = find_hospital(required_service, location)

if matches:
    hospital = matches[0]

    print("\nSuitable hospital found:")
    print("Hospital:", hospital["name"])
    print("Location:", hospital["location"])
    print("Doctor:", hospital["doctor"])
    print("Specialty:", hospital["doctor_specialty"])
    print("Timing:", hospital["timing"])
    print("Contact:", hospital["contact"])
    print("Human confirmation: REQUIRED")
else:
    print("\nNo suitable fresh hospital found.")
    print("Escalate to human emergency staff.")