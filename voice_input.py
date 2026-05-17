import os
import whisper
from dotenv import load_dotenv

load_dotenv()

# Load Whisper base model once at import time for performance
model = whisper.load_model("base")

def transcribe_audio(audio_filepath: str) -> str:
    """Transcribe an audio file to text using Whisper base model."""
    result = model.transcribe(audio_filepath)
    return result["text"].strip()
