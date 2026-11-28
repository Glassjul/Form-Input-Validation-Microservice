# Form Input Validation Microservice

Checks that required form fields are filled in and that email addresses and phone numbers are in a valid format.

## How to run

```
pip install -r requirements.txt
python3 app.py
```

The service runs at `http://127.0.0.1:5102`.

## Validate a form

**Request:** `POST /validate` with a JSON body:

- `form`: the field names and values the user entered
- `required_fields`: the names of the fields that must be filled in

If the form has an `email` field, its format is checked. If it has a `phone` field, it must have exactly 10 digits (dashes, spaces, and parentheses are ignored). Empty optional fields are not checked.

```json
{
  "form": {"name": "Jane Doe", "email": "jane@", "phone": "555-1234"},
  "required_fields": ["name", "email"]
}
```

**Response when the form is valid:**

```json
{"status": "valid", "errors": []}
```

**Response when the form has problems:**

```json
{"status": "invalid", "errors": [
  {"field": "email", "message": "Email needs a domain after the @ symbol, like example.com."},
  {"field": "phone", "message": "Phone number must have exactly 10 digits, like (555) 123-4567."}
]}
```

Each error names the field and says what to change, in 20 words or fewer.

## Example call (Python)

```python
import requests

body = {"form": {"name": "Jane Doe", "email": "jane@example.com"}, "required_fields": ["name", "email"]}
response = requests.post("http://127.0.0.1:5102/validate", json=body)
print(response.json())
```