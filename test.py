from openai import OpenAI
from anthropic import Anthropic
from config import BASE_URL, API_KEY

client = Anthropic(
    base_url=BASE_URL,
    api_key=API_KEY
)
# Qwen3-30B-A3B-AWQ
LLM_MODEL_NAME = client.models.list().data[0].id

# Make a request
completion = client.chat.completions.create(
  model=LLM_MODEL_NAME,
  messages = [{"role": "user", "content": "What is the opposite of tall?"}],
)

print(LLM_MODEL_NAME, completion.choices[0].message)
