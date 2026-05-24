# Claude Code Integration CLI

AI-powered developer tools built on Claude. Review code, generate tests, analyze requirements, and summarize git changes — all from your terminal.

## Features

- **`ccli review`** — AI code review with optional security/performance/style focus
- **`ccli gen-tests`** — Generate test cases for any source file (pytest, unittest, jest, vitest)
- **`ccli analyze`** — Break down requirements into tasks, user stories, or technical specs
- **`ccli summarize`** — Summarize git diffs and suggest PR titles

## Requirements

- Python 3.11+
- An [Anthropic API key](https://console.anthropic.com/)

## Installation

```bash
git clone https://github.com/totem451/claude-code-integration.git
cd claude-code-integration

pip install -r requirements.txt
pip install -e .

cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```

## Configuration

Copy `.env.example` to `.env` and set your API key:

```
ANTHROPIC_API_KEY=sk-ant-...
CLAUDE_MODEL=claude-opus-4-7   # optional, this is the default
MAX_TOKENS=4096                 # optional
```

Alternatively, export the key directly:

```bash
export ANTHROPIC_API_KEY=sk-ant-...
```

## Usage

### `ccli review` — Code Review

```bash
# Review a single file
ccli review app.py

# Review a directory (up to 5 files)
ccli review ./src

# Focus on security vulnerabilities
ccli review app.py --focus security

# Focus choices: security | performance | style | all
ccli review api/views.py --focus performance

# Save report to file
ccli review app.py --output review_report.md
```

### `ccli gen-tests` — Generate Tests

```bash
# Generate pytest tests (default)
ccli gen-tests app.py

# Generate jest tests for JavaScript
ccli gen-tests utils.js --framework jest

# Save generated tests to file
ccli gen-tests models.py --framework pytest --output tests/test_models.py

# Framework choices: pytest | unittest | jest | vitest
ccli gen-tests components/Button.tsx --framework vitest
```

### `ccli analyze` — Analyze Requirements

```bash
# Break requirements into development tasks (default)
ccli analyze "Build a user authentication system with OAuth"

# Read requirements from a file
ccli analyze --file requirements.txt

# Generate user stories
ccli analyze "E-commerce checkout flow" --format stories

# Generate technical specification
ccli analyze "Real-time chat feature" --format specs --output spec.md

# Pipe requirements from stdin
cat requirements.txt | ccli analyze
```

### `ccli summarize` — Summarize Git Changes

```bash
# Summarize changes between current branch and main
ccli summarize

# Summarize staged changes only
ccli summarize --staged

# Diff against a different base branch
ccli summarize --base develop

# Also suggest 3 PR title options
ccli summarize --pr-title

# Combined
ccli summarize --base develop --pr-title
```

## Development

```bash
# Install in editable mode
pip install -e .

# Run directly without installing
python cli.py --help
python cli.py review app.py
```

## Project Structure

```
claude-code-integration/
├── cli.py                    # Main Click group entry point
├── setup.py                  # Package setup (ccli entry point)
├── requirements.txt          # Python dependencies
├── .env.example              # Environment variable template
└── app/
    ├── commands/
    │   ├── review.py         # AI code review command
    │   ├── gen_tests.py      # Test generation command
    │   ├── analyze.py        # Requirements analysis command
    │   └── summarize.py      # Git diff summarization command
    ├── core/
    │   ├── config.py         # Pydantic settings (reads .env)
    │   └── claude_client.py  # Anthropic SDK wrapper
    └── utils/
        ├── display.py        # Rich terminal output helpers
        └── file_reader.py    # File and directory reading utilities
```

## License

MIT
