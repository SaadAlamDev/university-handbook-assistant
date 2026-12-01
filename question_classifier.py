import json

from groq_client import request_json


CATEGORIES = {
    "applications": "how to apply, application forms, and application processing",
    "admission_tests": "accepted exams, test options, and test schedules",
    "fees": "tuition, per-credit charges, and fee amounts or payments",
    "other": "questions outside the topics above",
}

SYSTEM_PROMPT = (
    "Classify the university handbook question by its main topic. "
    'Return only a JSON object with a single "category" field. '
    "Choose one of these category values:\n"
    + "\n".join(f"- {label}: {description}" for label, description in CATEGORIES.items())
)


def classify_question(question):
    """Ask Groq to label a question and return its validated category."""
    response = request_json(
        [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": question},
        ],
        purpose="classify questions",
    )
    return validate_response(response)


def validate_response(response):
    """Read the model output and accept only an allowed category."""
    invalid_response = "Invalid Groq response. Expected a JSON object with one allowed category."
    try:
        result = json.loads(response.choices[0].message.content)
    except (AttributeError, IndexError, TypeError, json.JSONDecodeError) as error:
        raise RuntimeError(invalid_response) from error

    if not isinstance(result, dict) or result.keys() != {"category"}:
        raise RuntimeError(invalid_response)

    category = result["category"]
    if not isinstance(category, str) or category not in CATEGORIES:
        raise RuntimeError(invalid_response)
    return category
