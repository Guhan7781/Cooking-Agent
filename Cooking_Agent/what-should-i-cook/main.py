import os
import sys

# Ensure current directory is in sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agent import CookingAgent

if __name__ == "__main__":
    try:
        agent = CookingAgent()
        agent.run()
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
        sys.exit(0)
