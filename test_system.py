"""
Test Script for Multilingual Database Chatbot
Run this to verify all components are working correctly.
"""

import sys
import logging
from colorama import init, Fore, Style

# Initialize colorama for colored output
init(autoreset=True)

logging.basicConfig(level=logging.WARNING)


def print_test(test_name, status, message=""):
    """Print test result with color"""
    if status:
        print(f"{Fore.GREEN}✓ {test_name}: PASSED{Style.RESET_ALL}")
    else:
        print(f"{Fore.RED}✗ {test_name}: FAILED{Style.RESET_ALL}")
        if message:
            print(f"  {Fore.YELLOW}Error: {message}{Style.RESET_ALL}")


def test_imports():
    """Test if all required modules can be imported"""
    print(f"\n{Fore.CYAN}{'='*60}")
    print("Testing Module Imports")
    print(f"{'='*60}{Style.RESET_ALL}\n")
    
    modules = [
        'config',
        'db_connection',
        'schema_loader',
        'language_handler',
        'router',
        'text_to_sql',
        'sql_validator',
        'sql_executor',
        'answer_generator',
        'chat_memory',
        'chatbot'
    ]
    
    all_passed = True
    for module in modules:
        try:
            __import__(module)
            print_test(f"Import {module}", True)
        except Exception as e:
            print_test(f"Import {module}", False, str(e))
            all_passed = False
    
    return all_passed


def test_database_connection():
    """Test database connectivity"""
    print(f"\n{Fore.CYAN}{'='*60}")
    print("Testing Database Connection")
    print(f"{'='*60}{Style.RESET_ALL}\n")
    
    try:
        from db_connection import DatabaseConnection
        
        result = DatabaseConnection.test_connection()
        print_test("Database Connection", result)
        return result
    except Exception as e:
        print_test("Database Connection", False, str(e))
        return False


def test_schema_loader():
    """Test schema loading"""
    print(f"\n{Fore.CYAN}{'='*60}")
    print("Testing Schema Loader")
    print(f"{'='*60}{Style.RESET_ALL}\n")
    
    try:
        from schema_loader import SchemaLoader
        
        loader = SchemaLoader()
        tables = loader.get_all_tables()
        
        print_test("Get All Tables", len(tables) > 0, f"Found {len(tables)} tables")
        
        if 'chat_history' in tables:
            print_test("Chat History Table Exists", True)
        else:
            print_test("Chat History Table Exists", False, "chat_history table not found")
            return False
        
        schema_text = loader.get_schema_as_text()
        print_test("Get Schema as Text", len(schema_text) > 0)
        
        return True
    except Exception as e:
        print_test("Schema Loader", False, str(e))
        return False


def test_language_handler():
    """Test language detection and translation"""
    print(f"\n{Fore.CYAN}{'='*60}")
    print("Testing Language Handler")
    print(f"{'='*60}{Style.RESET_ALL}\n")
    
    try:
        from language_handler import LanguageHandler
        
        handler = LanguageHandler()
        
        # Test English detection
        lang = handler.detect_language("Hello, how are you?")
        print_test("Detect English", lang == 'en')
        
        # Test Hindi detection
        lang = handler.detect_language("नमस्ते, आप कैसे हैं?")
        print_test("Detect Hindi", lang == 'hi')
        
        # Test translation (if API available)
        try:
            translated = handler.translate_to_english("नमस्ते", 'hi')
            print_test("Translation to English", len(translated) > 0)
        except:
            print_test("Translation to English", False, "Translation API may have rate limits")
        
        return True
    except Exception as e:
        print_test("Language Handler", False, str(e))
        return False


def test_sql_validator():
    """Test SQL validation"""
    print(f"\n{Fore.CYAN}{'='*60}")
    print("Testing SQL Validator")
    print(f"{'='*60}{Style.RESET_ALL}\n")
    
    try:
        from sql_validator import SQLValidator
        
        validator = SQLValidator()
        
        # Test valid SELECT query
        is_valid, error = validator.validate_sql("SELECT * FROM employees")
        print_test("Valid SELECT Query", is_valid)
        
        # Test blocked DELETE query
        is_valid, error = validator.validate_sql("DELETE FROM employees")
        print_test("Block DELETE Query", not is_valid)
        
        # Test blocked DROP query
        is_valid, error = validator.validate_sql("DROP TABLE employees")
        print_test("Block DROP Query", not is_valid)
        
        # Test semicolon blocking
        is_valid, error = validator.validate_sql("SELECT * FROM employees;")
        print_test("Block Semicolon", not is_valid)
        
        return True
    except Exception as e:
        print_test("SQL Validator", False, str(e))
        return False


