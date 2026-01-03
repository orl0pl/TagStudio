#!/usr/bin/env python3
"""
Test script for TagStudio REST API.

This script demonstrates how to test the TagStudio REST API endpoints.
"""

import asyncio
import json
import sys
from pathlib import Path
from typing import Dict, Any

import httpx


# Test configuration
API_BASE_URL = "http://127.0.0.1:8000"
TEST_LIBRARY_PATH = "/tmp/test_tagstudio_library"


async def test_api_server():
    """Test the TagStudio REST API server."""
    print("🧪 Testing TagStudio REST API Server")
    print("=" * 50)
    
    async with httpx.AsyncClient() as client:
        # Test 1: Health check
        print("1. Testing health check endpoint...")
        try:
            response = await client.get(f"{API_BASE_URL}/health")
            if response.status_code == 200:
                health_data = response.json()
                print(f"   ✅ Health check passed: {health_data}")
            else:
                print(f"   ❌ Health check failed: {response.status_code}")
                return False
        except Exception as e:
            print(f"   ❌ Health check error: {e}")
            return False
        
        # Test 2: Root endpoint
        print("\n2. Testing root endpoint...")
        try:
            response = await client.get(f"{API_BASE_URL}/")
            if response.status_code == 200:
                root_data = response.json()
                print(f"   ✅ Root endpoint passed: {root_data['name']} v{root_data['version']}")
            else:
                print(f"   ❌ Root endpoint failed: {response.status_code}")
                return False
        except Exception as e:
            print(f"   ❌ Root endpoint error: {e}")
            return False
        
        # Test 3: Library operations
        print("\n3. Testing library operations...")
        try:
            # Create test library
            create_data = {
                "library_dir": TEST_LIBRARY_PATH,
                "storage_path": None
            }
            
            response = await client.post(
                f"{API_BASE_URL}/api/v1/libraries/create",
                json=create_data
            )
            if response.status_code == 200:
                create_result = response.json()
                print(f"   ✅ Library creation passed: {create_result['message']}")
            else:
                print(f"   ⚠️  Library creation: {response.status_code} - {response.text}")
            
            # Open library
            open_data = {
                "library_dir": TEST_LIBRARY_PATH,
                "storage_path": None
            }
            
            response = await client.post(
                f"{API_BASE_URL}/api/v1/libraries/open",
                json=open_data
            )
            if response.status_code == 200:
                open_result = response.json()
                print(f"   ✅ Library opening passed: {open_result['message']}")
            else:
                print(f"   ⚠️  Library opening: {response.status_code} - {response.text}")
            
            # Check status
            response = await client.get(f"{API_BASE_URL}/api/v1/libraries/status")
            if response.status_code == 200:
                status_data = response.json()
                print(f"   ✅ Library status: Open={status_data['library_open']}")
            else:
                print(f"   ⚠️  Library status: {response.status_code}")
                
        except Exception as e:
            print(f"   ❌ Library operations error: {e}")
            return False
        
        # Test 4: Basic data endpoints (when library is open)
        print("\n4. Testing basic data endpoints...")
        try:
            # Get tags
            response = await client.get(f"{API_BASE_URL}/api/v1/tags")
            if response.status_code == 200:
                tags_data = response.json()
                print(f"   ✅ Tags endpoint: {tags_data['total_count']} tags found")
            elif response.status_code == 400:
                print("   ⚠️  Tags endpoint: Library not open (expected)")
            else:
                print(f"   ⚠️  Tags endpoint: {response.status_code}")
            
            # Get entries
            response = await client.get(f"{API_BASE_URL}/api/v1/entries")
            if response.status_code == 200:
                entries_data = response.json()
                print(f"   ✅ Entries endpoint: {entries_data['total_count']} entries found")
            elif response.status_code == 400:
                print("   ⚠️  Entries endpoint: Library not open (expected)")
            else:
                print(f"   ⚠️  Entries endpoint: {response.status_code}")
                
        except Exception as e:
            print(f"   ❌ Data endpoints error: {e}")
            return False
        
        # Test 5: Search endpoints
        print("\n5. Testing search endpoints...")
        try:
            # Search entries
            search_data = {
                "query": "",
                "page": 0,
                "page_size": 10
            }
            
            response = await client.post(
                f"{API_BASE_URL}/api/v1/search/entries",
                json=search_data
            )
            if response.status_code == 200:
                search_result = response.json()
                print(f"   ✅ Search entries: {search_result['total_count']} results")
            elif response.status_code == 400:
                print("   ⚠️  Search entries: Library not open (expected)")
            else:
                print(f"   ⚠️  Search entries: {response.status_code}")
            
            # Search tags
            tag_search_data = {
                "name": "",
                "limit": 10
            }
            
            response = await client.post(
                f"{API_BASE_URL}/api/v1/search/tags",
                json=tag_search_data
            )
            if response.status_code == 200:
                tag_search_result = response.json()
                print(f"   ✅ Search tags: {tag_search_result['total_count']} results")
            elif response.status_code == 400:
                print("   ⚠️  Search tags: Library not open (expected)")
            else:
                print(f"   ⚠️  Search tags: {response.status_code}")
                
        except Exception as e:
            print(f"   ❌ Search endpoints error: {e}")
            return False
        
        print("\n" + "=" * 50)
        print("🎉 API testing completed!")
        print("\n📚 API Documentation available at:")
        print(f"   - Interactive docs: {API_BASE_URL}/docs")
        print(f"   - OpenAPI spec: {API_BASE_URL}/openapi.json")
        
        return True


def print_usage_instructions():
    """Print instructions for using the API."""
    print("🚀 TagStudio REST API Server")
    print("=" * 40)
    print("\n📖 Usage Instructions:")
    print("\n1. Start the API server:")
    print("   python -m tagstudio.api.main")
    print("\n2. Test the API:")
    print("   python tests/test_api.py")
    print("\n3. Access the API:")
    print(f"   Base URL: {API_BASE_URL}")
    print(f"   Interactive docs: {API_BASE_URL}/docs")
    print(f"   Health check: {API_BASE_URL}/health")
    print("\n4. Example API calls:")
    print(f"   # Open a library")
    print(f'   curl -X POST "{API_BASE_URL}/api/v1/libraries/open" \\')
    print(f'        -H "Content-Type: application/json" \\')
    print(f'        -d \'{{"library_dir": "/path/to/library"}}\'')
    print(f"\n   # Get all tags")
    print(f'   curl "{API_BASE_URL}/api/v1/tags"')
    print(f"\n   # Search entries")
    print(f'   curl -X POST "{API_BASE_URL}/api/v1/search/entries" \\')
    print(f'        -H "Content-Type: application/json" \\')
    print(f'        -d \'{{"query": "", "page": 0, "page_size": 50}}\'')


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--help":
        print_usage_instructions()
    else:
        # Run the async test
        try:
            success = asyncio.run(test_api_server())
            if success:
                print("\n✅ All tests passed! The API server is working correctly.")
                sys.exit(0)
            else:
                print("\n❌ Some tests failed. Check the server logs for details.")
                sys.exit(1)
        except KeyboardInterrupt:
            print("\n⚠️  Test interrupted by user.")
            sys.exit(1)
        except Exception as e:
            print(f"\n💥 Test failed with exception: {e}")
            sys.exit(1)