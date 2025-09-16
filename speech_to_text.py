import logging
import os
from dotenv import load_dotenv
from groq import Groq

# --- Setup ---
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
load_dotenv()

# --- Initialization ---
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise ValueError(
        "GROQ_API_KEY not found in environment variables. Please set it in your .env file."
    )

try:
    # Instantiate client once when the module is loaded for efficiency.
    client = Groq(api_key=GROQ_API_KEY)
except Exception as e:
    print(f"Error: Failed to initialize Groq client for transcription: {e}")
    client = None


# --- Core Transcription Function ---
def transcribe_with_groq(audio_filepath: str) -> str:
    """
    Transcribes the given audio file using Groq's Whisper model.
    Returns the transcribed text or an empty string on failure.
    """
    if not client:
        raise ConnectionError("Groq client for transcription is not initialized.")
    if not audio_filepath or not os.path.exists(audio_filepath):
        logging.warning(f"Audio file not found or path is invalid: {audio_filepath}")
        return ""

    stt_model = "whisper-large-v3"
    try:
        with open(audio_filepath, "rb") as audio_file:
            transcription = client.audio.transcriptions.create(
                model=stt_model, file=audio_file, language="en"
            )
        logging.info("Transcription successful.")
        return transcription.text
    except Exception as e:
        logging.error(f"An error occurred during transcription: {e}")
        return ""
