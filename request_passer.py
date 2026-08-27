

def understand_request(text):
    text = text.lower()

    if "cardiac" in text or "heart" in text or "cardiology" in text:
        service = "cardiology"
    elif "neurology" in text or "brain" in text:
        service = "neurology"
    elif "accident" in text or "fracture" in text or "trauma" in text:
        service = "orthopedics"
    elif "skin" in text or "dermatology" in text:
        service = "dermatology"
    else:
        service = None

    if "hyderabad" in text:
        location = "Hyderabad"
    elif "secunderabad" in text:
        location = "Secunderabad"
    else:
        location = None

    return service, location


message = input("Caller: ")

service, location = understand_request(message)

print("\nExtracted information:")
print("Service:", service)
print("Location:", location)