import asyncio
from collections.abc import Callable
from typing import Any

from pydantic import ValidationError

from agent_lab.tools.base import Tool


async def execute_tool(
    tool: Tool[Any],
    raw_args: dict[str, Any],
    approve: Callable[[Tool[Any]], bool] | None = None,
) -> str:
    """执行工具：参数校验、权限、超时、异常都转成文本结果交给模型。"""
    if tool.requires_approval and not (approve is not None and approve(tool)):
        return f"Tool '{tool.name}' requires approval; denied."

    try:
        args = tool.args_model.model_validate(raw_args)
    except ValidationError as e:
        return f"Invalid arguments for '{tool.name}': {e}"

    try:
        return await asyncio.wait_for(tool.run(args), timeout=tool.timeout)
    except TimeoutError:
        return f"Tool '{tool.name}' timed out after {tool.timeout}s"
    except Exception as e:  # noqa: BLE001 - 工具失败要回给模型
        return f"Tool '{tool.name}' failed: {e}"
