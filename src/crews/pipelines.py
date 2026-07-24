from __future__ import annotations

from crewai import Crew, Process, Task
from src.agents.core import (
    make_code_reviewer,
    make_casper,
    make_coordinator,
    make_researcher,
    make_writer,
)


def coding_crew(task: str) -> Crew:
    coordinator = make_coordinator()
    coder = make_casper()
    reviewer = make_code_reviewer()

    plan_task = Task(
        description=f"Plan implementation for: {task}",
        agent=coordinator,
        expected_output="A brief implementation plan.",
    )
    code_task = Task(
        description=f"Implement: {task}",
        agent=coder,
        expected_output="Code changes with file paths.",
    )
    review_task = Task(
        description=f"Review code for: {task}",
        agent=reviewer,
        expected_output="PASS or FAIL with evidence.",
    )

    return Crew(
        agents=[coordinator, coder, reviewer],
        tasks=[plan_task, code_task, review_task],
        process=Process.sequential,
        verbose=False,
    )


def research_crew(task: str) -> Crew:
    coordinator = make_coordinator()
    researcher = make_researcher()
    writer = make_writer()

    research_task = Task(
        description=f"Research: {task}",
        agent=researcher,
        expected_output="Structured findings with sources.",
    )
    write_task = Task(
        description=f"Write report on: {task}",
        agent=writer,
        expected_output="Polished markdown deliverable.",
    )

    return Crew(
        agents=[coordinator, researcher, writer],
        tasks=[research_task, write_task],
        process=Process.sequential,
        verbose=False,
    )
