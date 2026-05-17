import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL") or "anthropic/claude-opus-4-5"

def _client():
    """Create an OpenAI client configured for OpenRouter."""
    return OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=OPENROUTER_API_KEY,
    )

def _post_openrouter(messages: list[dict]) -> str:
    """Send a chat completion request to OpenRouter and return the assistant's text response."""
    client = _client()
    response = client.chat.completions.create(
        model=OPENROUTER_MODEL,
        messages=messages,
        max_tokens=1000,
        temperature=0.0,
        extra_headers={
            "HTTP-Referer": "http://localhost:7862",
            "X-Title": "Dora AI Assistant",
        },
    )
    return response.choices[0].message.content

def analyze_frame_and_respond(user_message: str, frame_base64: str, conversation_history):
    """Send user message and current webcam frame to Claude via OpenRouter and return response."""
    # Build messages: system prompt first, then history (text only), then current turn with image
    system_prompt = "You are Dora, a helpful AI assistant with live camera vision. Analyze what you see in the webcam frame and answer the user's question directly and naturally. Be concise but thorough."
    messages = [{"role": "system", "content": system_prompt}]
    for user, assistant in conversation_history:
        messages.append({"role": "user", "content": user})
        messages.append({"role": "assistant", "content": assistant})
    # Current turn: include image only when a base64 string is provided.
    if frame_base64:
        # Strip any data URI prefix.
        image_data = frame_base64.split(",")[1] if "," in frame_base64 else frame_base64
        content = [
            {"type": "text", "text": user_message},
            {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": image_data}},
        ]
    else:
        content = [{"type": "text", "text": user_message}]

    messages.append({"role": "user", "content": content})
    return _post_openrouter(messages)
