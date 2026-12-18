# ============================================================================
# --- CONFIGURATION ----------------------------------------------------------
# ============================================================================
import os

from dotenv import load_dotenv

load_dotenv()


API_KEY_ENV = "GWDG_API_KEY"

BASE_URL = "https://chat-ai.academiccloud.de/v1"

# LLM
MODEL            = "qwen3.8-27b"


TEMPERATURE = 0.0
TOP_P = 1.0
MAX_TOKENS  = 1024


# OpenRouter-only request fields ("reasoning", prompt "cache_control").
# Leave False unless the new router documents them; strict servers reject unknown fields.
OPENROUTER_EXTRAS = False
REASONING = {"effort": "none"} # low, minimal

# Request fields for the vLLM server (GWDG): switch off Qwen3 thinking mode
EXTRA_BODY = {"chat_template_kwargs": {"enable_thinking": False}}

# API
# Rate limits as (max_requests, window_seconds). Retries count too.
RATE_LIMITS = [(1, 10), (800, 3600), (1600, 86400)] ## politely setting this to 1 reqeust per minute (360/hour); GWDG: 400/hour, 800/day
RATE_LIMIT_STATE = "data/processed/.rate_limit_state.json"  # keeps counts across restarts
RATE_LIMIT_BACKOFF = 60     # seconds to wait after a 429 without Retry-After header
MAX_RATE_LIMIT_HITS = 5     # consecutive 429s on one row before the run stops

MAX_RETRIES = 3
RETRY_BACKOFF_BASE = 2
TIMEOUT = 60

# Input / Output
INPUT_CSV  = "data/raw/transkription_3_pro_sample200.csv"
OUTPUT_CSV = "data/processed/structured_sample200.csv"

# Column containing the bibliographic string
INPUT_COLUMN = "Titel"

# Processing
BATCH_SIZE = 20

# Rate limits
REQUEST_INTERVAL = 10       # seconds between requests (also keeps you under 10/10s and 400/hr)
DAILY_REMAINING_HEADER = "x-ratelimit-remaining-requests-day"   # response header with the daily quota left
DAILY_RESET_BUFFER = 300    # extra seconds to wait after the daily reset