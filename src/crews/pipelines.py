from __future__ import annotations

from crewai import Crew, Process
from src.agents.core import make_code_reviewer, make_coder, make_coordinator, make_researcher, make_writer


def coding_crew(task: str) -> Crew:
    coordinator = make_coordinator()
    coder = make_coder()
    reviewer = make_code_reviewer()
    return Crew(
        agents=[coordinator, coder, reviewer],
        process=Process.sequential,
        verbose=False,
    )


def research_crew(task: str) -> Crew:
    coordinator = make_coordinator()
    researcher = make_researcher()
    writer = make_writer()
    return Crew(
        agents=[coordinator, researcher, writer],
        process=Process.sequential,
        verbose=False,
    )
