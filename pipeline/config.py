"""
Configuration for the Text-to-3D pipeline.
"""

import os
from pathlib import Path

# Load .env file if it exists
try:
    from dotenv import load_dotenv
    env_path = Path(__file__).parent.parent / ".env"
    if env_path.exists():
        load_dotenv(env_path)
except ImportError:
    pass  # python-dotenv not installed, use system env vars

# API Keys (from environment or .env file)
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

# TripoSR settings
TRIPOSR_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "TripoSR")
TRIPOSR_DEVICE = os.getenv("TRIPOSR_DEVICE", "cpu")  # "cpu" or "cuda"

# Default pipeline settings
DEFAULT_NUM_POINTS = 50000

# Image generation model from env: "gpt" or "gemini" (default: gemini)
_MODEL_ENV = os.getenv("MODEL", "gemini").lower()
DEFAULT_IMAGE_PROVIDER = "gpt" if _MODEL_ENV == "gpt" else "nano_banana"

# Normalization range
NORMALIZE_RANGE = (0.0, 1.0)

