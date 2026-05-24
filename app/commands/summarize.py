"""Git diff summarization command."""

import sys

import click

from app.core.claude_client import ClaudeClient
from app.utils.display import (
    console, show_result, spinner_context,
    show_error, show_info, show_success
)

try:
    import git
    GIT_AVAILABLE = True
except ImportError:
    GIT_AVAILABLE = False


SYSTEM_PROMPT = """You are a senior software engineer writing a concise, technical git commit/PR summary. Analyze the provided diff and produce a structured summary with these three sections:

## Summary
A single focused paragraph describing what changed and why, written in present tense (e.g., "Adds...", "Fixes...", "Refactors..."). Be specific about the purpose and impact.

## Key Changes
A bullet-point list of the most significant changes. Group related changes. Be concrete: mention specific files, functions, or behaviors changed.

## Potential Risks / Things to Test
A bullet-point list of areas that need attention: potential regressions, edge cases, integration points, or anything that warrants careful testing.

Be concise and technical. Focus on what matters to a reviewer."""

PR_TITLE_SYSTEM = """You are a senior software engineer. Based on the provided diff summary, suggest 3 pull request titles.

Rules for good PR titles:
- Start with an imperative verb (Add, Fix, Refactor, Update, Remove, Implement, Improve)
- Be specific and descriptive
- Under 60 characters
- No trailing punctuation
- No issue numbers

Return exactly 3 titles, numbered, one per line. No other text."""


@click.command()
@click.option("--base", "-b", default="main",
              help="Base branch to diff against (default: main)")
@click.option("--staged", "-s", is_flag=True,
              help="Summarize only staged changes")
@click.option("--pr-title", "pr_title", is_flag=True,
              help="Also suggest 3 PR title options")
def summarize(base: str, staged: bool, pr_title: bool):
    """Summarize git changes using AI.

    Analyzes the current git diff and produces a human-readable summary.

    Examples:

        ccli summarize

        ccli summarize --staged

        ccli summarize --base develop --pr-title

        ccli summarize --pr-title
    """
    if not GIT_AVAILABLE:
        show_error("GitPython is not installed. Run: pip install gitpython")
        sys.exit(1)

    # Find and open the git repository
    try:
        repo = git.Repo(search_parent_directories=True)
    except git.InvalidGitRepositoryError:
        show_error("Not inside a git repository. Navigate to your project directory.")
        sys.exit(1)

    # Get the diff
    diff_text = ""
    try:
        if staged:
            diff_text = repo.git.diff("--staged")
            show_info("Summarizing [bold]staged changes[/bold]...")
        else:
            try:
                diff_text = repo.git.diff(base, "HEAD")
                show_info(f"Summarizing changes between [bold]{base}[/bold] and [bold]HEAD[/bold]...")
            except git.GitCommandError:
                # Try local uncommitted changes if branch diff fails
                diff_text = repo.git.diff("HEAD")
                show_info("Summarizing [bold]uncommitted changes[/bold] vs HEAD...")
    except git.GitCommandError as e:
        show_error(f"Git error: {str(e)}")
        sys.exit(1)

    # Handle empty diff
    if not diff_text or not diff_text.strip():
        if staged:
            console.print("[yellow]No staged changes found.[/yellow] Stage some changes with [bold]git add[/bold] first.")
        else:
            console.print(f"[yellow]No diff found[/yellow] between [bold]{base}[/bold] and [bold]HEAD[/bold].")
            console.print("Try [bold]--staged[/bold] to see staged changes, or verify your base branch name.")
        sys.exit(0)

    # Truncate if too large (10000 chars)
    MAX_DIFF_CHARS = 10000
    truncated = False
    if len(diff_text) > MAX_DIFF_CHARS:
        diff_text = diff_text[:MAX_DIFF_CHARS]
        truncated = True
        show_info(f"[yellow]Diff truncated to {MAX_DIFF_CHARS} characters[/yellow] (original was larger)")

    # Diff stats for context
    try:
        stat = repo.git.diff("--stat", base, "HEAD") if not staged else repo.git.diff("--staged", "--stat")
        files_changed = stat.strip() if stat.strip() else "N/A"
    except Exception:
        files_changed = "N/A"

    # Call Claude for the summary
    client = ClaudeClient()
    user_message = f"Please summarize the following git diff:\n\n```diff\n{diff_text}\n```"
    if truncated:
        user_message += "\n\n[Note: This diff was truncated due to size. Focus on what's visible.]"

    try:
        with spinner_context("Claude is analyzing your diff..."):
            summary = client.ask(system=SYSTEM_PROMPT, user=user_message, max_tokens=2048)
    except RuntimeError as e:
        show_error(str(e))
        sys.exit(1)

    # Display summary
    show_result("Git Diff Summary", summary, language="markdown")

    # Optionally get PR title suggestions
    if pr_title:
        pr_user_message = f"""Based on this diff summary, suggest 3 pull request titles:

{summary}"""

        try:
            with spinner_context("Generating PR title suggestions..."):
                titles_response = client.ask(
                    system=PR_TITLE_SYSTEM,
                    user=pr_user_message,
                    max_tokens=256,
                )
        except RuntimeError as e:
            show_error(f"Could not generate PR titles: {str(e)}")
            return

        show_result("Suggested PR Titles", titles_response, language="markdown")
