from pathlib import Path

from pydantic import BaseModel

from agent_lab.tools.base import Tool


class ReadFileArgs(BaseModel):
    path: str


class ReadFileTool(Tool[ReadFileArgs]):
    name = "read_file"
    description = "读取项目内的文本文件, path为相对项目根目录的路径"
    args_model = ReadFileArgs

    def __init__(self, root: Path | None = None) -> None:
        self.root = (root or Path.cwd()).resolve()

    async def run(self, args: ReadFileArgs) -> str:
        path = (self.root / args.path).resolve()

        if not path.is_relative_to(self.root):
            raise PermissionError(f"path outside workspace: {args.path}")
        if not path.is_file():
            raise FileNotFoundError(args.path)
        text = path.read_text(encoding="utf-8", errors="replace")
        return text[:8000]
