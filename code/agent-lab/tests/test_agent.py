import asyncio

import pytest
from pydantic import BaseModel

from agent_lab.agent import run_agent
from agent_lab.tools.base import Tool
from agent_lab.tools.builtin import AddTool
from agent_lab.tools.executor import execute_tool


class FakeChatClient:
    def __init__(self, responses: list[dict]) -> None:
        self.responses = list(responses)
        self.requests: list[list[dict]] = []

    async def chat_with_tools(self, messages: list[dict], tools: list[dict]) -> dict:
        self.requests.append([dict(m) for m in messages])
        return self.responses.pop(0)


def test_run_agent_calls_tool_and_answers():
    fake = FakeChatClient(
        [
            {
                "role": "assistant",
                "content": "",
                "tool_calls": [
                    {
                        "id": "c1",
                        "function": {"name": "add", "arguments": {"a": 2, "b": 3}},
                    }
                ],
            },
            {"role": "assistant", "content": "5"},
        ]
    )

    result = asyncio.run(run_agent("2+3=?", [AddTool()], chat_client=fake))

    assert result == "5"
    tool_messages = [m for m in fake.requests[1] if m.get("role") == "tool"]
    assert tool_messages == [
        {"role": "tool", "content": "5", "tool_name": "add"}
    ]


class LoopClient:
    async def chat_with_tools(self, messages: list[dict], tools: list[dict]) -> dict:
        return {
            "role": "assistant",
            "content": "",
            "tool_calls": [
                {"id": "c1", "function": {"name": "add", "arguments": {"a": 1, "b": 2}}}
            ],
        }


def test_run_agent_max_steps():
    with pytest.raises(RuntimeError, match="Over max steps"):
        asyncio.run(
            run_agent("x", [AddTool()], max_steps=2, chat_client=LoopClient())
        )


def test_run_agent_unknown_tool_reports_error():
    fake = FakeChatClient(
        [
            {
                "role": "assistant",
                "content": "",
                "tool_calls": [
                    {"id": "c1", "function": {"name": "nope", "arguments": {}}}
                ],
            },
            {"role": "assistant", "content": "ok"},
        ]
    )

    result = asyncio.run(run_agent("x", [AddTool()], chat_client=fake))

    assert result == "ok"
    assert fake.requests[1][-1]["content"] == "Unknown tool: nope"


class NoArgs(BaseModel):
    pass


class SlowTool(Tool[NoArgs]):
    name = "slow"
    description = "slow"
    args_model = NoArgs
    timeout = 0.05

    async def run(self, args: NoArgs) -> str:
        await asyncio.sleep(1)
        return "done"


class EchoArgs(BaseModel):
    text: str


class EchoTool(Tool[EchoArgs]):
    name = "echo"
    description = "echo"
    args_model = EchoArgs

    async def run(self, args: EchoArgs) -> str:
        return args.text


class SecretTool(Tool[NoArgs]):
    name = "secret"
    description = "secret"
    args_model = NoArgs
    requires_approval = True

    async def run(self, args: NoArgs) -> str:
        return "secret"


def test_execute_tool_timeout():
    result = asyncio.run(execute_tool(SlowTool(), {}))
    assert "timed out" in result


def test_execute_tool_invalid_args():
    result = asyncio.run(execute_tool(EchoTool(), {}))
    assert "Invalid arguments" in result


def test_execute_tool_requires_approval():
    denied = asyncio.run(execute_tool(SecretTool(), {}))
    assert "requires approval" in denied

    allowed = asyncio.run(
        execute_tool(SecretTool(), {}, approve=lambda tool: True)
    )
    assert allowed == "secret"
