import cv2
import base64
from dotenv import load_dotenv
import os
from pathlib import Path
import requests

load_dotenv(dotenv_path=Path(__file__).resolve().parent / ".env", override=True)

_ENV_PATH = Path(__file__).resolve().parent / ".env"

def _read_env_value_from_file(key: str) -> str | None:
    try:
        for raw_line in _ENV_PATH.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            k, sep, v = line.partition("=")
            if sep and k.strip() == key:
                value = v.strip().strip("\"'").strip()
                return value or None
    except Exception:
        return None
    return None

def capture_image() -> str:
    """Capture one frame from webcam and return Base64 string."""
    for idx in range(4):
        cap = cv2.VideoCapture(idx, cv2.CAP_DSHOW)  # Windows
        if cap.isOpened():
            # Warm up
            for _ in range(10):
                cap.read()
            ret, frame = cap.read()
            cap.release()
            if not ret:
                continue
            cv2.imwrite("sample.jpg", frame)  # Debug
            _, buf = cv2.imencode('.jpg', frame)
            return base64.b64encode(buf).decode('utf-8')
    raise RuntimeError("No webcam found (tried 0-3)")

def analyze_image_with_query(query: str) -> str:
    """Send image + query to an OpenRouter vision model."""
    if not query.strip():
        return "Error: Query is empty."
    
    try:
        img_b64 = capture_image()
        api_key = os.getenv("OPENROUTER_API_KEY") or _read_env_value_from_file("OPENROUTER_API_KEY")
        if not api_key:
            return "Error: OPENROUTER_API_KEY not found in .env"

        model = os.getenv("OPENROUTER_VISION_MODEL")
        if not model:
            return "Error: OPENROUTER_VISION_MODEL not set in .env"

        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "http://localhost:7860",
                "X-Title": "Dora AI Assistant",
            },
            json={
                "model": model,
                "messages": [
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": query},
                            {
                                "type": "image_url",
                                "image_url": {"url": f"data:image/jpeg;base64,{img_b64}"},
                            },
                        ],
                    }
                ],
            },
            timeout=90,
        )
        response.raise_for_status()
        data = response.json()
        content = (((data.get("choices") or [{}])[0]).get("message") or {}).get("content")
        if isinstance(content, str):
            return content
        return str(content) if content is not None else ""
    except Exception as e:
        return f"Vision Error: {str(e)}"

# === TEST ===
if __name__ == "__main__":
    query = "How many people do you see? Describe the scene."
    print("Capturing image & asking OpenRouter vision model...\n")
    result = analyze_image_with_query(query)
    print("Model Response:")
    print(result)
