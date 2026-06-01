from memory import save_memory, recall_memories, query_memories
import os
import shutil

def test_memory():
    # Clean up previous test data if any
    if os.path.exists("chroma_db"):
        try:
            shutil.rmtree("chroma_db")
        except:
            pass

    print("Testing save_memory...")
    print(save_memory("The user's favorite color is blue."))
    print(save_memory("Jarvis is an AI agent."))

    print("\nTesting recall_memories...")
    print(recall_memories())

    print("\nTesting query_memories...")
    print(query_memories("What is the user's favorite color?"))
    print(query_memories("Who is Jarvis?"))

if __name__ == "__main__":
    test_memory()
