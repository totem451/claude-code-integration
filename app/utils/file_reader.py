"""File reading utilities that respect .gitignore and common exclusions."""

import os
from pathlib import Path
from typing import Optional

# Directories to always skip
SKIP_DIRS = {
    "node_modules", ".git", "__pycache__", ".pytest_cache",
    ".mypy_cache", ".tox", "venv", ".venv", "env", ".env",
    "dist", "build", ".next", ".nuxt", "coverage", ".coverage",
    ".DS_Store", "*.egg-info",
}

# Supported source code extensions
SOURCE_EXTENSIONS = {
    ".py", ".js", ".ts", ".jsx", ".tsx", ".java", ".go",
    ".rb", ".rs", ".cpp", ".c", ".h", ".cs", ".php",
    ".swift", ".kt", ".scala", ".r", ".sh", ".bash",
    ".yaml", ".yml", ".json", ".toml", ".md", ".txt",
}

# Primary code file extensions for directory reviews
CODE_EXTENSIONS = {".py", ".js", ".ts", ".jsx", ".tsx"}


def read_file(file_path: str, max_chars: int = 8000) -> Optional[str]:
    """
    Read a file and return its contents, truncated to max_chars.

    Args:
        file_path: Path to the file
        max_chars: Maximum characters to read

    Returns:
        File contents as string, or None if file cannot be read
    """
    path = Path(file_path)

    if not path.exists():
        return None

    if not path.is_file():
        return None

    try:
        content = path.read_text(encoding="utf-8", errors="replace")
        if len(content) > max_chars:
            content = content[:max_chars] + f"\n\n... [truncated at {max_chars} chars]"
        return content
    except (OSError, PermissionError) as e:
        return None


def read_directory(
    dir_path: str,
    extensions: Optional[set] = None,
    max_files: int = 5,
    max_chars_per_file: int = 8000,
) -> dict[str, str]:
    """
    Read source code files from a directory, respecting skip patterns.

    Args:
        dir_path: Path to directory
        extensions: Set of file extensions to include (default: CODE_EXTENSIONS)
        max_files: Maximum number of files to read
        max_chars_per_file: Maximum characters per file

    Returns:
        Dict mapping relative file paths to their contents
    """
    if extensions is None:
        extensions = CODE_EXTENSIONS

    path = Path(dir_path)
    if not path.is_dir():
        return {}

    files = {}
    count = 0

    for root, dirs, filenames in os.walk(str(path)):
        # Filter out directories to skip
        dirs[:] = [
            d for d in dirs
            if d not in SKIP_DIRS and not d.startswith(".")
        ]

        for filename in sorted(filenames):
            if count >= max_files:
                break

            file_path = Path(root) / filename
            ext = file_path.suffix.lower()

            if ext not in extensions:
                continue

            rel_path = str(file_path.relative_to(path))
            content = read_file(str(file_path), max_chars_per_file)

            if content is not None:
                files[rel_path] = content
                count += 1

        if count >= max_files:
            break

    return files


def format_files_for_prompt(files: dict[str, str]) -> str:
    """
    Format a dict of files into a prompt-friendly string with clear separators.

    Args:
        files: Dict mapping file paths to contents

    Returns:
        Formatted string for inclusion in a prompt
    """
    if not files:
        return "No files provided."

    parts = []
    for file_path, content in files.items():
        parts.append(f"=== FILE: {file_path} ===\n{content}\n=== END: {file_path} ===")

    return "\n\n".join(parts)
