from langchain_litellm import ChatLiteLLM
from config import BASE_URL, API_KEY, LLM_MODEL_ID


def run_agent(prompt: str, max_turns: int = 5) -> str:
    
    model = ChatLiteLLM(
        base_url=BASE_URL,
        api_key=API_KEY,
        model_id=LLM_MODEL_ID
    )


if __name__ == "__main__":
    run_agent("List the files in the current directory using a bash command.")
