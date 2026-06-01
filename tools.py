import subprocess
import os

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
    }
]

# Map names to actual functions
AVAILABLE_FUNCTIONS = {
    "run_shell_command": run_shell_command,
    "read_file": read_file,
    "write_file": write_file,
    "list_files": list_files,
}
