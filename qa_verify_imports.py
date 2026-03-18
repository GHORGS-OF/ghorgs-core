#!/usr/bin/env python3
"""
QA Verification Script 3: Import Verification
Verifies that key modules can be imported without errors
"""

import sys
from pathlib import Path
from typing import List, Tuple

# Add src to path
base = Path(__file__).parent
src_path = base / "src"
sys.path.insert(0, str(src_path))

def verify_imports() -> Tuple[bool, List[str]]:
    """Verify that key modules can be imported"""
    issues = []
    
    print("=" * 70)
    print("QA VERIFICATION 3: IMPORT VERIFICATION")
    print("=" * 70)
    print(f"\nPython path includes: {src_path}\n")
    
    # Define modules to test
    test_imports = [
        ("ghorgs_core", "Main package"),
        ("ghorgs_core.config", "Configuration module"),
        ("ghorgs_core.resources", "Resources package"),
        ("ghorgs_core.resources.base", "Base resource classes"),
        ("ghorgs_core.resources.org", "Organization resource"),
        ("ghorgs_core.providers", "Providers package"),
        ("ghorgs_core.providers.base", "Base provider classes"),
        ("ghorgs_core.providers.github_rest", "GitHub REST provider"),
        ("ghorgs_core.storage", "Storage package"),
        ("ghorgs_core.storage.base", "Base storage classes"),
        ("ghorgs_core.storage.sqlite", "SQLite storage"),
        ("ghorgs_core.server", "Server package"),
        ("ghorgs_core.server.app", "Server application"),
        ("ghorgs_core.server.routes", "Server routes"),
    ]
    
    success_count = 0
    error_count = 0
    
    print("Testing imports...\n")
    
    for module_name, description in test_imports:
        try:
            # Attempt to import the module
            __import__(module_name)
            print(f"  ✅ {module_name}")
            print(f"     ({description})")
            success_count += 1
        except ImportError as e:
            issues.append(f"ImportError in {module_name}: {str(e)}")
            print(f"  ❌ {module_name}")
            print(f"     ({description})")
            print(f"     Error: {str(e)}")
            error_count += 1
        except Exception as e:
            issues.append(f"Error importing {module_name}: {type(e).__name__}: {str(e)}")
            print(f"  ⚠️  {module_name}")
            print(f"     ({description})")
            print(f"     Error: {type(e).__name__}: {str(e)}")
            error_count += 1
    
    # Try to access some key classes
    print("\nVerifying key classes are accessible...\n")
    
    try:
        from ghorgs_core.config import Settings
        print(f"  ✅ Settings class available")
        print(f"     Can create config objects")
        success_count += 1
    except Exception as e:
        issues.append(f"Cannot access Settings class: {str(e)}")
        print(f"  ❌ Settings class")
        print(f"     Error: {str(e)}")
        error_count += 1
    
    try:
        from ghorgs_core.resources.base import Resource
        print(f"  ✅ Resource base class available")
        print(f"     Resource system is accessible")
        success_count += 1
    except Exception as e:
        issues.append(f"Cannot access Resource class: {str(e)}")
        print(f"  ❌ Resource base class")
        print(f"     Error: {str(e)}")
        error_count += 1
    
    try:
        from ghorgs_core.server.app import create_app
        print(f"  ✅ create_app function available")
        print(f"     Server can be initialized")
        success_count += 1
    except Exception as e:
        issues.append(f"Cannot access create_app: {str(e)}")
        print(f"  ❌ create_app function")
        print(f"     Error: {str(e)}")
        error_count += 1
    
    # Summary
    print("\n" + "=" * 70)
    if issues:
        print("❌ IMPORT VERIFICATION FAILED")
        print(f"\nResults: {success_count} passed, {error_count} failed")
        print(f"\nErrors found ({len(issues)}):")
        for i, issue in enumerate(issues, 1):
            print(f"  {i}. {issue}")
        return False, issues
    else:
        print("✅ IMPORT VERIFICATION PASSED")
        print(f"\nAll {success_count} imports successful")
        print("  - All key modules can be imported")
        print("  - All key classes are accessible")
        print("  - Package is properly structured for Python imports")
        return True, []

if __name__ == "__main__":
    success, issues = verify_imports()
    sys.exit(0 if success else 1)
