#!/usr/bin/env python3
"""
QA Master Verification Script
Runs all QA verification scripts and generates a comprehensive report
"""

import subprocess
import sys
from pathlib import Path
from datetime import datetime
from typing import Tuple

def run_script(script_name: str) -> Tuple[int, str]:
    """Run a verification script and capture output"""
    base = Path(__file__).parent
    script_path = base / script_name
    
    try:
        result = subprocess.run(
            [sys.executable, str(script_path)],
            capture_output=True,
            text=True,
            timeout=30
        )
        return result.returncode, result.stdout + result.stderr
    except subprocess.TimeoutExpired:
        return 1, f"ERROR: Script timed out after 30 seconds"
    except Exception as e:
        return 1, f"ERROR: Failed to run script: {str(e)}"

def main():
    """Run all QA verification scripts"""
    
    print("=" * 70)
    print("GHORGS-CORE QA VERIFICATION SUITE")
    print("=" * 70)
    print(f"\nTimestamp: {datetime.now().isoformat()}")
    print(f"Python: {sys.version}")
    print(f"Location: {Path(__file__).parent}")
    print("\n" + "=" * 70)
    
    # Define verification scripts in order
    scripts = [
        ("qa_verify_structure.py", "Package Structure"),
        ("qa_verify_syntax.py", "Python Syntax"),
        ("qa_verify_dependencies.py", "Dependency Availability"),
        ("qa_verify_imports.py", "Import Verification"),
    ]
    
    results = []
    total_passed = 0
    total_failed = 0
    
    # Run each script
    for script_name, description in scripts:
        print(f"\n\nRunning: {description}")
        print("-" * 70)
        
        returncode, output = run_script(script_name)
        results.append((description, returncode, output))
        
        print(output)
        
        if returncode == 0:
            total_passed += 1
        else:
            total_failed += 1
    
    # Final Summary
    print("\n\n" + "=" * 70)
    print("FINAL QA REPORT")
    print("=" * 70)
    
    print(f"\nTest Suite Results: {total_passed} passed, {total_failed} failed\n")
    
    for description, returncode, _ in results:
        status = "✅ PASSED" if returncode == 0 else "❌ FAILED"
        print(f"  {status:12s} - {description}")
    
    print("\n" + "=" * 70)
    
    if total_failed == 0:
        print("✅ ALL QA VERIFICATIONS PASSED")
        print("\nPackage Quality Assessment:")
        print("  ✅ Structure is valid")
        print("  ✅ Code compiles without syntax errors")
        print("  ✅ Python environment is compatible")
        print("  ✅ Imports work correctly")
        print("\nRecommendation: APPROVED for installation")
        print("\nNext Steps:")
        print("  1. Run 'poetry install' to install dependencies")
        print("  2. Run 'poetry run pytest' to execute test suite")
        print("  3. Run 'poetry run python -m ghorgs_core' to start server")
        return 0
    else:
        print("❌ SOME QA VERIFICATIONS FAILED")
        print(f"\nFound {total_failed} failing verification(s)")
        print("\nRecommendation: Review failures before installation")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
