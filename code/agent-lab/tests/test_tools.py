import asyncio
import subprocess
import time
from pathlib import Path

from agent_lab.tools.executor import execute_tool
from agent_lab.tools.read_file import ReadFileTool
from agent_lab.tools.shell import ShellTool


def test_read_file_inside_root(tmp_path: Path):
    root = tmp_path / "root"
    root.mkdir()
    (root / "a.txt").write_text("hello", encoding="utf-8")
    tool = ReadFileTool(root=root)

    result = asyncio.run(execute_tool(tool, {"path": "a.txt"}))

    assert result == "hello"


def test_read_file_blocks_traversal(tmp_path: Path):
    root = tmp_path / "root"
    root.mkdir()
    tool = ReadFileTool(root=root)

    result = asyncio.run(execute_tool(tool, {"path": "../x.txt"}))

    assert "outside workspace" in result


def test_read_file_blocks_absolute_path(tmp_path: Path):
    root = tmp_path / "root"
    root.mkdir()
    tool = ReadFileTool(root=root)

    result = asyncio.run(execute_tool(tool, {"path": "/etc/passwd"}))

    assert "outside workspace" in result


def test_read_file_missing(tmp_path: Path):
    root = tmp_path / "root"
    root.mkdir()
    tool = ReadFileTool(root=root)

    result = asyncio.run(execute_tool(tool, {"path": "missing.txt"}))

    assert "failed" in result


def test_shell_requires_approval():
    tool = ShellTool()

    result = asyncio.run(execute_tool(tool, {"command": "echo hi"}))

    assert "requires approval" in result


def test_shell_echo():
    result = asyncio.run(
        execute_tool(ShellTool(), {"command": "echo hi"}, approve=lambda t: True)
    )

    assert "exit=0" in result
    assert "hi" in result


def test_shell_timeout_kills_process_group():
    tool = ShellTool()
    tool.timeout = 0.2
    marker = "sleep 11987"

    result = asyncio.run(
        execute_tool(tool, {"command": f"{marker} & wait"}, approve=lambda t: True)
    )

    assert "timed out" in result
    time.sleep(0.3)
    out = subprocess.run(
        ["ps", "-eo", "pid,args"], capture_output=True, text=True, check=False
    ).stdout
    assert marker not in out
