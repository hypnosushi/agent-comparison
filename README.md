# agent-comparison

Comparing agent implementations of `manual.py` using different libraries.

### 1. `smolagents` Implementation (`test_smol.py`)

- **`MultiStepAgent`**: The base abstract class that defines the core ReAct logic. It manages memory, tool setup, and the maximum number of steps allowed.
- **`ToolCallingAgent`**: A subclass designed for models that prefer structured JSON or provider-specific tool blocks.
- **`Tool`**: A base class for defining metadata (`name`, `description`, `inputs`) and execution logic (`forward`). It can also be instantiated from functions using the `@tool` decorator.
- **`LiteLLMModel`**: A model class to use LiteLLM Python SDK
- The custom prompt template (`EMPTY_PROMPT_TEMPLATES`) includes 4 components, a system prompt, planning prompt, managed agent prompt and a final answer prompt.