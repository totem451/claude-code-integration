"""AI code review command."""

import sys
from pathlib import Path

import click

from app.core.claude_client import ClaudeClient
from app.utils.display import console, show_result, spinner_context, show_error, show_success, show_info
from app.utils.file_reader import read_file, read_directory, format_files_for_prompt


SYSTEM_PROMPT = """You are an expert code reviewer with deep knowledge of software engineering best practices, security, and performance optimization. Analyze the provided code and give a structured review covering:

1) **Critical Issues** - Bugs, security vulnerabilities, logic errors that must be fixed
2) **Code Quality & Best Practices** - Readability, maintainability, design patterns, naming conventions
3) **Performance Considerations** - Inefficiencies, algorithmic complexity, resource usage
4) **Specific Improvement Suggestions** - Concrete, actionable recommendations with code examples where helpful

Be specific, actionable, and reference line numbers or specific functions when pointing out issues. Prioritize the most important findings."""

FOCUS_ADDITIONS = {
    "security": "\n\nFocus primarily on SECURITY vulnerabilities: injection attacks, authentication/authorization issues, data validation, secrets exposure, insecure dependencies, and cryptographic weaknesses.",
    "performance": "\n\nFocus primarily on PERFORMANCE issues: algorithmic complexity (Big-O), unnecessary computations, memory leaks, inefficient data structures, N+1 queries, and opportunities for parallelism or caching.",
    "style": "\n\nFocus primarily on CODE STYLE and quality: naming conventions, code duplication, function/class design, documentation, test coverage, and adherence to language idioms and best practices.",
}


@click.command()
@click.argument("path", type=click.Path(exists=True))
@click.option("--focus", "-f", default=None,
              type=click.Choice(["security", "performance", "style", "all"]),
              help="Focus area: security|performance|style|all")
@click.option("--output", "-o", default=None, help="Save report to file")
def review(path: str, focus: str, output: str):
    """AI code review for a file or directory.

    PATH can be a single source file or a directory (reviews up to 5 files).

    Examples:

        ccli review app.py

        ccli review ./src --focus security

        ccli review app.py --output review_report.md
    """
    path_obj = Path(path)

    # Collect file contents
    files = {}

    if path_obj.is_file():
        content = read_file(str(path_obj))
        if content is None:
            show_error(f"Could not read file: {path}")
            sys.exit(1)
        files[path_obj.name] = content
        show_info(f"Reviewing file: [bold]{path_obj.name}[/bold]")

    elif path_obj.is_dir():
        files = read_directory(str(path_obj), max_files=5)
        if not files:
            show_error(f"No supported source files found in: {path}")
            sys.exit(1)
        show_info(f"Reviewing {len(files)} file(s) from [bold]{path_obj.name}/[/bold]")
        for f in files:
            console.print(f"  [dim]• {f}[/dim]")

    # Build system prompt with optional focus
    system = SYSTEM_PROMPT
    if focus and focus != "all":
        system += FOCUS_ADDITIONS[focus]

    # Build user message
    files_content = format_files_for_prompt(files)
    focus_note = f" (Focus: {focus})" if focus else ""
    user_message = f"Please review the following code{focus_note}:\n\n{files_content}"

    # Call Claude with spinner
    client = ClaudeClient()
    try:
        with spinner_context("Claude is reviewing your code..."):
            result = client.ask(system=system, user=user_message, max_tokens=4096)
    except RuntimeError as e:
        show_error(str(e))
        sys.exit(1)

    # Display result
    title = f"Code Review{'  [dim]Focus: ' + focus + '[/dim]' if focus else ''}"
    show_result("Code Review", result, language="markdown")

    # Save to file if requested
    if output:
        output_path = Path(output)
        header = f"# Code Review Report\n\n"
        if focus:
            header += f"**Focus:** {focus}\n\n"
        header += f"**Files reviewed:** {', '.join(files.keys())}\n\n---\n\n"
        output_path.write_text(header + result, encoding="utf-8")
        show_success(f"Report saved to: [bold]{output}[/bold]")
