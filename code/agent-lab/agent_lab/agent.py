from typing import Any

from agent_lab.llm import ChatClient, OllamaClient
from agent_lab.tools.base import Tool
from agent_lab.tools.executor import execute_tool


async def run_agent(
    question: str,
    tools: list[Tool[Any]],
    max_steps: int = 5,
    chat_client: ChatClient | None = None,
) -> str:
    client = chat_client or OllamaClient()
    by_name = {t.name: t for t in tools}
    messages = [{"role": "user", "content": question}]

    for _ in range(max_steps):
        message = await client.chat_with_tools(messages, [t.schema() for t in tools])
        messages.append(message)

        calls = message.get("tool_calls") or []
        if not calls:
            return message.get("content", "")

        for call in calls:
            name = call["function"]["name"]
            raw_args = call["function"]["arguments"]
            tool = by_name.get(name)
            if tool is None:
                result = f"Unknown tool: {name}"
            else:
                result = await execute_tool(tool, raw_args)
            messages.append({"role": "tool", "content": result, "tool_name": name})

    raise RuntimeError(f"Over max steps: {max_steps}")
