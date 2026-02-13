"""
Streamlit Web Application for Multilingual Database Chatbot
"""

import streamlit as st
import pandas as pd
import os
import logging
from chatbot import MultilingualDBChatbot
from db_connection import DatabaseConnection
from config import DB_TYPE, SQLITE_DB_PATH

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Run SQLite setup if needed (for HF Spaces)
if DB_TYPE == 'sqlite' and not os.path.exists(SQLITE_DB_PATH):
    with st.spinner("Preparing database for first run..."):
        try:
            from setup_sqlite_hf import setup_sqlite_db
            setup_sqlite_db()
            st.success("Database initialized successfully!")
        except Exception as e:
            st.error(f"Failed to initialize database: {e}")
            logger.error(f"Setup failed: {e}")

# Page configuration
st.set_page_config(
    page_title="Multilingual DB Chatbot",
    page_icon="🤖",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .chat-message {
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
        line-height: 1.6;
        white-space: pre-wrap;
        word-wrap: break-word;
    }
    .user-message {
        background-color: #e3f2fd;
        border-left: 4px solid #2196f3;
        color: #003d82;
    }
    .user-message strong,
    .user-message b,
    .user-message h1,
    .user-message h2,
    .user-message h3,
    .user-message h4,
    .user-message h5,
    .user-message h6,
    .user-message em,
    .user-message i,
    .user-message p,
    .user-message li,
    .user-message span {
        color: #003d82 !important;
    }
    .assistant-message {
        background-color: #f1f8e9;
        border-left: 4px solid #8bc34a;
        color: #2e7d32;
    }
    .assistant-message strong,
    .assistant-message b,
    .assistant-message h1,
    .assistant-message h2,
    .assistant-message h3,
    .assistant-message h4,
    .assistant-message h5,
    .assistant-message h6,
    .assistant-message em,
    .assistant-message i,
    .assistant-message p,
    .assistant-message li,
    .assistant-message span {
        color: #2e7d32 !important;
    }
    .metadata {
        font-size: 0.8rem;
        color: #555;
        margin-top: 0.5rem;
        padding-top: 0.5rem;
        border-top: 1px solid rgba(0,0,0,0.1);
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state with persistent session ID
if 'chatbot' not in st.session_state:
    st.session_state.chatbot = None
if 'messages' not in st.session_state:
    st.session_state.messages = []

# Get session_id from query params or create new one
query_params = st.query_params
if 'session_id' not in st.session_state:
    # Try to get from URL query params first
    if 'session_id' in query_params:
        st.session_state.session_id = query_params['session_id']
        logger.info(f"Restored session from URL: {st.session_state.session_id}")
    else:
        st.session_state.session_id = None

def initialize_chatbot():
    """Initialize the chatbot with persistent session ID"""
    try:
        if st.session_state.chatbot is None:
            # Use existing session_id if available, otherwise create new
            st.session_state.chatbot = MultilingualDBChatbot(session_id=st.session_state.session_id)
            st.session_state.session_id = st.session_state.chatbot.session_id
            
            # Store session_id in URL query params for persistence
            st.query_params['session_id'] = st.session_state.session_id
            
            # Load chat history from database if session was restored
            if st.session_state.session_id:
                chat_history = st.session_state.chatbot.get_chat_history(limit=50)
                
                # Convert database format to UI format
                if chat_history and len(chat_history) > 0:
                    st.session_state.messages = []
                    for msg in chat_history:
                        # Prepare metadata
                        metadata_parts = []
                        if msg.get('detected_language'):
                            metadata_parts.append(f"Language: {msg['detected_language']}")
                        if msg.get('sql_query'):
                            metadata_parts.append(f"SQL: {msg['sql_query']}")
                        
                        metadata = " | ".join(metadata_parts) if metadata_parts else None
                        
                        st.session_state.messages.append({
                            'role': msg['role'],
                            'content': msg['message'],
                            'metadata': metadata
                        })
                    
                    logger.info(f"Loaded {len(chat_history)} messages from database for session {st.session_state.session_id}")
                    st.success(f"✅ Session restored! Loaded {len(chat_history)} previous messages.")
                else:
                    st.success(f"✅ Chatbot initialized! Session ID: {st.session_state.session_id}")
            else:
                st.success(f"✅ Chatbot initialized! Session ID: {st.session_state.session_id}")
        return True
    except Exception as e:
        st.error(f"❌ Error initializing chatbot: {str(e)}")
        logger.error(f"Error initializing chatbot: {e}", exc_info=True)
        return False

def display_message(role, content, metadata=None):
    """Display a chat message"""
    css_class = "user-message" if role == "user" else "assistant-message"
    icon = "👤" if role == "user" else "🤖"
    
    # Convert newlines to HTML breaks for proper display
    formatted_content = content.replace('\n', '<br>')
    
    st.markdown(f"""
    <div class="chat-message {css_class}">
        <strong>{icon} {role.capitalize()}:</strong><br>
        {formatted_content}
        {f'<div class="metadata">{metadata}</div>' if metadata else ''}
    </div>
    """, unsafe_allow_html=True)

# Main UI
st.markdown('<div class="main-header">🌍 Multilingual Database Chatbot</div>', unsafe_allow_html=True)

st.markdown("""
Ask questions about your database in **any language** (English, Hindi, Gujarati, etc.)!
The chatbot will understand your question, query the database, and provide answers in your language.
""")

# Auto-initialize chatbot if session_id exists but chatbot is not initialized
if st.session_state.session_id and st.session_state.chatbot is None:
    with st.spinner("🔄 Restoring your session..."):
        initialize_chatbot()

# Sidebar
with st.sidebar:
    st.header("⚙️ Settings")
    
    # Initialize button
    if st.button("🚀 Initialize Chatbot", type="primary"):
        initialize_chatbot()
    
    # Connection status
    st.subheader("📊 Connection Status")
    if st.button("Test Database Connection"):
        try:
            if DatabaseConnection.test_connection():
                st.success("✅ Database connected!")
            else:
                st.error("❌ Database connection failed")
        except Exception as e:
            st.error(f"❌ Error: {str(e)}")
    
    # Session info
    if st.session_state.session_id:
        st.subheader("📝 Session Info")
        st.info(f"Session ID: {st.session_state.session_id[:8]}...")
    
    # Clear history
    if st.button("🗑️ Clear Chat History"):
        if st.session_state.chatbot:
            st.session_state.chatbot.clear_history()
            st.session_state.messages = []
            st.success("Chat history cleared!")
        else:
            st.warning("Please initialize chatbot first")
    
    # Refresh schema
    if st.button("🔄 Refresh Database Schema"):
        if st.session_state.chatbot:
            st.session_state.chatbot.refresh_schema()
            st.success("Schema refreshed!")
        else:
            st.warning("Please initialize chatbot first")
    
    # Example queries
    st.subheader("💡 Example Queries")
    st.markdown("""
    **English:**
    - What is SQL?
    - Show me all records
    - Count total entries
    
    **Hindi:**
    - कुल रिकॉर्ड कितने हैं?
    - डेटा दिखाओ
    
    **Gujarati:**
    - કુલ રેકોર્ડ કેટલા છે?
    - ડેટા બતાવો
    """)

# Main chat area
st.header("💬 Chat")

# Display chat history
for msg in st.session_state.messages:
    display_message(
        msg['role'],
        msg['content'],
        msg.get('metadata')
    )

# Chat input
user_input = st.chat_input("Ask a question in any language... (Separate multiple questions with new lines)")

if user_input:
    if not st.session_state.chatbot:
        st.warning("⚠️ Please initialize the chatbot first using the sidebar button!")
    else:
        # Split input by newlines to handle multiple questions
        questions = [q.strip() for q in user_input.split('\n') if q.strip()]
        
        if len(questions) == 1:
            # Single question - process normally
            st.session_state.messages.append({
                'role': 'user',
                'content': questions[0]
            })
            
            with st.spinner("🤔 Thinking..."):
                response = st.session_state.chatbot.process_query(questions[0])
            
            # Prepare metadata
            metadata_parts = []
            if response.get('detected_language'):
                metadata_parts.append(f"Language: {response['detected_language']}")
            if response.get('query_type'):
                metadata_parts.append(f"Type: {response['query_type']}")
            if response.get('sql_query'):
                metadata_parts.append(f"SQL: {response['sql_query']}")
            if response.get('num_results') is not None:
                metadata_parts.append(f"Results: {response['num_results']} rows")
            
            # Add token usage information
            if response.get('token_usage'):
                token_info = response['token_usage']
                metadata_parts.append(f"📊 Tokens: {token_info.get('input_tokens', 0)}↓ + {token_info.get('output_tokens', 0)}↑ = {token_info.get('total_tokens', 0)} total")
            
            metadata = " | ".join(metadata_parts) if metadata_parts else None
            
            st.session_state.messages.append({
                'role': 'assistant',
                'content': response['answer'],
                'metadata': metadata
            })
        else:
            # Multiple questions - combine them
            # Display all questions together
            combined_questions = "\n".join([f"{i+1}. {q}" for i, q in enumerate(questions)])
            st.session_state.messages.append({
                'role': 'user',
                'content': combined_questions
            })
            
            # Process each question and collect answers
            all_responses = []
            all_metadata = []
            
            for idx, question in enumerate(questions):
                with st.spinner(f"🤔 Processing question {idx + 1} of {len(questions)}..."):
                    response = st.session_state.chatbot.process_query(question)
                    all_responses.append(response)
                    
                    # Collect metadata
                    metadata_parts = []
                    if response.get('detected_language'):
                        metadata_parts.append(f"Lang: {response['detected_language']}")
                    if response.get('query_type'):
                        metadata_parts.append(f"Type: {response['query_type']}")
                    if response.get('sql_query'):
                        metadata_parts.append(f"SQL: {response['sql_query'][:50]}...")
                    if response.get('num_results') is not None:
                        metadata_parts.append(f"{response['num_results']} rows")
                    if response.get('token_usage'):
                        token_info = response['token_usage']
                        metadata_parts.append(f"Tokens: {token_info.get('total_tokens', 0)}")
                    
                    all_metadata.append(" | ".join(metadata_parts) if metadata_parts else "")
            
            
            # Combine all answers into a list format with HTML structure
            combined_answer = f"<div style='margin-bottom: 1rem;'><strong style='font-size: 1.1em;'>📋 Answers to your {len(questions)} questions:</strong></div>\n\n"
            
            for idx, (question, response) in enumerate(zip(questions, all_responses)):
                combined_answer += f"<div style='margin-bottom: 1.5rem;'>\n"
                combined_answer += f"<div style='font-weight: bold; color: #1976d2; margin-bottom: 0.5rem;'>{idx + 1}. {question}</div>\n"
                combined_answer += f"<div style='padding-left: 1rem; border-left: 3px solid #e0e0e0;'>{response['answer']}</div>\n"
                combined_answer += f"</div>\n\n"
            
            # Combine metadata
            combined_metadata = f"Processed {len(questions)} questions | " + " | ".join(set([m for m in all_metadata if m]))
            
            st.session_state.messages.append({
                'role': 'assistant',
                'content': combined_answer.strip(),
                'metadata': combined_metadata
            })
        
        # Rerun to display new messages
        st.rerun()

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; font-size: 0.9rem;">
    Built with ❤️ using Streamlit | Supports English, Hindi, Gujarati, and more!
</div>
""", unsafe_allow_html=True)
