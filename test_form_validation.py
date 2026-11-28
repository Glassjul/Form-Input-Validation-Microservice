# Test program for the Form Input Validation Microservice.
# This is a separate program: it only talks to the microservice
# by sending HTTP requests, the same way the main program will.

import requests

URL = "http://127.0.0.1:5102/validate"
REQUIRED = ["name", "email", "dog_name", "request_type"]


def run_test(test_name, form, expected_status):
    request_body = {"form": form, "required_fields": REQUIRED}
    response = requests.post(URL, json=request_body)
    result = response.json()

    print(test_name)
    print("  Sent:", form)
    print("  Response:", result)

    if result["status"] == expected_status:
        print("  Expected", expected_status + ": PASS")
    else:
        print("  Expected", expected_status + ": FAIL")

    # Usability check: every message names its field and has 20 words or fewer
    for error in result["errors"]:
        word_count = len(error["message"].split())
        names_field = error["field"].split("_")[0] in error["message"].lower()
        if word_count <= 20 and names_field:
            print("  Message names the field in", word_count, "words: PASS")
        else:
            print("  Message check: FAIL")
    print()


run_test(
    "Test 1: Required fields empty (email and request_type)",
    {"name": "Test Adopter", "email": "", "dog_name": "Bella", "request_type": "", "phone": ""},
    "invalid",
)

run_test(
    "Test 2: All required fields filled in, optional phone empty",
    {"name": "Test Adopter", "email": "test@example.com", "dog_name": "Bella", "request_type": "adopt", "phone": ""},
    "valid",
)

run_test(
    "Test 3: Email missing a domain",
    {"name": "Test Adopter", "email": "julie@", "dog_name": "Bella", "request_type": "adopt"},
    "invalid",
)

run_test(
    "Test 4: Email missing the @ symbol",
    {"name": "Test Adopter", "email": "julie.com", "dog_name": "Bella", "request_type": "adopt"},
    "invalid",
)

run_test(
    "Test 5: Phone number with 9 digits",
    {"name": "Test Adopter", "email": "test@example.com", "dog_name": "Bella", "request_type": "adopt", "phone": "555-123-456"},
    "invalid",
)

run_test(
    "Test 6: Valid email and 10-digit phone",
    {"name": "Test Adopter", "email": "julie@example.com", "dog_name": "Bella", "request_type": "adopt", "phone": "(555) 123-4567"},
    "valid",
)
