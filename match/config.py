# ============================================================================
# --- CONFIGURATION ----------------------------------------------------------
# ============================================================================



# GWDG
API_KEY_ENV = "GWDG_API_KEY"
BASE_URL = "https://chat-ai.academiccloud.de/v1"

# Request fields for the vLLM server (GWDG): switch off Qwen3 thinking mode
EXTRA_BODY = {"chat_template_kwargs": {"enable_thinking": False}}

# Rate limits
REQUEST_INTERVAL = 10
DAILY_REMAINING_HEADER = "x-ratelimit-remaining-requests-day"
DAILY_RESET_BUFFER = 300
RATE_LIMIT_BACKOFF = 60
MAX_RATE_LIMIT_HITS = 5

# LLM
MODEL            = "qwen3.8-27b"



TEMPERATURE = 0.0
MAX_TOKENS = 4096

# API
MAX_RETRIES = 3
RETRY_BACKOFF_BASE = 2
TIMEOUT = 60