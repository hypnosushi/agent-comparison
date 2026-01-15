import subprocess
import re
import json
import os
import dotenv
from anthropic import Anthropic
from anthropic.types import TextBlock, ToolUseBlock
from config import BASE_URL, API_KEY

# Define available tools
TOOLS = [
    {
        "name": "bash",
        "description": "Run a bash command and return the output",
        "input_schema": {
            "type": "object",
            "properties": {
                "command": {"type": "string", "description": "The bash command to run"}
            },
            "required": ["command"]
        }
    },
    {
        "name": "read_file",
        "description": "Read 10 lines from a file. Use offset to read subsequent lines.",
        "input_schema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Path to the file to read"},
                "offset": {"type": "integer", "description": "Line number to start from (0-based). Default 0.", "default": 0}
            },
            "required": ["path"]
        }
    }
]

def execute_tool(name: str, input: dict) -> str:
    """Execute a tool and return the result."""
    if name == "bash":
        try:
            result = subprocess.run(
                input["command"],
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

    elif name == "read_file":
        try:
            offset = input.get("offset", 0)
            with open(input["path"], "r") as f:
                lines = f.readlines()
            total_lines = len(lines)
            chunk = lines[offset:offset + 10]
            content = "".join(chunk)
            remaining = total_lines - (offset + 10)
            if remaining > 0:
                content += f"\n... ({remaining} more lines, use offset={offset + 10} to continue)"
            return content
        except Exception as e:
            return f"Error reading file: {e}"

    return f"Unknown tool: {name}"


def parse_thinking(text: str) -> tuple[str | None, str]:
    """Parse <think>...</think> tags from Qwen3 response.

    Returns (thinking_content, remaining_text)
    """
    # Match <think>...</think> block (can span multiple lines)
    pattern = r"<think>(.*?)</think>"
    match = re.search(pattern, text, re.DOTALL)

    if match:
        thinking = match.group(1).strip()
        # Remove the thinking block from text
        remaining = re.sub(pattern, "", text, flags=re.DOTALL).strip()
        return thinking, remaining

    return None, text


def run_agent(prompt: str, max_turns: int = 5):
    """Run an agentic loop with thinking."""
    client = Anthropic(
        base_url=BASE_URL,
        api_key=API_KEY
    )

    # Get model from API
    models = client.models.list()
    model_name = models.data[0].id
    print(f"Using model: {model_name}\n")

    messages = [{"role": "user", "content": prompt}]

    system_prompt = """You are a helpful assistant with access to tools.

When you need to take action, use the available tools. Think through problems step by step inside <think></think> tags before responding.

After using tools, analyze the results and decide if you need more information or can provide a final answer.

/think"""

    for turn in range(max_turns):
        print(f"--- Turn {turn + 1} ---")

        response = client.messages.create(
            model=model_name,
            max_tokens=4096,
            system=system_prompt,
            tools=TOOLS,
            messages=messages
        )

        stop_reason = response.stop_reason
        print(f"Stop reason: {stop_reason}")

        # Process response content
        assistant_content = []
        tool_calls = []

        for block in response.content:
            if block.type == "text":
                # Parse Qwen3 thinking tags from text
                thinking, remaining_text = parse_thinking(block.text)
                if thinking:
                    print(f"\n💭 Thinking:\n{thinking[:500]}{'...' if len(thinking) > 500 else ''}\n")
                if remaining_text:
                    print(f"\n📝 Response:\n{remaining_text}\n")
                assistant_content.append(block)
            elif block.type == "tool_use":
                print(f"\n🔧 Tool call: {block.name}({block.input})")
                assistant_content.append(block)
                tool_calls.append(block)

        # Add assistant message to history
        messages.append({"role": "assistant", "content": assistant_content})

        # If no tool calls, we're done
        if stop_reason == "end_turn" or not tool_calls:
            print("\n✅ Agent finished")
            break

        # Execute tools and add results
        tool_results = []
        for tool_call in tool_calls:
            result = execute_tool(tool_call.name, tool_call.input)
            print(f"\n📋 Tool result:\n{result[:500]}...")
            tool_results.append({
                "type": "tool_result",
                "tool_use_id": tool_call.id,
                "content": result
            })

        messages.append({"role": "user", "content": tool_results})

    else:
        print("\n⚠️ Max turns reached")


if __name__ == "__main__":
    run_agent("Show me the contents of the first python file in this directory")