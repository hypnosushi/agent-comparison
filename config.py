import os
import dotenv

dotenv.load_dotenv()

BASE_URL = os.getenv("BASE_URL")
API_KEY = os.getenv("API_KEY")
LLM_MODEL_ID = os.getenv("LLM_MODEL_ID", "Qwen3-30B-A3B-AWQ")