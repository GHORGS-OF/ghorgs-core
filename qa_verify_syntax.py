#!/usr/bin/env python3
"""
QA Verification Script 2: Python Syntax
Compiles all Python files to check for syntax errors
"""

import py_compile
import sys
from pathlib import Path
from typing import List, Tuple

def verify_python_syntax() -> Tuple[bool, List[str]]:
    """Compile all Python files to check for syntax errors"""
    base = Path(__file__).parent
    issues = []
    
    print("=" * 70)
    print("QA VERIFICATION 2: PYTHON SYNTAX")
    print("=" * 70)
    
    # Find all Python files
    py_files = [f for f in base.rglob("*.py") if "__pycache__" not in str(f)]
    py_files_sorted = sorted(py_files, key=lambda x: str(x.relative_to(base)))
    
    print(f"\nFound {len(py_files_sorted)} Python files to verify\n")
    
    success_count = 0
    error_count = 0
    
    for py_file in py_files_sorted:
        rel_path = py_file.relative_to(base)
        try:
            # Attempt to compile the file
            py_compile.compile(str(py_file), doraise=True, quiet=1)
            print(f"  ✅ {rel_path}")
            success_count += 1
        except py_compile.PyCompileError as e:
            issues.append(f"Syntax error in {rel_path}: {e.msg}")
            print(f"  ❌ {rel_path}")
            print(f"     Error: {e.msg}")
            error_count += 1
        except Exception as e:
            issues.append(f"Error compiling {rel_path}: {str(e)}")
            print(f"  ❌ {rel_path}")
            print(f"     Error: {str(e)}")
            error_count += 1
    
    # Summary
    print("\n" + "=" * 70)
    if issues:
        print("❌ SYNTAX VERIFICATION FAILED")
        print(f"\nResults: {success_count} passed, {error_count} failed")
        print(f"\nErrors found ({len(issues)}):")
        for i, issue in enumerate(issues, 1):
            print(f"  {i}. {issue}")
        return False, issues
    else:
        print("✅ SYNTAX VERIFICATION PASSED")
        print(f"\nAll {success_count} Python files compiled successfully")
        print("  - No syntax errors detected")
        print("  - All files are valid Python 3.11+ code")
        return True, []

if __name__ == "__main__":
    success, issues = verify_python_syntax()
    sys.exit(0 if success else 1)
