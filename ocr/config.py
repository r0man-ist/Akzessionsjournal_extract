import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")
# --- Requesty (EU gateway) ---
API_KEY_ENV = "REQUESTY_API_KEY"
BASE_URL    = "https://router.eu.requesty.ai/v1"


# LLM
MODEL            = "gemini-4-hydrogen@eu"


# Generation params
MAX_TOKENS       = 10000
REASONING_EFFORT = "low"

# --- Paths ---
PROJECT_ROOT = Path(__file__).resolve().parent
INPUT_DIR = PROJECT_ROOT / "../data/Akz_1959_1-4143/images"      # page images go here
OUTPUT_DIR = PROJECT_ROOT / "../data/Akz_1959_1-4143/OCR_output"  
RAW_RESPONSES_DIR = OUTPUT_DIR / "raw"  # per-page raw LLM output, for debugging
COMBINED_CSV_PATH = OUTPUT_DIR / "combined.csv"  # combined CSV of all pages



# Accepted image extensions when scanning INPUT_DIR
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".tif", ".tiff"}