# # app/config.py - UPDATED (Remove exposed API key)
# import os
# from dotenv import load_dotenv

# # Load .env
# load_dotenv()

# # OpenAI configuration
# OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
# OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

# # MongoDB configuration
# MONGO_URI = os.getenv("MONGO_URI")

# # Application settings
# MAX_CONTEXT_CHARS = 60000


# app/config.py - UPDATED for OpenRouter
import os
from dotenv import load_dotenv

# Load .env
load_dotenv()

# OpenRouter configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")  # This should contain your OpenRouter API key
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "openai/gpt-4o-mini")
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "https://openrouter.ai/api/v1")

# Application settings
APP_NAME = os.getenv("APP_NAME", "Personal Learning Assistant")
APP_URL = os.getenv("APP_URL", "http://localhost:3000")

# MongoDB configuration
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")

# Application settings
MAX_CONTEXT_CHARS = int(os.getenv("MAX_CONTEXT_CHARS", "60000"))