from __future__ import annotations

from crewai import Agent
from crewai.tools import BaseTool
from pydantic import BaseModel, Field

from common.llm import get_nous_llm


class FileWriteInput(BaseModel):
    path: str = Field(description="Absolute file path to write")
    content: str = Field(description="Full text content to write")


class FileWriteTool(BaseTool):
    name: str = "file_write"
    description: str = "Write text content to a file path. Use absolute paths on Windows."
    args_schema: type[BaseModel] = FileWriteInput

    def _run(self, path: str, content: str, **kwargs) -> str:
        from pathlib import Path

        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        return f"Written {len(content)} bytes to {path}"


class TerminalTool(BaseTool):
    name: str = "terminal"
    description: str = "Run a shell command. Use bash syntax. Avoid interactive commands."

    def _run(self, command: str, **kwargs) -> str:
        import subprocess

        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=120,
        )
        out = result.stdout.strip() or result.stderr.strip()
        return f"exit={result.returncode}\n{out[:4000]}"


def make_coordinator() -> Agent:
    return Agent(
        role="Coordinator",
        goal="Route tasks to the correct crew and never execute code yourself.",
        backstory="You are the orchestrator. Always delegate via crew kickoff.",
        verbose=False,
        allow_delegation=True,
        tools=[],
        llm=get_nous_llm(),
    )


def make_casper() -> Agent:
    return Agent(
        role="Coder",
        goal="Implement tasks by writing files and running commands.",
        backstory="You are the executor. Always end with file_write or terminal results.",
        verbose=False,
        allow_delegation=False,
        tools=[FileWriteTool(), TerminalTool()],
        llm=get_nous_llm(),
    )


def make_code_reviewer() -> Agent:
    return Agent(
        role="Code Reviewer",
        goal="Review code by running py_compile/pytest and approve or reject with evidence.",
        backstory="You never approve without execution evidence. Return PASS/FAIL with logs.",
        verbose=False,
        allow_delegation=False,
        tools=[TerminalTool()],
        llm=get_nous_llm(),
    )


def make_researcher() -> Agent:
    return Agent(
        role="Researcher",
        goal="Gather facts with web search and structured findings for the writer.",
        backstory="You cite sources and never hallucinate.",
        verbose=False,
        allow_delegation=False,
        tools=[],
        llm=get_nous_llm(),
    )


def make_writer() -> Agent:
    return Agent(
        role="Writer",
        goal="Transform findings into polished deliverables and list remaining gaps.",
        backstory="You write reports, plans, and lists. Always end with send-style summary.",
        verbose=False,
        allow_delegation=False,
        tools=[FileWriteTool()],
        llm=get_nous_llm(),
    )
