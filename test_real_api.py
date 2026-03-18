#!/usr/bin/env python3
"""
Test real GitHub API integration from within Poetry environment.

Agent: GHORGS.AWG26.0.1.Q
"""

import asyncio
import os
import sys

# Token will be passed via environment variable  
from ghorgs_core.providers.github_rest import GitHubRESTProvider


async def test_real_api():
    """Test real GitHub API calls."""
    
    # Get token from environment
    token = os.getenv("GITHUB_PAT") or os.getenv("GITHUB_TOKEN")
    
    if not token:
        print("❌ Error: GITHUB_PAT environment variable not set")
        return False
    
    print(f"✓ Found GitHub PAT (length: {len(token)})")
    
    # Create provider
    provider = GitHubRESTProvider(token=token)
    
    try:
        # Test connection
        print("\n1. Testing connection to GitHub API...")
        try:
            is_valid = await provider.validate_connection()
            if not is_valid:
                print("❌ Connection failed - invalid token or API unavailable")
                print("   Trying to get more error details...")
                # Try a test request to see the actual error
                response = await provider.client.get("/user")
                print(f"   Status code: {response.status_code}")
                print(f"   Headers: {response.headers}")
                print(f"   Body: {response.text[:200]}")
                return False
            print("✓ Connection successful")
        except Exception as e:
            print(f"❌ Exception during connection test: {e}")
            import traceback
            traceback.print_exc()
            return False
        
        # Test fetching organizations
        print("\n2. Fetching organizations for authenticated user...")
        orgs = await provider.fetch_many()
        
        if not orgs:
            print("⚠️  No organizations found for this user")
            print("   (This might be expected if user has no org membership)")
        else:
            print(f"✓ Found {len(orgs)} organization(s):")
            for org in orgs:
                print(f"\n   - {org.id}")
                if org.name:
                    print(f"     Name: {org.name}")
                if org.description:
                    print(f"     Description: {org.description[:100]}..." if org.description and len(org.description) > 100 else f"     Description: {org.description}")
                print(f"     Public repos: {org.public_repos}")
                print(f"     Private repos: {org.private_repos}")
                if org.url:
                    print(f"     URL: {org.url}")
        
        # Test fetching specific org (use first org if available)
        if orgs:
            test_org_id = orgs[0].id
            print(f"\n3. Fetching specific organization: {test_org_id}")
            org = await provider.fetch_one(test_org_id)
            if org:
                print(f"✓ Successfully fetched {org.id}")
            else:
                print(f"❌ Failed to fetch {test_org_id}")
                return False
        
        print("\n" + "=" * 60)
        print("✅ ALL TESTS PASSED")
        print("=" * 60)
        print("\nThe GitHubRESTProvider is working correctly!")
        print("Real GitHub data integration is functional.")
        print("\nYou should now be able to see REAL org data in the UI.")
        return True
        
    except Exception as e:
        print(f"\n❌ Error during testing: {e}")
        import traceback
        traceback.print_exc()
        return False
        
    finally:
        # Cleanup
        await provider.cleanup()


if __name__ == "__main__":
    result = asyncio.run(test_real_api())
    sys.exit(0 if result else 1)
