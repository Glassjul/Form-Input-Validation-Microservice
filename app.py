# Form Input Validation Microservice
# Checks that required fields are filled in and that email and phone
# number formats are valid.
# Runs on its own port (5102) so other programs can send it HTTP requests.

from flask import Flask, request, jsonify

app = Flask(__name__)


def is_empty(value):
    # A field counts as empty if it is missing, None, or only spaces
    if value is None:
        return True
    if str(value).strip() == "":
        return True
    return False


def check_email(email):
    # Returns an error message, or None if the email looks valid.
    # A valid email has text before "@", and a domain with a "." after it,
    # for example julie@example.com
    email = email.strip()

    if email.count("@") != 1:
        return "Email must include one @ symbol, like name@example.com."

    parts = email.split("@")
    name_part = parts[0]
    domain_part = parts[1]

    if name_part == "":
        return "Email needs text before the @ symbol, like name@example.com."

    if "." not in domain_part:
        return "Email needs a domain after the @ symbol, like example.com."

    # The domain cannot start or end with a "."
    if domain_part.startswith(".") or domain_part.endswith("."):
        return "Email needs a domain after the @ symbol, like example.com."

    return None


def check_phone(phone):
    # Returns an error message, or None if the phone number looks valid.
    # Dashes, spaces, parentheses, and periods are allowed and ignored.
    allowed_extra_characters = "-() ."
    digit_count = 0

    for character in phone:
        if character.isdigit():
            digit_count = digit_count + 1
        elif character in allowed_extra_characters:
            continue
        else:
            return "Phone number can only contain numbers, dashes, spaces, and parentheses."

    if digit_count != 10:
        return "Phone number must have exactly 10 digits, like (555) 123-4567."

    return None


# Validate a form
# The main program sends a POST request with:
#   "form": the field names and values the user entered
#   "required_fields": the names of the fields that must be filled in
@app.route("/validate", methods=["POST"])
def validate():
    data = request.get_json()

    if data is None or "form" not in data:
        return jsonify({"status": "error", "message": "Request must be JSON with a 'form' object"}), 400

    form = data["form"]

    required_fields = []
    if "required_fields" in data:
        required_fields = data["required_fields"]

    errors = []

    # 1. Check that every required field is filled in
    for field in required_fields:
        if field not in form or is_empty(form[field]):
            # Turn a field name like "dog_name" into "Dog name" for the message
            readable_name = field.replace("_", " ").capitalize()
            errors.append({"field": field, "message": readable_name + " is required. Please fill it in."})

    # 2. Check the email format, if an email was entered
    if "email" in form and not is_empty(form["email"]):
        email_error = check_email(str(form["email"]))
        if email_error is not None:
            errors.append({"field": "email", "message": email_error})

    # 3. Check the phone format, if a phone number was entered
    if "phone" in form and not is_empty(form["phone"]):
        phone_error = check_phone(str(form["phone"]))
        if phone_error is not None:
            errors.append({"field": "phone", "message": phone_error})

    if len(errors) > 0:
        return jsonify({"status": "invalid", "errors": errors}), 200

    return jsonify({"status": "valid", "errors": []}), 200


if __name__ == "__main__":
    app.run(port=5102, debug=True)
