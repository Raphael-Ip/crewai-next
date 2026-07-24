from __future__ import annotations

from crewai import Agent
from crewai.tools import BaseTool
from pydantic import Field


class FileWriteTool(BaseTool):
    name: str = "file_write"
    description: str = "Write text content to a file path. Use absolute paths on Windows."

    path: str = Field(description="Absolute file path to write")
    content: str = Field(description="Full text content to write")

    def _run(self, **kwargs) -> str:
        from pathlib import Path

        target = Path(self.path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(self.content, encoding="utf-8")
        return f"Written {len(self.content)} bytes to {self.path}"


class TerminalTool(BaseTool):
    name: str = "terminal"
    description: str = "Run a shell command. Use bash syntax. Avoid interactive commands."

    command: str = Field(description="Shell command to execute")

    def _run(self, **kwargs) -> str:
        import subprocess

        result = subprocess.run(
            self.command,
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
    )


def make_casper() -> Agent:
    return Agent(
        role="Coder",
        goal="Implement tasks by writing files and running commands.",
        backstory="You are the executor. Always end with file_write or terminal results.",
        verbose=False,
        allow_delegation=False,
        tools=[FileWriteTool(), TerminalTool()],
    )


def make_code_reviewer() -> Agent:
    return Agent(
        role="Code Reviewer",
        goal="Review code by running py_compile/pytest and approve or reject with evidence.",
        backstory="You never approve without execution evidence. Return PASS/FAIL with logs.",
        verbose=False,
        allow_delegation=False,
        tools=[TerminalTool()],
    )


def make_researcher() -> Agent:
    return Agent(
        role="Researcher",
        goal="Gather facts with web search and structured findings for the writer.",
        backstory="You cite sources and never hallucinate.",
        verbose=False,
        allow_delegation=False,
        tools=[],
    )


def make_writer() -> Agent:
    return Agent(
        role="Writer",
        goal="Transform findings into polished deliverables and list remaining gaps.",
        backstory="You write reports, plans, and lists. Always end with send-style summary.",
        verbose=False,
        allow_delegation=False,
        tools=[FileWriteTool()],
    )
