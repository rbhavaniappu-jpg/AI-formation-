import os
from openai import OpenAI

# Initialize the OpenAI client
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY", ""))

def speech_to_text(audio_filepath: str) -> str:
    """
    Transcribes an audio file to text using OpenAI Whisper.
    """
    if not os.path.exists(audio_filepath):
        return f"Error: Audio file {audio_filepath} not found."

    try:
        with open(audio_filepath, "rb") as audio_file:
            transcript = client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file
            )
        return transcript.text
    except Exception as e:
        return f"Error transcribing audio: {str(e)}"

def text_to_speech(text: str, output_filepath: str = "output.mp3") -> str:
    """
    Converts text to speech using OpenAI TTS.
    """
    try:
        response = client.audio.speech.create(
            model="tts-1",
            voice="alloy",
            input=text
        )
        response.stream_to_file(output_filepath)
        return f"Successfully generated speech to {output_filepath}"
    except Exception as e:
        return f"Error generating speech: {str(e)}"
