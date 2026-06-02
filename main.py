#!/usr/bin/env python3
"""
Customer Service Agent CLI
Main entry point for the customer service agent.
"""

import sys
from pathlib import Path
from agent import CustomerServiceAgent
from dotenv import load_dotenv

dotenv_path = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=dotenv_path)


def print_welcome():
    """Print welcome message."""
    print("\n" + "=" * 70)
    print("  CUSTOMER SERVICE AGENT - Powered by OpenAI")
    print("=" * 70)
    print("\nHello! I'm your AI customer service agent. I can help you with:")
    print("  • Order information and tracking")
    print("  • Shipping status updates")
    print("  • Refund policy questions")
    print("  • Escalation to human agents")
    print("\nType 'help' for example queries, or 'quit' to exit.\n")


def print_help():
    """Print help with example queries."""
    print("\n" + "-" * 70)
    print("EXAMPLE QUERIES:")
    print("-" * 70)
    print("  • What's the status of order 1005?")
    print("  • Can I return my electronics?")
    print("  • When will order 1002 arrive?")
    print("  • What's the refund policy for clothing?")
    print("  • I received a damaged item, please help!")
    print("  • Can you tell me about order 1001?")
    print("-" * 70 + "\n")


def main():
    """Main CLI loop."""
    print_welcome()
    
    try:
        agent = CustomerServiceAgent()
    except ValueError as e:
        print(f"ERROR: {e}")
        print("\nPlease set your OPENAI_API_KEY in the .env file or as an environment variable.")
        sys.exit(1)
    
    while True:
        try:
            user_input = input("You: ").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() == "quit":
                print("\nThank you for using our customer service agent. Goodbye!")
                break
            
            if user_input.lower() == "help":
                print_help()
                continue
            
            if user_input.lower() == "reset":
                agent.reset_conversation()
                print("Conversation reset.\n")
                continue
            
            # Process the message
            response = agent.process_message(user_input)
            print(f"\nAgent: {response}\n")
            
        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"\nError: {e}")
            print("Please try again or type 'help' for examples.\n")


if __name__ == "__main__":
    main()
