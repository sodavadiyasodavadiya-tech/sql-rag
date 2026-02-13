"""
Test script to demonstrate token counting in the chatbot.
Shows input tokens, output tokens, and total tokens for each question-answer pair.
"""

import logging
from chatbot import MultilingualDBChatbot

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def print_separator():
    print("\n" + "="*80 + "\n")


def print_token_info(token_info):
    """Print token usage information in a formatted way."""
    print("\n📊 TOKEN USAGE:")
    print("-" * 80)
    print(f"  • Input Tokens:  {token_info.get('input_tokens', 0):,}")
    print(f"  • Output Tokens: {token_info.get('output_tokens', 0):,}")
    print(f"  • Total Tokens:  {token_info.get('total_tokens', 0):,}")
    print(f"  • Model Used:    {token_info.get('model', 'unknown')}")
    print("-" * 80)


def test_token_counting():
    """Test token counting with sample queries."""
    print_separator()
    print("🧪 TOKEN COUNTING DEMONSTRATION")
    print_separator()
    
    # Initialize chatbot
    chatbot = MultilingualDBChatbot()
    print(f"✅ Chatbot initialized with session ID: {chatbot.session_id}\n")
    
    # Test queries
    test_queries = [
        "Show me Nike running shoes",
        "Which one is the cheapest?",
        "What sizes are available for that shoe?",
        "Show me all Adidas shoes under ₹2000"
    ]
    
    total_input_tokens = 0
    total_output_tokens = 0
    total_tokens = 0
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n🔹 QUESTION {i}:")
        print(f"   \"{query}\"")
        print()
        
        # Process query
        response = chatbot.process_query(query)
        
        if response.get("success"):
            # Print answer
            print(f"💬 ANSWER:")
            answer = response.get("answer", "")
            # Print first 200 characters of answer
            if len(answer) > 200:
                print(f"   {answer[:200]}...")
            else:
                print(f"   {answer}")
            
            # Print token usage
            if "token_usage" in response:
                token_info = response["token_usage"]
                print_token_info(token_info)
                
                # Accumulate totals
                total_input_tokens += token_info.get('input_tokens', 0)
                total_output_tokens += token_info.get('output_tokens', 0)
                total_tokens += token_info.get('total_tokens', 0)
            else:
                print("\n⚠️  No token usage information available")
        else:
            print(f"❌ Error: {response.get('error', 'Unknown error')}")
        
        print("\n" + "-"*80)
    
    # Print summary
    print_separator()
    print("📈 SESSION SUMMARY")
    print_separator()
    print(f"Total Questions Asked: {len(test_queries)}")
    print(f"\n💰 CUMULATIVE TOKEN USAGE:")
    print("-" * 80)
    print(f"  • Total Input Tokens:  {total_input_tokens:,}")
    print(f"  • Total Output Tokens: {total_output_tokens:,}")
    print(f"  • Grand Total Tokens:  {total_tokens:,}")
    print("-" * 80)
    
    # Calculate average
    if len(test_queries) > 0:
        avg_input = total_input_tokens / len(test_queries)
        avg_output = total_output_tokens / len(test_queries)
        avg_total = total_tokens / len(test_queries)
        
        print(f"\n📊 AVERAGE PER QUESTION:")
        print("-" * 80)
        print(f"  • Avg Input Tokens:  {avg_input:,.1f}")
        print(f"  • Avg Output Tokens: {avg_output:,.1f}")
        print(f"  • Avg Total Tokens:  {avg_total:,.1f}")
        print("-" * 80)
    
    print_separator()
    print("✅ Token counting test completed!")
    print_separator()


def test_single_query():
    """Test a single query with detailed token breakdown."""
    print_separator()
    print("🔍 SINGLE QUERY TOKEN ANALYSIS")
    print_separator()
    
    chatbot = MultilingualDBChatbot()
    
    query = "Show me all shoes with rating above 4.5"
    print(f"Question: \"{query}\"\n")
    
    response = chatbot.process_query(query)
    
    if response.get("success"):
        print(f"✅ Success!\n")
        print(f"Answer:\n{response.get('answer', '')}\n")
        
        if "token_usage" in response:
            token_info = response["token_usage"]
            print_token_info(token_info)
            
            # Calculate cost estimate (example rates)
            # These are approximate rates - adjust based on actual pricing
            input_cost_per_1k = 0.00015  # $0.00015 per 1K input tokens (Gemini Flash)
            output_cost_per_1k = 0.0006  # $0.0006 per 1K output tokens (Gemini Flash)
            
            input_tokens = token_info.get('input_tokens', 0)
            output_tokens = token_info.get('output_tokens', 0)
            
            input_cost = (input_tokens / 1000) * input_cost_per_1k
            output_cost = (output_tokens / 1000) * output_cost_per_1k
            total_cost = input_cost + output_cost
            
            print(f"\n💵 ESTIMATED COST (Gemini 2.5 Flash rates):")
            print("-" * 80)
            print(f"  • Input Cost:  ${input_cost:.6f}")
            print(f"  • Output Cost: ${output_cost:.6f}")
            print(f"  • Total Cost:  ${total_cost:.6f}")
            print("-" * 80)
    else:
        print(f"❌ Error: {response.get('error', 'Unknown error')}")
    
    print_separator()


if __name__ == "__main__":
    try:
        # Run token counting test
        test_token_counting()
        
        # Uncomment to run single query analysis
        # test_single_query()
        
    except Exception as e:
        logger.error(f"Test failed: {e}", exc_info=True)
        print(f"\n❌ Error: {e}\n")
