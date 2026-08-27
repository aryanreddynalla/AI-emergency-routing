import json
from pathlib import Path


DATA_FILE = Path(__file__).parent / "hospitals.json"


def load_hospitals():
    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def find_suitable_hospitals(required_service, location):
    hospitals = load_hospitals()
    matches = []

    required_service = required_service.lower().strip()
    location = location.lower().strip()

    for hospital in hospitals:

        # 1. Hospital must be in the requested location
        same_location = hospital["location"].lower() == location

        # 2. Emergency service must be available
        emergency_available = hospital["emergency"]

        # 3. Required service must exist
        service_available = required_service in [
            service.lower()
            for service in hospital["services"]
        ]

        # 4. Relevant doctor must be on duty
        doctor_available = hospital["doctor_on_duty"]

        # 5. Hospital information should be recent
        fresh_information = hospital["last_updated_minutes"] <= 15

        if (
            same_location
            and emergency_available
            and service_available
            and doctor_available
            and fresh_information
        ):
            matches.append(hospital)

    # Nearest suitable hospital first
    matches.sort(key=lambda hospital: hospital["distance_km"])

    return matches


def main():

    print("AI Emergency Healthcare Routing")
    print("--------------------------------")

    required_service = input("Required service: ")
    location = input("Location: ")

    matches = find_suitable_hospitals(
        required_service,
        location
    )

    if matches:

        hospital = matches[0]

        print("\nSuitable registered facility found")
        print("-----------------------------------")
        print("Hospital:", hospital["name"])
        print("Location:", hospital["location"])
        print("Service:", required_service)
        print("Doctor:", hospital["doctor"])
        print("Doctor specialty:", hospital["doctor_specialty"])
        print("Doctor on duty:", hospital["doctor_on_duty"])
        print("Emergency:", hospital["emergency"])
        print("Timing:", hospital["timing"])
        print("Distance:", hospital["distance_km"], "km")
        print("Contact:", hospital["contact"])
        print(
            "Last updated:",
            hospital["last_updated_minutes"],
            "minutes ago"
        )
        print("Human confirmation: REQUIRED")

    else:

        print("\nNo suitable fresh registered facility found.")
        print("Escalate to human emergency staff.")


if __name__ == "__main__":
    main()