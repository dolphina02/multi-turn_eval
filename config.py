"""Configuration for the benchmark framework."""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# API Configuration
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
OPENROUTER_BASE_URL = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")
DEFAULT_MODEL = os.getenv("OPENROUTER_MODEL", "anthropic/claude-3.5-sonnet")

# Paths
PROJECT_ROOT = Path(__file__).parent
SCENARIOS_DIR = PROJECT_ROOT / "scenarios"
TOOLS_DIR = PROJECT_ROOT / "tools"
RESULTS_DIR = PROJECT_ROOT / "results"

# Ensure directories exist
RESULTS_DIR.mkdir(exist_ok=True)

# Retrieval Configuration
TOP_K_TOOLS = 5
TOP_K_POLICY = 3
TOP_K_EXAMPLES = 2
EMBEDDING_MODEL = "text-embedding-3-small"

# Evaluation Configuration
ACCURACY_THRESHOLD = 0.8
MAX_TURNS = 10

# Router Configuration
TEMPERATURE = 0.1
MAX_TOKENS = 1000

# Experiment Modes
MODES = ["prompt_only", "policy_only", "rag", "rag_fewshot", "rag_assoc", "rag_fewshot_assoc"]

# Association Graph Configuration
CANDIDATE_TOP_N = 8  # Number of candidate tools to generate
QUERY_WEIGHT = 0.6   # Weight for query relevance
ASSOC_WEIGHT = 0.4   # Weight for association score
