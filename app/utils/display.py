"""Rich console helpers for beautiful terminal output."""

import re
from contextlib import contextmanager

from rich.console import Console
from rich.live import Live
from rich.panel import Panel
from rich.spinner import Spinner
from rich.syntax import Syntax
from rich.text import Text
from rich.markdown import Markdown
from rich.table import Table
from rich import box


console = Console()


def show_result(title: str, content: str, language: str = "markdown") -> None:
    """
    Display a result in a Rich Panel with optional syntax highlighting.

    Args:
        title: Panel title
        content: The content to display
        language: Language for syntax highlighting (default: markdown)
    """
    if language == "markdown":
        renderable = Markdown(content)
    elif language in ("python", "javascript", "typescript", "jsx", "tsx"):
        # Extract code blocks for syntax highlighting, show rest as markdown
        renderable = _render_mixed_content(content, language)
    else:
        renderable = Syntax(content, language, theme="monokai", line_numbers=False)

    console.print(
        Panel(
            renderable,
            title=f"[bold cyan]{title}[/bold cyan]",
            border_style="cyan",
            padding=(1, 2),
        )
    )


def _render_mixed_content(content: str, default_language: str):
    """Render content that may contain code blocks."""
    # Check if the entire content looks like code (no markdown headers/bullets)
    if not any(line.startswith(("#", "-", "*", ">")) for line in content.split("\n")):
        # Pure code - render with syntax highlighting
        return Syntax(content, default_language, theme="monokai", line_numbers=True)
    # Mixed content - use markdown
    return Markdown(content)


@contextmanager
def spinner_context(message: str):
    """
    Context manager that shows a spinner while work is being done.

    Usage:
        with spinner_context("Analyzing code..."):
            result = do_work()
    """
    spinner = Spinner("dots", text=f"[bold yellow]{message}[/bold yellow]")
    with Live(spinner, console=console, refresh_per_second=10):
        yield


def show_table(title: str, headers: list[str], rows: list[list[str]]) -> None:
    """
    Display data in a Rich Table.

    Args:
        title: Table title
        headers: Column header names
        rows: List of rows, each a list of string values
    """
    table = Table(
        title=f"[bold cyan]{title}[/bold cyan]",
        box=box.ROUNDED,
        border_style="cyan",
        header_style="bold magenta",
        show_lines=True,
    )

    for header in headers:
        table.add_column(header, style="white", no_wrap=False)

    for row in rows:
        table.add_row(*row)

    console.print(table)


def show_error(message: str) -> None:
    """Display an error message in a styled panel."""
    console.print(
        Panel(
            f"[bold red]{message}[/bold red]",
            title="[bold red]Error[/bold red]",
            border_style="red",
            padding=(0, 2),
        )
    )


def show_success(message: str) -> None:
    """Display a success message."""
    console.print(f"[bold green]✓[/bold green] {message}")


def show_info(message: str) -> None:
    """Display an informational message."""
    console.print(f"[bold blue]ℹ[/bold blue] {message}")
