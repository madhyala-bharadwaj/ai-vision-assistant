import os
import elevenlabs
from elevenlabs.client import ElevenLabs
from dotenv import load_dotenv

# --- Initialization ---
load_dotenv()
ELEVENLABS_API_KEY = os.environ.get("ELEVENLABS_API_KEY")

if not ELEVENLABS_API_KEY:
    raise ValueError(
        "ELEVENLABS_API_KEY not found in environment variables. Please set it in your .env file."
    )

try:
    # Instantiate the client once when the module is loaded for efficiency.
    client = ElevenLabs(api_key=ELEVENLABS_API_KEY)
except Exception as e:
    print(f"Error: Failed to initialize ElevenLabs client: {e}")
    client = None


# --- Core Function ---
def text_to_speech_with_elevenlabs(input_text: str, output_filepath: str) -> str:
    """
    Converts text to speech using the ElevenLabs API and saves it to a file.
    This function no longer plays the audio directly; it only generates the file.
    Returns the path to the output file on success, or an empty string on failure.
    """
    if not client:
        raise ConnectionError(
            "ElevenLabs client is not initialized. Cannot perform text-to-speech."
        )
    if not input_text or not output_filepath:
        print("Warning: Input text or output filepath is empty for TTS.")
        return ""

    try:
        audio = client.text_to_speech.convert(
            text=input_text,
            voice_id="ZF6FPAbjXT4488VcRRnw",
            model_id="eleven_multilingual_v2",
            output_format="mp3_22050_32",  # A good balance of quality and size for web
        )

        elevenlabs.save(audio, output_filepath)
        print(f"Audio successfully saved to {output_filepath}")
        return output_filepath

    except Exception as e:
        print(f"An error occurred during text-to-speech conversion: {e}")
        return ""  # Return an empty string to indicate failure
