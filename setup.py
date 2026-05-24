from setuptools import setup, find_packages

setup(
    name="claude-code-integration",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        "anthropic>=0.40.0",
        "click>=8.1.7",
        "rich>=13.9.0",
        "gitpython>=3.1.43",
        "pydantic>=2.9.0",
        "pydantic-settings>=2.6.0",
        "python-dotenv>=1.0.0",
    ],
    entry_points={
        "console_scripts": [
            "ccli=cli:cli",
        ],
    },
    python_requires=">=3.11",
    description="AI-powered developer tools using Claude API",
    author="Claude Code Integration",
)
