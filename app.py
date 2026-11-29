# Form Input Validation Microservice
# Checks that required fields are filled in and that email and phone formats are valid.
# Runs on port 5102 and accepts HTTP requests from other programs.

from flask import Flask, request, jsonify

app = Flask(__name__)


def is_empty(value):
    """Return True if a field value is missing, None, or only spaces."""
    if value is None:
        return True
    if str(value).strip() == "":
        return True
    return False


def check_email(email):
    """Return an error message if the email is not valid, otherwise None."""
    email = email.strip()
    if email.count("@") != 1:
        return "Email must include one @ symbol, like name@example.com."
    parts = email.split("@")
    if parts[0] == "":
        return "Email needs text before the @ symbol, like name@example.com."
    domain = parts[1]
    if "." not in domain or domain.startswith(".") or domain.endswith("."):
        return "Email needs a domain after the @ symbol, like example.com."
    return None


def check_phone(phone):
    """Return an error message if the phone number is not 10 digits, otherwise None."""
    digit_count = 0
    for character in phone:
        if character.isdigit():
            digit_count = digit_count + 1
        elif character not in "-() .":
            return "Phone number can only contain numbers, dashes, spaces, and parentheses."
    if digit_count != 10:
        return "Phone number must have exactly 10 digits, like (555) 123-4567."
    return None


def find_missing_fields(form, required_fields):
    """Return an error for each required field that is empty."""
    errors = []
    for field in required_fields:
        if field not in form or is_empty(form[field]):
            readable_name = field.replace("_", " ").capitalize()
            message = readable_name + " is required. Please fill it in."
            errors.append({"field": field, "message": message})
    return errors


def find_format_errors(form):
    """Return an error for an email or phone number that is entered in the wrong format."""
    errors = []
    if "email" in form and not is_empty(form["email"]):
        email_error = check_email(str(form["email"]))
        if email_error is not None:
            errors.append({"field": "email", "message": email_error})
    if "phone" in form and not is_empty(form["phone"]):
        phone_error = check_phone(str(form["phone"]))
        if phone_error is not None:
            errors.append({"field": "phone", "message": phone_error})
    return errors


@app.route("/validate", methods=["POST"])
def validate():
    """Validate a form sent as {"form": {...}, "required_fields": [...]}."""
    data = request.get_json()
    if data is None or "form" not in data:
        message = "Request must be JSON with a 'form' object"
        return jsonify({"status": "error", "message": message}), 400

    form = data["form"]
    required_fields = data.get("required_fields", [])
    errors = find_missing_fields(form, required_fields) + find_format_errors(form)

    if len(errors) > 0:
        return jsonify({"status": "invalid", "errors": errors}), 200
    return jsonify({"status": "valid", "errors": []}), 200


if __name__ == "__main__":
    app.run(port=5102, debug=True)
