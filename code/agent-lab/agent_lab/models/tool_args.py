from pydantic import BaseModel


class AddArgs(BaseModel):
    a: int
    b: int


class ReadFileArgs(BaseModel):
    path: str


class ShellArgs(BaseModel):
    command: str
