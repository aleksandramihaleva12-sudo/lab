import os
import base64
import json
import urllib.request

OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")


def analyze_image(file_bytes: bytes) -> dict:
    if not OPENAI_API_KEY:
        raise RuntimeError("no_openai_key")

    image_b64 = base64.b64encode(file_bytes).decode("utf-8")
    payload = {
        "model": "gpt-4o-mini",
        "messages": [
            {
                "role": "user",
                "content": [
                    {
                        "type": "input_text",
                        "text": "Определи блюдо, массу (г) и калорийность (ккал) одной порции. Верни JSON с ключами: name, mass_grams, calories, confidence (0..1)."
                    },
                    {
                        "type": "input_image",
                        "image_data": image_b64,
                        "mime_type": "image/jpeg",
                    },
                ],
            }
        ],
    }

    req = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {OPENAI_API_KEY}",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        raise RuntimeError(f"openai_request_failed:{e}")

    content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
    try:
        result = json.loads(content)
    except Exception:
        result = {"name": "блюдо", "mass_grams": 250, "calories": 400, "confidence": 0.3}

    return {
        "name": str(result.get("name", "блюдо")),
        "mass_grams": int(result.get("mass_grams", 250)),
        "calories": int(result.get("calories", 400)),
        "confidence": float(result.get("confidence", 0.3)),
    }


