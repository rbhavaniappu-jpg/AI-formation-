import json
import os
import chromadb

# Initialize ChromaDB in ephemeral mode (in-memory) to avoid filesystem issues
# while still providing a robust vector store for the agent.
client = chromadb.EphemeralClient()
collection = client.get_or_create_collection(name="jarvis_memories")

def save_memory(fact: str) -> str:
    """Saves a new fact to long-term memory using ChromaDB."""
    try:
        # Avoid exact duplicates
        existing = collection.get(where={"fact": fact})
        if existing and existing['ids']:
            return f"I already know that: '{fact}'"

        memory_id = os.urandom(8).hex()
        collection.add(
            documents=[fact],
            metadatas=[{"fact": fact}],
            ids=[memory_id]
        )
        return f"Successfully remembered: '{fact}'"
    except Exception as e:
        return f"Error saving memory: {str(e)}"

def recall_memories() -> str:
    """Returns all stored memories."""
    try:
        results = collection.get()
        memories = results.get('documents', [])
        if not memories:
            return "I don't have any long-term memories yet."
        return "Here is what I remember:\n" + "\n".join(f"- {m}" for m in memories)
    except Exception as e:
        return f"Error recalling memories: {str(e)}"

def query_memories(query: str, n_results: int = 3) -> str:
    """Performs a similarity search in ChromaDB."""
    try:
        results = collection.query(
            query_texts=[query],
            n_results=n_results
        )
        memories = results.get('documents', [[]])[0]
        if not memories:
            return f"No memories found related to '{query}'."
        return f"Top memories related to '{query}':\n" + "\n".join(f"- {m}" for m in memories)
    except Exception as e:
        return f"Error querying memories: {str(e)}"
