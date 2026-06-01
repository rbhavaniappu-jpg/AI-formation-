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

def query_memories(query: str, n_results: int = 3) -> str:
    """Mock RAG: performs a simple keyword search in memories."""
    memories = load_memories()
    results = [m for m in memories if any(word.lower() in m.lower() for word in query.split())]
    if not results:
        return f"No memories found related to '{query}'."
    return f"Top memories related to '{query}':\n" + "\n".join(f"- {m}" for m in results[:n_results])
