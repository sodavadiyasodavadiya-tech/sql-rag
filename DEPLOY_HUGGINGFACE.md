# Deploying to Hugging Face Spaces

This guide explains how to deploy your **Multilingual Footwear Chatbot** to Hugging Face Spaces using the newly added SQLite support.

## Prerequisites

1.  A [Hugging Face Account](https://huggingface.co/join).
2.  Your project files ready (which I've prepared for you).

## Step 1: Create a New Space

1.  Go to [huggingface.co/spaces](https://huggingface.co/spaces).
2.  Click **"Create new Space"**.
3.  **Space Name**: `footwear-chatbot` (or similar).
4.  **License**: `MIT` (optional).
5.  **SDK**: Select **Streamlit**.
6.  **Hardware**: `CPU basic (free)` is sufficient.
7.  **Visibility**: Public or Private.
8.  Click **"Create Space"**.

## Step 2: Upload Files

You can upload files directly via the browser or use Git. The browser method is easiest for a quick start.

**Upload these specific files:**
- `app.py`
- `chatbot.py`
- `chat_memory.py`
- `config.py`
- `db_connection.py`
- `language_handler.py`
- `router.py`
- `schema_loader.py`
- `session_summary.py`
- `setup_sqlite_hf.py`
- `sql_executor.py`
- `sql_validator.py`
- `text_to_sql.py`
- `answer_generator.py`
- `requirements.txt`
- `footwear_product_master_1000_rag_optimized.xlsx` (Critical! This contains your data)
- `.env.example` (Rename to `.env` locally for reference, but DO NOT upload your real `.env` with keys!)

**Note:** Do NOT upload the `__pycache__` folder or your local `.env` file containing real API keys.

## Step 3: Configure Environment Variables

Hugging Face Spaces uses "Secrets" for sensitive configurations.

1.  Go to the **"Settings"** tab of your Space.
2.  Scroll to **"Variables and secrets"**.
3.  Click **"New secret"** and add the following:

| Name | Value |
| :--- | :--- |
| `GROQ_API_KEY` | `gsk_...` (Your Groq API Key) |
| `GEMINI_API_KEY` | `...` (Your Gemini API Key if using it) |
| `DB_TYPE` | `sqlite` |
| `SQLITE_DB_PATH` | `footwear.db` |

**Important:** Setting `DB_TYPE` to `sqlite` triggers the automatic setup script I added. It will create a database from your Excel file automatically on the first run!

## Step 4: Run and Test

1.  Once files are uploaded and secrets are set, the Space will automatically build (you'll see a "Building" status).
2.  When the status changes to **"Running"**, click on the **"App"** tab.
3.  The first time it loads, you might see a spinner saying "Preparing database for first run...". This means it's converting your Excel file to a SQLite database.
4.  Once finished, you can chat with your bot!

## Deployment Checklist

- [ ] `requirements.txt` is uploaded.
- [ ] `footwear_product_master_1000_rag_optimized.xlsx` is uploaded.
- [ ] Secrets (`GROQ_API_KEY`, `DB_TYPE=sqlite`) are set in Settings.

## Troubleshooting

- **"Error: Database not found"**: Ensure you set `DB_TYPE` to `sqlite` in secrets.
- **"Module not found"**: Ensure `requirements.txt` is uploaded.
- **"OpenAI/Groq Error"**: Check your API key secrets.

Your app is now cloud-ready! 🚀
