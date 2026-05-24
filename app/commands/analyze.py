"""Requirements analysis command."""

import re
import sys
from pathlib import Path

import click

from app.core.claude_client import ClaudeClient
from app.utils.display import (
    console, show_result, spinner_context,
    show_error, show_success, show_info, show_table
)


SYSTEM_PROMPTS = {
    "tasks": """You are a senior software engineer and technical project manager. Break down the provided requirements into a numbered list of concrete development tasks.

Each task must follow this exact format:
[TYPE][SIZE] Task description

Where:
- TYPE is one of: BACKEND, FRONTEND, DATABASE, DEVOPS, TESTING, DOCS
- SIZE is one of: S (2h), M (4h), L (8h)

Example:
[BACKEND][M] Implement user authentication endpoint with JWT tokens
[FRONTEND][S] Create login form component with validation
[DATABASE][M] Design and migrate users table schema

Be specific, actionable, and comprehensive. Cover all aspects of the requirements.""",

    "stories": """You are an agile product manager and business analyst. Convert the provided requirements into well-structured user stories.

Format each story as:
**As a** [role], **I want** [feature] **so that** [benefit].

**Acceptance Criteria:**
- [ ] Criterion 1
- [ ] Criterion 2
- [ ] Criterion 3

Group related stories under feature headings. Be thorough and cover edge cases in the acceptance criteria.""",

    "specs": """You are a senior solutions architect. Convert the provided requirements into a comprehensive technical specification document.

Structure the specification as:

## Overview
Brief description of the system/feature

## Data Models
Key entities, their attributes, and relationships

## API Endpoints
List of endpoints with method, path, request/response shapes

## Frontend Components
Key UI components and their responsibilities

## Dependencies
External libraries, services, or APIs required

## Out of Scope
What is explicitly NOT included in this implementation

Be precise and technical. Use proper notation for data types and relationships.""",
}


@click.command()
@click.argument("requirements", required=False)
@click.option("--file", "-f", "req_file",
              type=click.Path(exists=True),
              help="Read requirements from file")
@click.option("--format", "fmt", default="tasks",
              type=click.Choice(["tasks", "stories", "specs"]),
              help="Output format: tasks|stories|specs (default: tasks)")
@click.option("--output", "-o", default=None,
              help="Save analysis to file")
def analyze(requirements: str, req_file: str, fmt: str, output: str):
    """Analyze requirements and break them into actionable items.

    Provide requirements as an argument or from a file with --file.

    Examples:

        ccli analyze "Build a user authentication system with OAuth"

        ccli analyze --file requirements.txt --format stories

        ccli analyze "E-commerce checkout flow" --format specs --output spec.md
    """
    # Get requirements text
    req_text = None

    if req_file:
        path = Path(req_file)
        req_text = path.read_text(encoding="utf-8")
        show_info(f"Reading requirements from: [bold]{path.name}[/bold]")
    elif requirements:
        req_text = requirements
    else:
        # Try to read from stdin
        if not sys.stdin.isatty():
            req_text = sys.stdin.read()
        else:
            show_error("Please provide requirements as an argument or use --file")
            show_info("Usage: ccli analyze \"Your requirements here\"")
            show_info("       ccli analyze --file requirements.txt")
            sys.exit(1)

    if not req_text or not req_text.strip():
        show_error("Requirements text is empty.")
        sys.exit(1)

    show_info(f"Analyzing requirements as [bold]{fmt}[/bold]...")

    # Build prompt
    system = SYSTEM_PROMPTS[fmt]
    user_message = f"Please analyze these requirements:\n\n{req_text.strip()}"

    # Call Claude
    client = ClaudeClient()
    try:
        with spinner_context(f"Analyzing requirements and generating {fmt}..."):
            result = client.ask(system=system, user=user_message, max_tokens=4096)
    except RuntimeError as e:
        show_error(str(e))
        sys.exit(1)

    # For tasks format, try to parse and display as a table
    if fmt == "tasks":
        _display_tasks(result)
    else:
        show_result(
            f"Requirements Analysis — {fmt.title()}",
            result,
            language="markdown",
        )

    # Save to file
    if output:
        output_path = Path(output)
        header = f"# Requirements Analysis — {fmt.title()}\n\n"
        output_path.write_text(header + result, encoding="utf-8")
        show_success(f"Analysis saved to: [bold]{output}[/bold]")


def _display_tasks(result: str) -> None:
    """Parse task format and display as both table and raw output."""
    tasks = _parse_tasks(result)

    if tasks:
        # Display as table
        rows = []
        for i, task in enumerate(tasks, 1):
            rows.append([
                str(i),
                task["type"],
                task["size"],
                task["description"],
            ])

        show_table(
            "Development Tasks",
            ["#", "Type", "Size", "Task"],
            rows,
        )

        # Summary
        total = len(tasks)
        by_size = {}
        for t in tasks:
            by_size[t["size"]] = by_size.get(t["size"], 0) + 1

        console.print()
        console.print(f"[bold]Total tasks:[/bold] {total}", justify="left")
        size_info = "  ".join(
            f"[cyan]{size}[/cyan]: {count}" for size, count in sorted(by_size.items())
        )
        console.print(f"[bold]By size:[/bold] {size_info}")

        # Estimated hours
        size_hours = {"S": 2, "M": 4, "L": 8}
        total_hours = sum(size_hours.get(t["size"], 4) for t in tasks)
        console.print(f"[bold]Estimated effort:[/bold] ~{total_hours} hours")
    else:
        # Fallback: display raw result
        show_result("Development Tasks", result, language="markdown")


def _parse_tasks(text: str) -> list[dict]:
    """Parse task lines from the Claude response."""
    tasks = []
    # Match patterns like [BACKEND][M] Description or [FRONTEND][S] Description
    pattern = re.compile(
        r'\[([A-Z]+)\]\[([SML])\]\s+(.+)', re.MULTILINE
    )

    for match in pattern.finditer(text):
        tasks.append({
            "type": match.group(1),
            "size": match.group(2),
            "description": match.group(3).strip(),
        })

    return tasks
