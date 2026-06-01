import sys
import os
from agent import Agent

def main():
    print("==================================================")
    print("🤖 Welcome to Jarvis! Your local AI system agent.")
    print("==================================================")

    if not os.environ.get("OPENAI_API_KEY"):
        print("\n⚠️  WARNING: OPENAI_API_KEY environment variable is not set.")
        print("Please set it to your OpenAI API key before running the agent.")
        print("Example: export OPENAI_API_KEY='sk-...'")
        print("==================================================\n")

    jarvis = Agent()

    print("Type 'exit' or 'quit' to stop.\n")

    while True:
        try:
            user_input = input("You: ")
            if user_input.lower() in ['exit', 'quit']:
                print("Jarvis: Goodbye!")
                break

            if not user_input.strip():
                continue

            response = jarvis.chat(user_input)
            print(f"\nJarvis: {response}\n")

        except KeyboardInterrupt:
            print("\nJarvis: Goodbye!")
            break
        except Exception as e:
            print(f"\nAn error occurred: {str(e)}\n")

if __name__ == "__main__":
    main()
