import requests

from app.config import GROK_API_KEY

GROK_URL = "https://api.x.ai/v1/chat/completions"


def ask_grok(prompt: str) -> str:
    """
    Send prompt to Grok and return short AI summary.
    Always returns a string fallback on failure.
    """

    if not GROK_API_KEY:
        return "AI summary unavailable."

    payload = {
        "model": "grok-beta",
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are a surveillance assistant. "
                    "Write concise security incident summaries "
                    "with suggested action in 1-2 lines."
                ),
            },
            {
                "role": "user",
                "content": prompt,
            },
        ],
        "temperature": 0.4,
    }

    try:
        response = requests.post(
            GROK_URL,
            headers={
                "Authorization": f"Bearer {GROK_API_KEY}",
                "Content-Type": "application/json",
            },
            json=payload,
            timeout=8,
        )

        response.raise_for_status()

        data = response.json()

        content = (
            data.get("choices", [{}])[0]
            .get("message", {})
            .get("content", "")
            .strip()
        )

        if content:
            return content

        return "Incident detected. Review recommended."

    except requests.RequestException as e:
        print("Grok Request Error:", e)
        return "AI summary unavailable."

    except Exception as e:
        print("Grok Parse Error:", e)
        return "Incident detected. Review recommended."