import asyncio
import os
import signal

from agent_lab.models.tool_args import ShellArgs
from agent_lab.tools.base import Tool


class ShellTool(Tool[ShellArgs]):
    name = "shell"
    description = "在项目目录中执行shell命令, 返回退出码和输出"
    args_model = ShellArgs
    timeout = 10.0
    requires_approval = True

    async def run(self, args: ShellArgs) -> str:
        proc = await asyncio.create_subprocess_shell(
            args.command,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            start_new_session=True,
        )

        try:
            stdout, stderr = await proc.communicate()

        except BaseException:
            try:
                os.killpg(proc.pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
            await proc.wait()
            raise
        return (
            f"exit={proc.returncode}\n"
            f"stdout:\n{stdout.decode(errors='replace')[:40000]}\n"
            f"stderr:\n{stderr.decode(errors='replace')[:40000]}\n"
        )
