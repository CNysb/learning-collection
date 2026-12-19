from pydantic import BaseModel

from agent_lab.tools.base import Tool


class AddArgs(BaseModel):
    a: int
    b: int


class AddTool(Tool[AddArgs]):
    name = "add"
    description = "计算两个整数之和, 当用户需要做加法时使用"

    args_model = AddArgs

    async def run(self, args: AddArgs) -> str:
        return str(args.a + args.b)