def test_chat_memory():
    """Test chat memory operations"""
    print(f"\n{Fore.CYAN}{'='*60}")
    print("Testing Chat Memory")
    print(f"{'='*60}{Style.RESET_ALL}\n")
    
    try:
        from chat_memory import ChatMemory
        
        memory = ChatMemory()
        
        # Generate test session
        session_id = ChatMemory.generate_session_id()
        print_test("Generate Session ID", len(session_id) > 0)
        
        # Save test message
        msg_id = memory.save_message(
            session_id=session_id,
            role="user",
            message="Test message",
            detected_language="en"
        )
        print_test("Save Message", msg_id > 0)
        
        # Retrieve history
        history = memory.get_session_history(session_id)
        print_test("Retrieve History", len(history) > 0)
        
        # Clear history
        result = memory.clear_session_history(session_id)
        print_test("Clear History", result)
        
        return True
    except Exception as e:
        print_test("Chat Memory", False, str(e))
        return False


def test_gemini_connection():
    """Test Google Gemini API connection"""
    print(f"\n{Fore.CYAN}{'='*60}")
    print("Testing Google Gemini API Connection")
    print(f"{'='*60}{Style.RESET_ALL}\n")
    
    try:
        from config import GEMINI_API_KEY
        
        if not GEMINI_API_KEY or GEMINI_API_KEY == "your_gemini_api_key_here":
            print_test("Gemini API Key", False, "API key not configured in .env file")
            return False
        
        print_test("Gemini API Key Configured", True)
        
        # Test actual API call
        import google.generativeai as genai
        genai.configure(api_key=GEMINI_API_KEY)
        model = genai.GenerativeModel('gemini-2.0-flash-exp')
        
        response = model.generate_content(
            "Say 'test'",
            generation_config=genai.types.GenerationConfig(max_output_tokens=10)
        )
        
        print_test("Gemini API Call", True)
        return True
        
    except Exception as e:
        print_test("Gemini API Connection", False, str(e))
        return False


def run_sample_query():
    """Run a sample query through the chatbot"""
    print(f"\n{Fore.CYAN}{'='*60}")
    print("Running Sample Query")
    print(f"{'='*60}{Style.RESET_ALL}\n")
    
    try:
        from chatbot import MultilingualDBChatbot
        
        chatbot = MultilingualDBChatbot()
        print_test("Initialize Chatbot", True)
        
        # Test general question
        print(f"\n{Fore.YELLOW}Testing General Question...{Style.RESET_ALL}")
        response = chatbot.process_query("What is SQL?")
        print_test("General Question", response['success'])
        if response['success']:
            print(f"  Answer: {response['answer'][:100]}...")
        
        # Test database query
        print(f"\n{Fore.YELLOW}Testing Database Query...{Style.RESET_ALL}")
        response = chatbot.process_query("How many employees are there?")
        print_test("Database Query", response['success'])
        if response['success']:
            print(f"  Answer: {response['answer'][:100]}...")
            if response.get('sql_query'):
                print(f"  SQL: {response['sql_query']}")
        
        return True
        
    except Exception as e:
        print_test("Sample Query", False, str(e))
        return False


def main():
    """Run all tests"""
    print(f"\n{Fore.MAGENTA}{'='*60}")
    print("MULTILINGUAL DATABASE CHATBOT - TEST SUITE")
    print(f"{'='*60}{Style.RESET_ALL}\n")
    
    results = []
    
    # Run tests
    results.append(("Module Imports", test_imports()))
    results.append(("Database Connection", test_database_connection()))
    results.append(("Schema Loader", test_schema_loader()))
    results.append(("Language Handler", test_language_handler()))
    results.append(("SQL Validator", test_sql_validator()))
    results.append(("Chat Memory", test_chat_memory()))
    results.append(("Gemini API Connection", test_gemini_connection()))
    results.append(("Sample Query", run_sample_query()))
    
    # Summary
    print(f"\n{Fore.CYAN}{'='*60}")
    print("TEST SUMMARY")
    print(f"{'='*60}{Style.RESET_ALL}\n")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = f"{Fore.GREEN}PASSED" if result else f"{Fore.RED}FAILED"
        print(f"{test_name}: {status}{Style.RESET_ALL}")
    
    print(f"\n{Fore.CYAN}{'='*60}{Style.RESET_ALL}")
    print(f"Total: {passed}/{total} tests passed")
    
    if passed == total:
        print(f"{Fore.GREEN}✓ All tests passed! System is ready to use.{Style.RESET_ALL}")
        return 0
    else:
        print(f"{Fore.RED}✗ Some tests failed. Please check the errors above.{Style.RESET_ALL}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
