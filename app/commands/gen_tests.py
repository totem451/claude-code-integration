"""Test generation command."""

import sys
from pathlib import Path

import click

from app.core.claude_client import ClaudeClient
from app.utils.display import console, show_result, spinner_context, show_error, show_success, show_info
from app.utils.file_reader import read_file


# Framework-specific system prompts
SYSTEM_PROMPTS = {
    "pytest": """You are an expert Python developer specializing in testing. Generate comprehensive test cases using pytest for the provided code.

Include:
- Unit tests for every function and method
- Edge cases (empty inputs, None values, boundary conditions)
- Error handling tests (exceptions, invalid inputs)
- Parametrized tests where appropriate using @pytest.mark.parametrize
- Fixtures for setup/teardown when needed
- Clear, descriptive test names following test_<function>_<scenario> pattern

Return ONLY the test code with necessary imports. No explanations or markdown fences.""",

    "unittest": """You are an expert Python developer specializing in testing. Generate comprehensive test cases using the standard unittest framework for the provided code.

Include:
- Test classes inheriting from unittest.TestCase for each class/module
- Unit tests for every function and method
- Edge cases and boundary conditions
- Exception testing with assertRaises
- setUp/tearDown methods where needed
- Clear, descriptive test method names

Return ONLY the test code with necessary imports. No explanations or markdown fences.""",

    "jest": """You are an expert JavaScript/TypeScript developer specializing in testing. Generate comprehensive test cases using Jest for the provided code.

Include:
- describe blocks for logical grouping
- test/it blocks for individual test cases
- Unit tests for every function
- Edge cases and boundary conditions
- Mock functions where external dependencies exist
- async/await patterns for asynchronous code
- Clear, descriptive test names

Return ONLY the test code with necessary imports. No explanations or markdown fences.""",

    "vitest": """You are an expert JavaScript/TypeScript developer specializing in testing. Generate comprehensive test cases using Vitest for the provided code.

Include:
- describe blocks for logical grouping
- test/it blocks for individual test cases
- Unit tests for every function
- Edge cases and boundary conditions
- vi.fn() and vi.mock() for mocking
- async/await patterns for asynchronous code
- Import from 'vitest' (describe, it, expect, vi)

Return ONLY the test code with necessary imports. No explanations or markdown fences.""",
}

# Language detection for syntax highlighting
FRAMEWORK_LANGUAGES = {
    "pytest": "python",
    "unittest": "python",
    "jest": "javascript",
    "vitest": "javascript",
}


@click.command()
@click.argument("file", type=click.Path(exists=True))
@click.option("--framework", "-fw", default="pytest",
              type=click.Choice(["pytest", "unittest", "jest", "vitest"]),
              help="Test framework to use (default: pytest)")
@click.option("--output", "-o", default=None,
              help="Save generated tests to file")
def gen_tests(file: str, framework: str, output: str):
    """Generate test cases for a source file.

    FILE is the source file to generate tests for.

    Examples:

        ccli gen-tests app.py

        ccli gen-tests utils.js --framework jest

        ccli gen-tests models.py --framework pytest --output tests/test_models.py
    """
    file_path = Path(file)

    # Read the source file
    content = read_file(str(file_path))
    if content is None:
        show_error(f"Could not read file: {file}")
        sys.exit(1)

    show_info(f"Generating [bold]{framework}[/bold] tests for: [bold]{file_path.name}[/bold]")

    # Build the prompt
    system = SYSTEM_PROMPTS[framework]
    user_message = f"""Generate {framework} tests for the following code from '{file_path.name}':

```
{content}
```"""

    # Call Claude
    client = ClaudeClient()
    try:
        with spinner_context(f"Generating {framework} test cases..."):
            result = client.ask(system=system, user=user_message, max_tokens=4096)
    except RuntimeError as e:
        show_error(str(e))
        sys.exit(1)

    # Strip any accidental markdown fences from the response
    result = _strip_code_fences(result)

    # Display result with syntax highlighting
    language = FRAMEWORK_LANGUAGES[framework]
    show_result(
        f"Generated Tests — {framework} — {file_path.name}",
        result,
        language=language,
    )

    # Save to file if requested
    if output:
        output_path = Path(output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(result, encoding="utf-8")
        show_success(f"Tests saved to: [bold]{output}[/bold]")


def _strip_code_fences(code: str) -> str:
    """Remove markdown code fences if Claude accidentally included them."""
    lines = code.strip().split("\n")

    # Remove leading fence
    if lines and lines[0].startswith("```"):
        lines = lines[1:]

    # Remove trailing fence
    if lines and lines[-1].startswith("```"):
        lines = lines[:-1]

    return "\n".join(lines).strip()
