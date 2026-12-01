import os


def request_json(messages, purpose):
    """Send chat messages to Groq in JSON Object Mode."""
    api_key = os.getenv("GROQ_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError(f"Set the GROQ_API_KEY environment variable to {purpose}.")

    try:
        from groq import APIError, Groq
    except ModuleNotFoundError as error:
        raise RuntimeError(
            "Install the Groq SDK with python3 -m pip install -r requirements.txt."
        ) from error

    try:
        with Groq(api_key=api_key, timeout=15.0) as client:
            return client.chat.completions.create(
                model="openai/gpt-oss-20b",
                messages=messages,
                response_format={"type": "json_object"},
            )
    except APIError as error:
        raise RuntimeError(
            "Groq API request failed. Check your API key and connection, then try again."
        ) from error
