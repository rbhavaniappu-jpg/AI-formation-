import os
from openai import OpenAI

# Initialize the OpenAI client lazily
_client = None


def get_client():
    global _client
    if _client is None:
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY environment variable is not set.")
        _client = OpenAI(api_key=api_key)
    return _client


def speech_to_text(audio_filepath: str) -> str:
    """Transcribes audio using OpenAI Whisper."""
    if not os.path.exists(audio_filepath):
        return f"Error: Audio file {audio_filepath} not found."
    try:
        client = get_client()
        with open(audio_filepath, "rb") as audio_file:
            transcript = client.audio.transcriptions.create(
                model="whisper-1", file=audio_file)
        return transcript.text
    except Exception as e:
        return f"Error transcribing audio: {str(e)}"


def text_to_speech(text: str, output_filepath: str = "output.mp3") -> str:
    """Converts text to speech using OpenAI TTS."""
    try:
        client = get_client()
        response = client.audio.speech.create(
            model="tts-1", voice="alloy", input=text)
        # Use write_to_file instead of stream_to_file (deprecation fix)
        response.write_to_file(output_filepath)
        return f"Successfully generated speech to {output_filepath}"
    except Exception as e:
        return f"Error generating speech: {str(e)}"
