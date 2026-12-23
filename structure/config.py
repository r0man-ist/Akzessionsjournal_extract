# ============================================================================
# --- CONFIGURATION ----------------------------------------------------------
# ============================================================================
import os

from dotenv import load_dotenv

load_dotenv()

# Requesty
API_KEY_ENV = "REQUESTY_API_KEY"                  # name of the key variable in .env
BASE_URL    = "https://router.eu.requesty.ai/v1"

# LLM
MODEL            = "tensorx/qwen3.8-flash-next"
MODEL_SHORT_NAME = "qwen3.8-flash-next"

TEMPERATURE = 0.0
TOP_P = 1.0
MAX_TOKENS  = 1024

REASONING_EFFORT = "none"   # "none" or "low"; with "low" set MAX_TOKENS = 4096

# API
MAX_RETRIES = 3
RETRY_BACKOFF_BASE = 2
TIMEOUT = 60



# Processing
BATCH_SIZE = 20