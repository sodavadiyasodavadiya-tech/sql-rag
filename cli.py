"""
Command-Line Interface for Multilingual Database Chatbot
"""

import sys
from chatbot import MultilingualDBChatbot
from db_connection import DatabaseConnection
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def print_banner():
    """Print welcome banner"""
    print("\n" + "="*60)
    print("🌍 MULTILINGUAL DATABASE CHATBOT")
    print("="*60)
    print("Ask questions in English, Hindi, Gujarati, or any language!")
    print("Type 'exit' or 'quit' to end the session")
    print("Type 'history' to view chat history")
    print("Type 'clear' to clear chat history")
    print("="*60 + "\n")


def print_response(response):
    """Print chatbot response with formatting"""
    print("\n" + "-"*60)
    print(f"🤖 Assistant: {response['answer']}")
    print("-"*60)
    
    # Print metadata
    if response.get('detected_language'):
        print(f"📝 Language: {response['detected_language']}")
    
    if response.get('query_type'):
        print(f"🔍 Query Type: {response['query_type']}")
    
    if response.get('sql_query'):
        print(f"💾 SQL: {response['sql_query']}")
    
    if response.get('num_results') is not None:
        print(f"📊 Results: {response['num_results']} rows")
    
    if not response['success'] and response.get('error'):
        print(f"⚠️ Error: {response['error']}")
    
    print("-"*60 + "\n")


def main():
    """Main CLI function"""
    print_banner()
    
    # Test database connection
    print("Testing database connection...")
    try:
        if DatabaseConnection.test_connection():
            print("✅ Database connection successful!\n")
        else:
            print("❌ Database connection failed!")
            sys.exit(1)
    except Exception as e:
        print(f"❌ Error connecting to database: {e}")
        sys.exit(1)
    
    # Initialize chatbot
    print("Initializing chatbot...")
    try:
        chatbot = MultilingualDBChatbot()
        print(f"✅ Chatbot initialized! Session ID: {chatbot.session_id}\n")
    except Exception as e:
        print(f"❌ Error initializing chatbot: {e}")
        sys.exit(1)
    
    # Main chat loop
    while True:
        try:
            # Get user input
            user_input = input("👤 You: ").strip()
            
            if not user_input:
                continue
            
            # Handle special commands
            if user_input.lower() in ['exit', 'quit', 'q']:
                print("\n👋 Goodbye! Have a great day!")
                break
            
            elif user_input.lower() == 'history':
                history = chatbot.get_chat_history()
                print("\n" + "="*60)
                print("📜 CHAT HISTORY")
                print("="*60)
                for msg in history:
                    role_icon = "👤" if msg['role'] == 'user' else "🤖"
                    print(f"{role_icon} {msg['role'].capitalize()}: {msg['message']}")
                    print(f"   Time: {msg['timestamp']}")
                    if msg.get('detected_language'):
                        print(f"   Language: {msg['detected_language']}")
                    print()
                print("="*60 + "\n")
                continue
            
            elif user_input.lower() == 'clear':
                chatbot.clear_history()
                print("✅ Chat history cleared!\n")
                continue
            
            elif user_input.lower() == 'refresh':
                chatbot.refresh_schema()
                print("✅ Database schema refreshed!\n")
                continue
            
            elif user_input.lower() == 'help':
                print("\n" + "="*60)
                print("📖 HELP")
                print("="*60)
                print("Commands:")
                print("  exit/quit - Exit the chatbot")
                print("  history   - View chat history")
                print("  clear     - Clear chat history")
                print("  refresh   - Refresh database schema")
                print("  help      - Show this help message")
                print("\nExamples:")
                print("  English: Show me all records")
                print("  Hindi: कुल रिकॉर्ड कितने हैं?")
                print("  Gujarati: કુલ રેકોર્ડ કેટલા છે?")
                print("="*60 + "\n")
                continue
            
            # Process query
            print("\n🤔 Processing your question...")
            response = chatbot.process_query(user_input)
            
            # Print response
            print_response(response)
            
        except KeyboardInterrupt:
            print("\n\n👋 Interrupted. Goodbye!")
            break
        except Exception as e:
            logger.error(f"Error in main loop: {e}", exc_info=True)
            print(f"\n❌ An error occurred: {e}\n")


if __name__ == "__main__":
    main()
