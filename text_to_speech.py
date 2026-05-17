import os
import tempfile
from dotenv import load_dotenv

# ElevenLabs is an optional dependency for TTS. In environments where the
# package cannot be installed (e.g., Windows long‑path issues), we fall back to
# a no‑op implementation that returns a temporary empty MP3 file. This allows the
# rest of the application to run without raising ImportError.
try:
    from elevenlabs.client import ElevenLabs  # type: ignore
except Exception:  # pragma: no cover
    ElevenLabs = None

load_dotenv()

ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")
VOICE_ID = os.getenv("ELEVENLABS_VOICE_ID")

# Initialise the ElevenLabs client only if the library is available.
if ElevenLabs is not None:
    client = ElevenLabs(api_key=ELEVENLABS_API_KEY)
else:
    client = None  # type: ignore

def speak(text: str) -> str:
    """Convert text to speech using ElevenLabs and return path to temporary MP3 file."""
    # The ElevenLabs API returns a generator yielding bytes chunks. Collect them into a single bytes object.
    # If the ElevenLabs client is unavailable, create an empty MP3 placeholder.
    if client is None:
        audio_bytes = b""
    else:
        audio_generator = client.text_to_speech.convert(
            voice_id=VOICE_ID,
            text=text,
            model_id="eleven_multilingual_v2",
        )
        audio_bytes = b"".join([chunk for chunk in audio_generator])
    tmp_path = tempfile.mktemp(suffix=".mp3")
    with open(tmp_path, "wb") as f:
        f.write(audio_bytes)
    return tmp_path


#input_text = "Hi, I am doing fine, how are you? This is a test for AI with Hassan"
#output_filepath = "test_text_to_speech.mp3"
#text_to_speech_with_elevenlabs(input_text, output_filepath)
#text_to_speech_with_gtts(input_text, output_filepath)