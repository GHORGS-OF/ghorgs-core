#!/usr/bin/env python3
"""
Test runner for GitHub REST provider.
Runs unit tests without requiring poetry.
"""

import sys
import subprocess
from pathlib import Path

# Get project root
project_root = Path(__file__).parent.parent

# Add src to path
src_path = project_root / "src"
sys.path.insert(0, str(src_path))

# Run pytest
result = subprocess.run(
    [
        sys.executable,
        "-m",
        "pytest",
        str(project_root / "tests" / "test_github_rest.py"),
        "-v",
        "--tb=short",
    ],
    cwd=str(project_root),
)

sys.exit(result.returncode)
