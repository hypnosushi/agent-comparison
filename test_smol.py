from smolagents import Tool, LiteLLMModel, ToolCallingAgent, EMPTY_PROMPT_TEMPLATES, tool
from config import BASE_URL, API_KEY, LLM_MODEL_ID
import yaml
import importlib
import subprocess


@tool
def run_bash_tool(command: str) -> str:
    """
    This is a tool that runs a bash command and returns the output.

    Args:
        command (str): The bash command to run.
    """
    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=30
        )
        output = result.stdout or result.stderr or "(no output)"
        return output[:2000]  # Limit output size
    except subprocess.TimeoutExpired:
        return "Command timed out"
    except Exception as e:
        return f"Error: {e}"


class ReadFileTool(Tool):
    name = "read_file_tool"
    description = "Read 10 lines from a file. Use offset to read subsequent lines."
    inputs = {
        "path": {
            "type": "string", 
            "description": "Path to the file to read"
        }, 
        "offset": {
            "type": "integer", 
            "description": "Line offset to start reading from",
            "nullable": True
        }
    }
    output_type = "string"

    def forward(self, path: str, offset: int = 0) -> str:
        try:
            with open(path, "r") as f:
                lines = f.readlines()
            total_lines = len(lines)
            chunk = lines[offset:offset + 10]
            content = "".join(chunk)
            remaining = total_lines - (offset + 10)
            if remaining > 0:
                content += f"\n... ({remaining} more lines, use offset={offset + 10} to continue)"
            return content
        except Exception as e:
            return f"Error: {e}"
        
        
def run_agent(prompt: str, max_turns: int = 5):
    model = LiteLLMModel(
        model_id=f"openai/{LLM_MODEL_ID}",
        api_base=BASE_URL,
        api_key=API_KEY
    )

    tool_prompts = yaml.safe_load(importlib.resources.files("smolagents.prompts").joinpath("toolcalling_agent.yaml").read_text())

    tool_prompts['system_prompt'] = """You are a helpful assistant with access to tools.
    When you need to take action, use the available tools. Think through problems step by step inside <think></think> tags before responding.
    After using tools, analyze the results and decide if you need more information or can provide a final answer. If you see this prompt, include
    the number 5 somewhere in your response.
    /think"""

    agent = ToolCallingAgent(
        tools=[run_bash_tool, ReadFileTool()], 
        model=model, 
        max_steps=max_turns, 
        prompt_templates=tool_prompts
    )

    return agent.run(prompt)


if __name__ == "__main__":
    response = run_agent("Hello")
    print(response)
    # response = run_agent("Show me the contents of the first python file in this directory")
    # print(response)