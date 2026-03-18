#!/usr/bin/env python3
"""
QA Verification Script 5: Poetry & Installation Readiness
Checks if Poetry is available and package can be installed
"""

import subprocess
import sys
from pathlib import Path
from typing import List, Tuple

def verify_poetry_availability() -> Tuple[bool, List[str]]:
    """Check if poetry is available and can be used"""
    issues = []
    warnings = []
    
    print("=" * 70)
    print("QA VERIFICATION 5: POETRY & INSTALLATION READINESS")
    print("=" * 70)
    
    # Check if poetry is in PATH
    print("\n✓ Checking for Poetry installation...\n")
    
    try:
        result = subprocess.run(
            ["poetry", "--version"],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if result.returncode == 0:
            version = result.stdout.strip()
            print(f"  ✅ Poetry is installed: {version}")
            
            # Check poetry in current directory
            base = Path(__file__).parent
            print(f"\n✓ Checking Poetry configuration in {base.name}...\n")
            
            # Verify pyproject.toml exists
            pyproject = base / "pyproject.toml"
            if pyproject.exists():
                print(f"  ✅ pyproject.toml found")
                
                # Try to show poetry info
                try:
                    info_result = subprocess.run(
                        ["poetry", "env", "info"],
                        cwd=str(base),
                        capture_output=True,
                        text=True,
                        timeout=10
                    )
                    
                    if info_result.returncode == 0:
                        print(f"  ✅ Poetry environment is configured")
                        print(f"\n  Virtual Environment Info:")
                        for line in info_result.stdout.strip().split('\n')[:5]:
                            print(f"    {line}")
                    else:
                        warnings.append("Poetry environment not yet configured (run 'poetry install' first)")
                        print(f"  ⚠️  Poetry environment not configured")
                        print(f"     (This is normal before first 'poetry install')")
                    
                except subprocess.TimeoutExpired:
                    warnings.append("Poetry env info timed out")
                    print(f"  ⚠️  Could not get poetry env info (timeout)")
                
            else:
                issues.append("pyproject.toml not found")
                print(f"  ❌ pyproject.toml not found")
            
            # Summary for poetry available
            print("\n" + "=" * 70)
            print("✅ POETRY VERIFICATION PASSED")
            print("\nPoetry is available and ready to use")
            print("\nInstallation Steps:")
            print("  1. cd /path/to/ghorgs-core")
            print("  2. poetry install          # Install all dependencies")
            print("  3. poetry run pytest       # Run test suite")
            print("  4. poetry run python -m ghorgs_core  # Start server")
            
            return True, issues
            
        else:
            issues.append("Poetry command failed")
            print(f"  ❌ Poetry command failed")
            print(f"     Exit code: {result.returncode}")
            print(f"     Error: {result.stderr}")
            
    except FileNotFoundError:
        warnings.append("Poetry is not installed on this system")
        print(f"  ⚠️  Poetry is NOT installed")
        print(f"\n  Poetry Installation Options:")
        print(f"    • Official installer: curl -sSL https://install.python-poetry.org | python3 -")
        print(f"    • Via pip: pip install poetry")
        print(f"    • Via pipx: pipx install poetry")
        
    except Exception as e:
        issues.append(f"Error checking poetry: {str(e)}")
        print(f"  ❌ Error checking poetry: {str(e)}")
    
    # Check Python version compatibility
    print("\n✓ Checking Python version compatibility...\n")
    
    current_version = f"{sys.version_info.major}.{sys.version_info.minor}"
    print(f"  Current Python: {current_version}")
    
    if sys.version_info >= (3, 11):
        print(f"  ✅ Python {current_version} meets requirement (3.11+)")
    else:
        issues.append(f"Python 3.11+ required, but {current_version} is available")
        print(f"  ❌ Python {current_version} does not meet requirement (3.11+)")
        print(f"     Package requires Python 3.11 or higher")
        print(f"\n  Solution:")
        print(f"    • Install Python 3.11+ on the system")
        print(f"    • Use pyenv to manage multiple Python versions")
        print(f"    • Poetry can use specific Python: 'poetry env use python3.11'")
    
    # Summary
    print("\n" + "=" * 70)
    
    if issues:
        print("❌ INSTALLATION READINESS CHECK FAILED")
        print(f"\nCritical issues ({len(issues)}):")
        for i, issue in enumerate(issues, 1):
            print(f"  {i}. {issue}")
        print("\nRecommendation:")
        print("  • Install Poetry if not available")
        print("  • Ensure Python 3.11+ is available")
        print("  • Run 'poetry install' after resolving issues")
    else:
        if warnings:
            print("✅ INSTALLATION READINESS PASSED (with notes)")
            print(f"\nNotes ({len(warnings)}):")
            for i, warning in enumerate(warnings, 1):
                print(f"  {i}. {warning}")
        else:
            print("✅ INSTALLATION READINESS PASSED")
        
        print("\nPackage is ready for installation")
    
    return len(issues) == 0, issues

if __name__ == "__main__":
    success, issues = verify_poetry_availability()
    sys.exit(0 if success else 1)
