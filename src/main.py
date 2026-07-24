from __future__ import annotations

import os
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR / "src"))

from crewai import Crew, Process
from src.agents.core import make_code_reviewer, make_casper, make_coordinator, make_researcher, make_writer
from crews.pipelines import coding_crew, research_crew
from dotenv import load_dotenv

load_dotenv(BASE_DIR / ".env")


def run_coding_task(task: str) -> str:
    crew = coding_crew(task)
    result = crew.kickoff(inputs={"task": task})
    return str(result)


def run_research_task(task: str) -> str:
    crew = research_crew(task)
    result = crew.kickoff(inputs={"task": task})
    return str(result)


if __name__ == "__main__":
    kind = os.getenv("CREWAI_PIPELINE", "coding")
    task = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "Reply with exactly OK."
    if kind == "research":
        print(run_research_task(task))
    else:
        print(run_coding_task(task))
