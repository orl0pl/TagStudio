# Copyright (C) 2024 Travis Abendshien (CyanVoxel).
# Licensed under the GPL-3.0 License.
# Created for TagStudio: https://github.com/CyanVoxel/TagStudio

"""Comprehensive test fixtures for TagStudio REST API."""

import asyncio
import tempfile
import shutil
from pathlib import Path
from typing import AsyncGenerator, Generator
from unittest.mock import AsyncMock, MagicMock

import pytest
import httpx
from fastapi.testclient import TestClient

from tagstudio.api.main import app
from tagstudio.core.library.alchemy.library import Library


@pytest.fixture
def test_library_dir() -> Generator[Path, None, None]:
    """Create a temporary directory for testing libraries."""
    temp_dir = Path(tempfile.mkdtemp(prefix="tagstudio_test_"))
    yield temp_dir
    # Cleanup
    if temp_dir.exists():
        shutil.rmtree(temp_dir, ignore_errors=True)


@pytest.fixture
def test_client() -> Generator[TestClient, None, None]:
    """Create a test client for the FastAPI app."""
    with TestClient(app) as client:
        yield client


@pytest.fixture
async def async_test_client() -> AsyncGenerator[httpx.AsyncClient, None]:
    """Create an async test client for HTTP requests."""
    async with httpx.AsyncClient(base_url="http://test", transport=httpx.AsyncMockTransport()) as client:
        yield client


@pytest.fixture
def mock_library() -> MagicMock:
    """Create a mock library instance."""
    mock_lib = MagicMock(spec=Library)
    mock_lib.engine = MagicMock()
    mock_lib.library_dir = Path("/test/library")
    mock_lib.folder = MagicMock()
    mock_lib.folder.id = 1
    return mock_lib


@pytest.fixture
def sample_entry_data() -> dict:
    """Sample entry data for testing."""
    return {
        "path": "/test/images/photo1.jpg",
        "filename": "photo1.jpg",
        "fields": [
            {"field_id": "TITLE", "value": "Test Photo"},
            {"field_id": "DESCRIPTION", "value": "A test photo"}
        ],
        "tag_ids": [1, 2, 3]
    }


@pytest.fixture
def sample_tag_data() -> dict:
    """Sample tag data for testing."""
    return {
        "name": "Test Tag",
        "shorthand": "tt",
        "color_namespace": "test",
        "color_slug": "blue",
        "is_hidden": False,
        "parent_ids": [],
        "alias_names": ["test", "testing"],
        "alias_ids": []
    }


@pytest.fixture
def sample_search_request() -> dict:
    """Sample search request data."""
    return {
        "query": "",
        "page": 0,
        "page_size": 50,
        "sort_by": "date_added",
        "sort_order": "asc",
        "show_hidden_entries": False
    }


@pytest.fixture
def sample_namespace_data() -> dict:
    """Sample namespace data for testing."""
    return {
        "namespace": "test_namespace",
        "name": "Test Namespace"
    }


@pytest.fixture
def sample_color_group_data() -> dict:
    """Sample color group data for testing."""
    return {
        "namespace": "test",
        "slug": "test_color",
        "name": "Test Color",
        "primary": "#FF0000",
        "secondary": "#00FF00",
        "color_border": False
    }


@pytest.fixture
def mock_entry() -> MagicMock:
    """Create a mock entry object."""
    mock_entry = MagicMock()
    mock_entry.id = 1
    mock_entry.path = Path("/test/photo.jpg")
    mock_entry.filename = "photo.jpg"
    mock_entry.date_added = MagicMock()
    mock_entry.date_added.isoformat.return_value = "2024-01-01T12:00:00"
    mock_entry.fields = []
    mock_entry.tags = []
    return mock_entry


