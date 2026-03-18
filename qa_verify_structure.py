#!/usr/bin/env python3
"""
QA Verification Script 1: Package Structure
Verifies the ghorgs-core package structure integrity
"""

import os
import sys
from pathlib import Path
from typing import List, Tuple

def verify_package_structure() -> Tuple[bool, List[str]]:
    """Verify the package has expected structure"""
    base = Path(__file__).parent
    issues = []
    
    print("=" * 70)
    print("QA VERIFICATION 1: PACKAGE STRUCTURE")
    print("=" * 70)
    print(f"\nBase directory: {base}")
    
    # Critical files
    critical_files = [
        "pyproject.toml",
        "README.md",
        "LICENSE",
        "src/ghorgs_core/__init__.py",
        "src/ghorgs_core/__main__.py",
        "src/ghorgs_core/config.py",
        "tests/__init__.py",
        "tests/conftest.py",
    ]
    
    print("\n✓ Checking critical files...")
    for file_path in critical_files:
        full_path = base / file_path
        if full_path.exists():
            size = full_path.stat().st_size
            print(f"  ✅ {file_path} ({size} bytes)")
        else:
            issues.append(f"Missing critical file: {file_path}")
            print(f"  ❌ {file_path} - MISSING")
    
    # Critical directories
    critical_dirs = [
        "src/ghorgs_core",
        "src/ghorgs_core/resources",
        "src/ghorgs_core/providers",
        "src/ghorgs_core/storage",
        "src/ghorgs_core/server",
        "src/ghorgs_core/server/routes",
        "tests",
    ]
    
    print("\n✓ Checking critical directories...")
    for dir_path in critical_dirs:
        full_path = base / dir_path
        if full_path.is_dir():
            file_count = len(list(full_path.glob("*.py")))
            print(f"  ✅ {dir_path}/ ({file_count} .py files)")
        else:
            issues.append(f"Missing critical directory: {dir_path}")
            print(f"  ❌ {dir_path}/ - MISSING")
    
    # Count Python files
    print("\n✓ Counting Python files...")
    py_files = list(base.rglob("*.py"))
    py_files_count = len([f for f in py_files if "__pycache__" not in str(f)])
    print(f"  Total Python files: {py_files_count}")
    
    if py_files_count < 20:
        issues.append(f"Expected ~23+ Python files, found {py_files_count}")
        print(f"  ⚠️  Warning: Expected ~23 files, found {py_files_count}")
    else:
        print(f"  ✅ File count looks good")
    
    # Check pyproject.toml validity
    print("\n✓ Checking pyproject.toml...")
    pyproject = base / "pyproject.toml"
    if pyproject.exists():
        content = pyproject.read_text()
        required_sections = [
            "[tool.poetry]",
            "[tool.poetry.dependencies]",
            "[build-system]",
            "[tool.pytest.ini_options]",
        ]
        for section in required_sections:
            if section in content:
                print(f"  ✅ Found {section}")
            else:
                issues.append(f"Missing section in pyproject.toml: {section}")
                print(f"  ❌ Missing {section}")
    
    # Summary
    print("\n" + "=" * 70)
    if issues:
        print("❌ STRUCTURE VERIFICATION FAILED")
        print(f"\nIssues found ({len(issues)}):")
        for i, issue in enumerate(issues, 1):
            print(f"  {i}. {issue}")
        return False, issues
    else:
        print("✅ STRUCTURE VERIFICATION PASSED")
        print(f"\nPackage structure is valid:")
        print(f"  - All critical files present")
        print(f"  - All critical directories present")
        print(f"  - {py_files_count} Python files detected")
        print(f"  - pyproject.toml is valid")
        return True, []

if __name__ == "__main__":
    success, issues = verify_package_structure()
    sys.exit(0 if success else 1)
