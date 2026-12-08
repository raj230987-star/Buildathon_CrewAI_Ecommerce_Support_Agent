import os
from pathlib import Path

from dotenv import load_dotenv
from openai import (
    OpenAI,
    AuthenticationError,
    RateLimitError,
    APIConnectionError,
    APIError
)


# =========================================================
# ENVIRONMENT CONFIGURATION
# =========================================================

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

TRANSCRIPTION_MODEL = os.getenv(
    "TRANSCRIPTION_MODEL",
    "whisper-1"
)

MAX_AUDIO_SIZE = 25_000_000

ALLOWED_AUDIO_EXTENSIONS = {
    ".wav",
    ".mp3",
    ".mp4",
    ".mpeg",
    ".mpga",
    ".m4a",
    ".webm"
}


# =========================================================
# AUDIO VALIDATION
# =========================================================

def validate_audio(
    audio_bytes: bytes,
    filename: str
) -> dict:

    if not filename or not filename.strip():

        return {
            "success": False,
            "message": "Audio filename is required."
        }

    extension = Path(filename).suffix.lower()

    if extension not in ALLOWED_AUDIO_EXTENSIONS:

        return {
            "success": False,
            "message": "Unsupported audio file format."
        }

    if not isinstance(audio_bytes, bytes):

        return {
            "success": False,
            "message": "Invalid audio data."
        }

    if not audio_bytes:

        return {
            "success": False,
            "message": "Audio file is empty."
        }

    if len(audio_bytes) > MAX_AUDIO_SIZE:

        return {
            "success": False,
            "message": "Audio file exceeds the 25 MB limit."
        }

    return {
        "success": True,
        "message": "Audio validation successful."
    }


# =========================================================
# OPENAI WHISPER TRANSCRIPTION
# =========================================================

def transcribe_audio(
    audio_bytes: bytes,
    filename: str
) -> dict:

    validation = validate_audio(
        audio_bytes,
        filename
    )

    if not validation["success"]:

        return {
            "success": False,
            "text": "",
            "message": validation["message"]
        }

    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:

        return {
            "success": False,
            "text": "",
            "message": "Transcription service is not configured."
        }

    try:

        client = OpenAI(
            api_key=api_key,
            timeout=60.0,
            max_retries=1
        )

        safe_filename = Path(filename).name

        response = client.audio.transcriptions.create(
            model=TRANSCRIPTION_MODEL,
            file=(safe_filename, audio_bytes)
        )

        transcribed_text = response.text.strip()

        if not transcribed_text:

            return {
                "success": False,
                "text": "",
                "message": "No speech could be detected."
            }

        return {
            "success": True,
            "text": transcribed_text,
            "message": "Audio transcribed successfully."
        }

    except AuthenticationError:

        message = "Transcription service authentication failed."

    except RateLimitError:

        message = (
            "Transcription service limit reached. "
            "Please try again later."
        )

    except APIConnectionError:

        message = "Unable to connect to the transcription service."

    except APIError:

        message = (
            "Transcription failed. "
            "Please check the audio file and try again."
        )

    except Exception as error:

        print(
            "Voice transcription error:",
            type(error).__name__
        )

        message = "An unexpected transcription error occurred."

    return {
        "success": False,
        "text": "",
        "message": message
    }