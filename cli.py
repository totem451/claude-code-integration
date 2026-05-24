"""Claude Code Integration — AI-powered developer tools."""

import click
from app.commands.review import review
from app.commands.gen_tests import gen_tests
from app.commands.analyze import analyze
from app.commands.summarize import summarize


@click.group()
@click.version_option("1.0.0")
def cli():
    """Claude Code Integration — AI-powered developer tools.

    Use Claude to review code, generate tests, analyze requirements,
    and summarize git changes.

    Set your API key: export ANTHROPIC_API_KEY=your_key_here
    """
    pass


cli.add_command(review)
cli.add_command(gen_tests, name="gen-tests")
cli.add_command(analyze)
cli.add_command(summarize)


if __name__ == "__main__":
    cli()
