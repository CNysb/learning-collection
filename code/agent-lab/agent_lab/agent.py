from agent_lab.llm import OllamaClient
from agent_lab.tools.base import Tool


async def run_agent(question: str, tools: list[Tool], max_steps: int = 5) -> str:
    by_name = {t.name: t for t in tools}
    messages = [{"role": "user", "content": question}]
    client = OllamaClient()

    for _ in range(max_steps):
        message = await client.chat_with_tools(messages, [t.schema() for t in tools])
        messages.append(message)

        calls = message.get("tool_calls", [])

        if not calls:
            return message.get("content", "")

        for call in calls:
            name = call["function"]["name"]
            raw_args = call["function"]["arguments"]
            tool = by_name.get(name)

            if tool is None:
                result = f"Unknown tool: {name}"

            else:
                try:
                    args = tool.args_model.model_validate(raw_args)
                    result = await tool.run(args)
                except Exception as e:  # noqa: BLE001 - 工具失败要回给模型，不能炸掉 loop
                    result = f"Tool execute failed: {e}"
            messages.append({"role": "tool", "content": result, "tool_name": name})

    raise RuntimeError(f"Over max steps: {max_steps}")
