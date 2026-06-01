import sys
import os
import threading
import time
import psutil
from agent import Agent

def proactive_monitoring(jarvis: Agent):
    """
    Background thread that monitors the system and prompts Jarvis proactively
    if resource usage exceeds thresholds.
    """
    while True:
        try:
            # Check CPU and RAM every 30 seconds
            cpu = psutil.cpu_percent(interval=1)
            mem = psutil.virtual_memory().percent

            if cpu > 90 or mem > 90:
                warning_prompt = (
                    f"PROACTIVE ALERT: System usage is high! CPU is at {cpu}% and RAM is at {mem}%. "
                    "Analyze the situation, suggest to the user what might be causing it, and ask if they want you to take action."
                )
                print(f"\n\n[Jarvis is thinking proactively...]\n")
                response = jarvis.chat(warning_prompt)
                print(f"\nJarvis: {response}\n")
                print("You: ", end="", flush=True)

                # Sleep for longer if we just fired an alert to avoid spam
                time.sleep(300)
            else:
                time.sleep(30)
        except Exception:
            time.sleep(30)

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

    # Start the proactive monitoring thread
    monitor_thread = threading.Thread(target=proactive_monitoring, args=(jarvis,), daemon=True)
    monitor_thread.start()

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