@pytest.fixture
def mock_tag() -> MagicMock:
    """Create a mock tag object."""
    mock_tag = MagicMock()
    mock_tag.id = 1
    mock_tag.name = "Test Tag"
    mock_tag.shorthand = "tt"
    mock_tag.color_namespace = "test"
    mock_tag.color_slug = "blue"
    mock_tag.disambiguation_id = None
    mock_tag.is_hidden = False
    mock_tag.aliases = []
    mock_tag.parent_tags = []
    mock_tag.color = MagicMock()
    return mock_tag


@pytest.fixture
def mock_namespace() -> MagicMock:
    """Create a mock namespace object."""
    mock_namespace = MagicMock()
    mock_namespace.id = 1
    mock_namespace.namespace = "test_namespace"
    mock_namespace.name = "Test Namespace"
    return mock_namespace


@pytest.fixture
def mock_color_group() -> MagicMock:
    """Create a mock color group object."""
    mock_color = MagicMock()
    mock_color.id = 1
    mock_color.namespace = "test"
    mock_color.slug = "test_color"
    mock_color.name = "Test Color"
    mock_color.primary = "#FF0000"
    mock_color.secondary = "#00FF00"
    mock_color.color_border = False
    return mock_color


@pytest.fixture
def api_base_url() -> str:
    """Base URL for API testing."""
    return "http://testserver/api/v1"


class APITestHelper:
    """Helper class for API testing."""
    
    def __init__(self, client: TestClient):
        self.client = client
    
    def health_check(self):
        """Test health check endpoint."""
        response = self.client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "library_open" in data
        return data
    
    def open_library(self, library_dir: Path):
        """Open a library."""
        response = self.client.post(
            "/api/v1/libraries/open",
            json={"library_dir": str(library_dir)}
        )
        assert response.status_code == 200
        return response.json()
    
    def create_library(self, library_dir: Path):
        """Create a new library."""
        response = self.client.post(
            "/api/v1/libraries/create",
            json={"library_dir": str(library_dir)}
        )
        assert response.status_code == 200
        return response.json()
    
    def get_library_status(self):
        """Get library status."""
        response = self.client.get("/api/v1/libraries/status")
        assert response.status_code == 200
        return response.json()
    
    def list_tags(self, **params):
        """List tags."""
        response = self.client.get("/api/v1/tags", params=params)
        assert response.status_code == 200
        return response.json()
    
    def create_tag(self, tag_data: dict):
        """Create a tag."""
        response = self.client.post("/api/v1/tags", json=tag_data)
        assert response.status_code == 200
        return response.json()
    
    def list_entries(self, **params):
        """List entries."""
        response = self.client.get("/api/v1/entries", params=params)
        assert response.status_code == 200
        return response.json()
    
    def create_entry(self, entry_data: dict):
        """Create an entry."""
        response = self.client.post("/api/v1/entries", json=entry_data)
        assert response.status_code == 200
        return response.json()
    
    def search_entries(self, search_data: dict):
        """Search entries."""
        response = self.client.post("/api/v1/search/entries", json=search_data)
        assert response.status_code == 200
        return response.json()
    
    def search_tags(self, search_data: dict):
        """Search tags."""
        response = self.client.post("/api/v1/search/tags", json=search_data)
        assert response.status_code == 200
        return response.json()
    
    def create_namespace(self, namespace_data: dict):
        """Create a namespace."""
        response = self.client.post("/api/v1/namespaces", json=namespace_data)
        assert response.status_code == 200
        return response.json()
    
    def create_color_group(self, color_data: dict):
        """Create a color group."""
        response = self.client.post("/api/v1/colors", json=color_data)
        assert response.status_code == 200
        return response.json()


@pytest.fixture
def api_helper(test_client: TestClient) -> APITestHelper:
    """Create an API test helper."""
    return APITestHelper(test_client)


# Pytest configuration
def pytest_configure(config):
    """Configure pytest."""
    config.addinivalue_line("markers", "slow: marks tests as slow (deselect with '-m \"not slow\"')")
    config.addinivalue_line("markers", "integration: marks tests as integration tests")
    config.addinivalue_line("markers", "unit: marks tests as unit tests")


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()