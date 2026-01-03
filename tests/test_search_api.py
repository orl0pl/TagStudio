# Copyright (C) 2024 Travis Abendshien (CyanVoxel).
# Licensed under the GPL-3.0 License.
# Created for TagStudio: https://github.com/CyanVoxel/TagStudio

"""Unit tests for TagStudio REST API search endpoints."""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock

from tagstudio.api.main import app
from tagstudio.core.library.alchemy.library import Library


class TestSearchEndpoints:
    """Test cases for search endpoints."""
    
    @patch('tagstudio.api.routes.search.get_library')
    def test_search_entries_success(self, mock_get_library, test_client: TestClient, sample_search_request):
        """Test successful entry search."""
        # Mock the library instance
        mock_lib = MagicMock(spec=Library)
        mock_lib.engine = MagicMock()  # Library is open
        
        mock_entry = MagicMock()
        mock_entry.id = 1
        mock_entry.path = MagicMock()
        mock_entry.path.__str__ = lambda self: "/test/photo.jpg"
        mock_entry.filename = "photo.jpg"
        mock_entry.date_added = MagicMock()
        mock_entry.date_added.isoformat.return_value = "2024-01-01T12:00:00"
        mock_entry.fields = []
        mock_entry.tags = []
        
        mock_search_result = MagicMock()
        mock_search_result.total_count = 1
        mock_search_result.ids = [1]
        
        mock_lib.search_library.return_value = mock_search_result
        mock_lib.get_entries_full.return_value = [mock_entry]
        mock_get_library.return_value = mock_lib
        
        response = test_client.post("/api/v1/search/entries", json=sample_search_request)
        
        assert response.status_code == 200
        data = response.json()
        assert data["total_count"] == 1
        assert len(data["entries"]) == 1
    
    @patch('tagstudio.api.routes.search.get_library')
    def test_search_entries_no_library(self, mock_get_library, test_client: TestClient, sample_search_request):
        """Test entry search when no library is open."""
        # Mock the library instance
        mock_lib = MagicMock(spec=Library)
        mock_lib.engine = None  # Library is closed
        mock_get_library.return_value = mock_lib
        
        response = test_client.post("/api/v1/search/entries", json=sample_search_request)
        
        assert response.status_code == 400
        data = response.json()
        assert "No library is currently open" in data["detail"]
    
    @patch('tagstudio.api.routes.search.get_library')
    def test_search_entries_get(self, mock_get_library, test_client: TestClient):
        """Test entry search using GET parameters."""
        # Mock the library instance
        mock_lib = MagicMock(spec=Library)
        mock_lib.engine = MagicMock()  # Library is open
        
        mock_entry = MagicMock()
        mock_entry.id = 1
        mock_entry.path = MagicMock()
        mock_entry.path.__str__ = lambda self: "/test/photo.jpg"
        mock_entry.filename = "photo.jpg"
        mock_entry.date_added = MagicMock()
        mock_entry.date_added.isoformat.return_value = "2024-01-01T12:00:00"
        mock_entry.fields = []
        mock_entry.tags = []
        
        mock_search_result = MagicMock()
        mock_search_result.total_count = 1
        mock_search_result.ids = [1]
        
        mock_lib.search_library.return_value = mock_search_result
        mock_lib.get_entries_full.return_value = [mock_entry]
        mock_get_library.return_value = mock_lib
        
        response = test_client.get("/api/v1/search/entries?query=&page=0&page_size=10")
        
        assert response.status_code == 200
        data = response.json()
        assert data["total_count"] == 1
        assert len(data["entries"]) == 1
    
    @patch('tagstudio.api.routes.search.get_library')
    def test_search_tags_success(self, mock_get_library, test_client: TestClient):
        """Test successful tag search."""
        # Mock the library instance
        mock_lib = MagicMock(spec=Library)
        mock_lib.engine = MagicMock()  # Library is open
        
        mock_tag = MagicMock()
        mock_tag.id = 1
        mock_tag.name = "Search Tag"
        mock_tag.shorthand = "st"
        mock_tag.color_namespace = "test"
        mock_tag.color_slug = "blue"
        mock_tag.disambiguation_id = None
        mock_tag.is_hidden = False
        mock_tag.aliases = []
        mock_tag.parent_tags = []
        mock_tag.color = None
        
        # Mock search results
        mock_lib.search_tags.return_value = ({mock_tag}, set())
        mock_get_library.return_value = mock_lib
        
        search_data = {"name": "Search", "limit": 10}
        response = test_client.post("/api/v1/search/tags", json=search_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["total_count"] == 1
        assert len(data["direct_tags"]) == 1
        assert data["direct_tags"][0]["name"] == "Search Tag"
    
    @patch('tagstudio.api.routes.search.get_library')
    def test_search_tags_no_library(self, mock_get_library, test_client: TestClient):
        """Test tag search when no library is open."""
        # Mock the library instance
        mock_lib = MagicMock(spec=Library)
        mock_lib.engine = None  # Library is closed
        mock_get_library.return_value = mock_lib
        
        search_data = {"name": "Search", "limit": 10}
        response = test_client.post("/api/v1/search/tags", json=search_data)
        
        assert response.status_code == 400
        data = response.json()
        assert "No library is currently open" in data["detail"]
    
    @patch('tagstudio.api.routes.search.get_library')
    def test_get_search_suggestions_success(self, mock_get_library, test_client: TestClient):
        """Test successful search suggestions."""
        # Mock the library instance
        mock_lib = MagicMock(spec=Library)
        mock_lib.engine = MagicMock()  # Library is open
        
        mock_tag = MagicMock()
        mock_tag.id = 1
        mock_tag.name = "Suggestion Tag"
        mock_tag.shorthand = "st"
        
        # Mock search results
        mock_lib.search_tags.return_value = ({mock_tag}, set())
        mock_get_library.return_value = mock_lib
        
        response = test_client.get("/api/v1/search/suggestions/sugg")
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert len(data["suggestions"]) == 1
        assert data["suggestions"][0]["name"] == "Suggestion Tag"
    
    @patch('tagstudio.api.routes.search.get_library')
    def test_get_search_statistics_success(self, mock_get_library, test_client: TestClient):
        """Test successful search statistics."""
        # Mock the library instance
        mock_lib = MagicMock(spec=Library)
        mock_lib.engine = MagicMock()  # Library is open
        mock_lib.entries_count = 100
        mock_lib.tags = [MagicMock() for _ in range(25)]
        mock_lib.namespaces = [MagicMock() for _ in range(5)]
        mock_lib.field_types = {"TITLE": MagicMock(), "DESCRIPTION": MagicMock()}
        mock_get_library.return_value = mock_lib
        
        response = test_client.get("/api/v1/search/stats")
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["statistics"]["total_entries"] == 100
        assert data["statistics"]["total_tags"] == 25
        assert data["statistics"]["total_namespaces"] == 5
        assert len(data["statistics"]["field_types"]) == 2


if __name__ == "__main__":
    pytest.main([__file__])