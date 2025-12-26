import os
from dotenv import load_dotenv

# Load variables from .env file into environment
load_dotenv()

# --- PAGE CONFIG ---
ST_PAGE_TITLE = "AutoAgent: Ultimate Edition"
CSV_FILENAME = "data/pre-owned cars.csv"

# --- API CREDENTIALS ---
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise ValueError("❌ GROQ_API_KEY not found! Please check your .env file.")

# --- EMAIL CREDENTIALS ---
SENDER_EMAIL = os.getenv("SENDER_EMAIL")
SENDER_PASSWORD = os.getenv("SENDER_PASSWORD")

# Handle multiple emails safely (stored as comma-separated string in env)
receiver_env = os.getenv("RECEIVER_EMAILS", "abu031204@gmail.com")
RECEIVER_EMAILS = [email.strip() for email in receiver_env.split(",")]

# Set Environment Variable for libraries that need it (like LangChain)
os.environ["GROQ_API_KEY"] = GROQ_API_KEY