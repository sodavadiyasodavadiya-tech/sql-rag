"""
Test script to demonstrate the hybrid context approach.
This shows how the chatbot now uses both summary and recent messages.
"""

import logging
from chat_memory import ChatMemory

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def test_hybrid_context():
    """Test the hybrid context retrieval."""
    print("\n" + "="*60)
    print("HYBRID CONTEXT APPROACH - DEMONSTRATION")
    print("="*60 + "\n")
    
    # Initialize chat memory
    memory = ChatMemory()
    
    # Generate a test session
    session_id = ChatMemory.generate_session_id()
    print(f"📝 Test Session ID: {session_id}\n")
    
    # Simulate a conversation
    print("🔄 Simulating a conversation...\n")
    
    messages = [
        ("user", "Show me Nike running shoes"),
        ("assistant", "I found 15 Nike running shoes. Here are the top options..."),
        ("user", "Which one is the cheapest?"),
        ("assistant", "The cheapest Nike running shoe is priced at ₹1,213."),
        ("user", "What sizes are available?"),
        ("assistant", "Available sizes are 6, 7, 8, 9, and 10."),
        ("user", "Show me Adidas shoes now"),
        ("assistant", "I found 20 Adidas shoes. Here are some recommendations..."),
        ("user", "What about the previous Nike shoe?"),
        ("assistant", "The Nike shoe we discussed earlier (₹1,213) is available in grey color."),
    ]
    
    # Save all messages
    for i, (role, message) in enumerate(messages, 1):
        memory.save_message(
            session_id=session_id,
            role=role,
            message=message,
            detected_language="en"
        )
        print(f"  [{i}] {role}: {message[:50]}...")
    
    print("\n" + "-"*60 + "\n")
    
    # Get hybrid context
    print("🔍 Retrieving HYBRID CONTEXT...\n")
    hybrid_context = memory.get_hybrid_context(session_id, num_recent_messages=5)
    
    # Display summary
    print("📊 LONG-TERM MEMORY (Summary):")
    print("-" * 60)
    if hybrid_context.get("summary"):
        print(f"{hybrid_context['summary']}\n")
    else:
        print("No summary available yet.\n")
    
    # Display recent messages
    print("💬 IMMEDIATE CONTEXT (Last 5 Messages):")
    print("-" * 60)
    if hybrid_context.get("recent_messages"):
        for msg in hybrid_context["recent_messages"]:
            role = msg.get("role", "unknown")
            message = msg.get("message", "")
            print(f"  • {role}: {message}")
    else:
        print("No recent messages available.\n")
    
    print("\n" + "="*60)
    print("✅ HYBRID APPROACH BENEFITS:")
    print("="*60)
    print("1. Summary provides context about Nike shoes from earlier")
    print("2. Recent messages show the Adidas discussion")
    print("3. Bot can answer 'What about the previous Nike shoe?'")
    print("   because it has BOTH the summary AND recent context")
    print("="*60 + "\n")
    
    # Cleanup
    memory.clear_session_history(session_id)
    print("🧹 Test session cleaned up.\n")


def compare_approaches():
    """Compare different context approaches."""
    print("\n" + "="*60)
    print("CONTEXT STRATEGY COMPARISON")
    print("="*60 + "\n")
    
    memory = ChatMemory()
    session_id = ChatMemory.generate_session_id()
    
    # Add 10 messages
    for i in range(10):
        memory.save_message(
            session_id=session_id,
            role="user" if i % 2 == 0 else "assistant",
            message=f"Message {i+1} content here...",
            detected_language="en"
        )
    
    print("📌 APPROACH 1: Last N Messages Only")
    print("-" * 60)
    recent_only = memory.get_recent_context(session_id, num_messages=5)
    print(f"  • Messages retrieved: {len(recent_only)}")
    print(f"  • Estimated tokens: ~250-500")
    print(f"  • Long-term memory: ❌ None")
    print(f"  • Immediate context: ✅ Full details\n")
    
    print("📌 APPROACH 2: Summary Only")
    print("-" * 60)
    summary_only = memory.get_summary_context(session_id)
    if summary_only:
        print(f"  • Summary length: {len(summary_only)} chars")
        print(f"  • Estimated tokens: ~50-100")
        print(f"  • Long-term memory: ✅ Full history")
        print(f"  • Immediate context: ❌ May lose details\n")
    else:
        print("  • No summary available\n")
    
    print("📌 APPROACH 3: Hybrid (Summary + Recent Messages)")
    print("-" * 60)
    hybrid = memory.get_hybrid_context(session_id, num_recent_messages=5)
    print(f"  • Summary: {'✅ Available' if hybrid.get('summary') else '❌ Not available'}")
    print(f"  • Recent messages: {len(hybrid.get('recent_messages', []))}")
    print(f"  • Estimated tokens: ~300-600")
    print(f"  • Long-term memory: ✅ Full history")
    print(f"  • Immediate context: ✅ Full details")
    print(f"  • Best of both worlds: ✅✅✅\n")
    
    print("="*60)
    print("🏆 WINNER: Hybrid Approach")
    print("="*60 + "\n")
    
    # Cleanup
    memory.clear_session_history(session_id)


if __name__ == "__main__":
    try:
        test_hybrid_context()
        compare_approaches()
    except Exception as e:
        logger.error(f"Test failed: {e}", exc_info=True)
        print(f"\n❌ Error: {e}\n")
