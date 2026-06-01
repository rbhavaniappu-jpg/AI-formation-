import subprocess
import os
import base64
import mimetypes
import psutil
from memory import save_memory, recall_memories, query_memories
from audio import speech_to_text, text_to_speech

def run_shell_command(command: str) -> str:
    """
    Executes a shell command and returns the output. Requires user confirmation before execution.
    """
    print(f"\n⚠️  Jarvis wants to execute the following command:")
    print(f"    > {command}")

    # Simple loop to ensure we get a y/n answer
    while True:
        try:
            user_input = input("Allow execution? (y/n): ").strip().lower()
            if user_input in ['y', 'yes']:
                try:
                    result = subprocess.run(command, shell=True, capture_output=True, text=True, check=True)
                    return result.stdout
                except subprocess.CalledProcessError as e:
                    return f"Error executing command: {e.stderr}"
                except Exception as e:
                    return f"Unexpected error: {str(e)}"
            elif user_input in ['n', 'no']:
                return "Execution cancelled by user."
            else:
                print("Please enter 'y' or 'n'.")
        except EOFError:
            # Handle case where input fails (e.g. non-interactive environments during tests)
            return "Execution cancelled (EOF)."

def read_file(filepath: str) -> str:
    """
    Reads the content of a file.
    """
    try:
        with open(filepath, 'r') as f:
            return f.read()
    except Exception as e:
        return f"Error reading file {filepath}: {str(e)}"

def write_file(filepath: str, content: str) -> str:
    """
    Writes content to a file.
    """
    try:
        with open(filepath, 'w') as f:
            f.write(content)
        return f"Successfully wrote to {filepath}"
    except Exception as e:
        return f"Error writing to file {filepath}: {str(e)}"

def list_files(directory: str = ".") -> str:
    """
    Lists all files in a directory.
    """
    try:
        files = os.listdir(directory)
        return "\n".join(files)
    except Exception as e:
        return f"Error listing files in {directory}: {str(e)}"

def get_system_stats() -> str:
    """
    Returns current system statistics: CPU, RAM, and Disk usage.
    """
    try:
        cpu_percent = psutil.cpu_percent(interval=0.5)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')

        stats = (
            f"System Statistics:\n"
            f"- CPU Usage: {cpu_percent}%\n"
            f"- RAM Usage: {memory.percent}% (Used: {memory.used / (1024**3):.2f}GB / Total: {memory.total / (1024**3):.2f}GB)\n"
            f"- Disk Usage (/): {disk.percent}% (Used: {disk.used / (1024**3):.2f}GB / Total: {disk.total / (1024**3):.2f}GB)"
        )
        return stats
    except Exception as e:
        return f"Error retrieving system stats: {str(e)}"

def remember_fact(fact: str) -> str:
    """Saves a fact to long-term memory."""
    return save_memory(fact)

def list_memories() -> str:
    """Recalls all facts from long-term memory."""
    return recall_memories()

def search_memories(query: str) -> str:
    """Searches long-term memory for relevant facts."""
    return query_memories(query)

def transcribe_audio(filepath: str) -> str:
    """Transcribes an audio file to text."""
    return speech_to_text(filepath)

def speak_text(text: str, output_filepath: str = "output.mp3") -> str:
    """Converts text to an audio file."""
    return text_to_speech(text, output_filepath)

def analyze_image(filepath: str, prompt: str) -> str:
    """
    Reads an image from disk, encodes it, and sends it to the vision model for analysis.
    """
    print(f"\n👁️  Jarvis is analyzing image: {filepath}")
    if not os.path.exists(filepath):
        return f"Error: Image file {filepath} not found."

    try:
        # Determine the mime type
        mime_type, _ = mimetypes.guess_type(filepath)
        if not mime_type or not mime_type.startswith('image/'):
            return f"Error: File {filepath} does not appear to be an image."

        with open(filepath, "rb") as image_file:
            base64_image = base64.b64encode(image_file.read()).decode('utf-8')

        # We perform a direct vision API call here since tools usually return strings
        from openai import OpenAI
        client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY", ""))

        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:{mime_type};base64,{base64_image}"
                            }
                        }
                    ]
                }
            ]
        )
        return response.choices[0].message.content

    except Exception as e:
        return f"Error analyzing image: {str(e)}"


# Define the tools schemas for the LLM
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "run_shell_command",
            "description": "Executes a shell command on the host system and returns its output.",
            "parameters": {
                "type": "object",
                "properties": {
                    "command": {
                        "type": "string",
                        "description": "The bash shell command to execute."
                    }
                },
                "required": ["command"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Reads the content of a file.",
            "parameters": {
                "type": "object",
                "properties": {
                    "filepath": {
                        "type": "string",
                        "description": "The path to the file to read."
                    }
                },
                "required": ["filepath"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Writes content to a file, overwriting existing content.",
            "parameters": {
                "type": "object",
                "properties": {
                    "filepath": {
                        "type": "string",
                        "description": "The path to the file."
                    },
                    "content": {
                        "type": "string",
                        "description": "The content to write to the file."
                    }
                },
                "required": ["filepath", "content"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "list_files",
            "description": "Lists all files and directories in the given directory.",
            "parameters": {
                "type": "object",
                "properties": {
                    "directory": {
                        "type": "string",
                        "description": "The path to the directory. Defaults to current directory '.' if not provided."
                    }
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "analyze_image",
            "description": "Analyzes an image file from the local disk using a vision model. Provide a specific prompt asking what you want to know about the image.",
            "parameters": {
                "type": "object",
                "properties": {
                    "filepath": {
                        "type": "string",
                        "description": "The local path to the image file."
                    },
                    "prompt": {
                        "type": "string",
                        "description": "Instructions for what to look for or analyze in the image."
                    }
                },
                "required": ["filepath", "prompt"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_system_stats",
            "description": "Retrieves current system statistics including CPU, RAM, and Disk usage.",
            "parameters": {
                "type": "object",
                "properties": {}
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "remember_fact",
            "description": "Saves a user fact or preference to long-term memory.",
            "parameters": {
                "type": "object",
                "properties": {
                    "fact": {
                        "type": "string",
                        "description": "The fact to remember."
                    }
                },
                "required": ["fact"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "list_memories",
            "description": "Recalls all stored facts from long-term memory.",
            "parameters": {
                "type": "object",
                "properties": {}
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_memories",
            "description": "Searches long-term memory for facts relevant to a query.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The search query."
                    }
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "transcribe_audio",
            "description": "Transcribes an audio file (mp3, wav, etc.) to text using Whisper.",
            "parameters": {
                "type": "object",
                "properties": {
                    "filepath": {
                        "type": "string",
                        "description": "Path to the audio file."
                    }
                },
                "required": ["filepath"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "speak_text",
            "description": "Converts text to a speech audio file using OpenAI TTS.",
            "parameters": {
                "type": "object",
                "properties": {
                    "text": {
                        "type": "string",
                        "description": "The text to speak."
                    },
                    "output_filepath": {
                        "type": "string",
                        "description": "Path to save the audio file. Defaults to 'output.mp3'."
                    }
                },
                "required": ["text"]
            }
        }
    }
]

# Map names to actual functions
AVAILABLE_FUNCTIONS = {
    "run_shell_command": run_shell_command,
    "read_file": read_file,
    "write_file": write_file,
    "list_files": list_files,
    "analyze_image": analyze_image,
    "get_system_stats": get_system_stats,
    "remember_fact": remember_fact,
    "list_memories": list_memories,
    "search_memories": search_memories,
    "transcribe_audio": transcribe_audio,
    "speak_text": speak_text,
}
