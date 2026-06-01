import json
import os

MEMORY_FILE = "memory.json"

def load_memories() -> list:
    """Loads long-term memories from the JSON file."""
    if not os.path.exists(MEMORY_FILE):
        return []
    try:
        with open(MEMORY_FILE, 'r') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading memory: {e}")
        return []

def save_memory(fact: str) -> str:
    """Saves a new fact to long-term memory."""
    memories = load_memories()
    if fact not in memories:
        memories.append(fact)
        try:
            with open(MEMORY_FILE, 'w') as f:
                json.dump(memories, f, indent=4)
            return f"Successfully remembered: '{fact}'"
        except Exception as e:
            return f"Error saving memory: {str(e)}"
    return f"I already know that: '{fact}'"

def recall_memories() -> str:
    """Returns all stored memories as a string."""
    memories = load_memories()
    if not memories:
        return "I don't have any long-term memories yet."
    return "Here is what I remember:\n" + "\n".join(f"- {m}" for m in memories)
