"""Configuration module for the Multi-Agent Research Assistant.

Loads environment variables and defines model constants used across the application.
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# API Keys
GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")

if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY not found in environment variables. Please set it in your .env file.")

# Model Names
# Note: Free tier only has access to Flash models (Pro models return 429 quota exceeded)
# gemini-2.5-flash is no longer available to new users
# gemini-3.6-flash: Latest Flash model for research, planning, and synthesis (best available on free tier)
MODEL_FLASH: str = "gemini-3.6-flash"
MODEL_PRO: str = "gemini-3.6-flash"

# Output directory
OUTPUT_DIR: str = "output"

# Retry configuration
MAX_RETRIES: int = 2
