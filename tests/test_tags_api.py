# Copyright (C) 2024 Travis Abendshien (CyanVoxel).
# Licensed under the GPL-3.0 License.
# Created for TagStudio: https://github.com/CyanVoxel/TagStudio

"""Unit tests for TagStudio REST API tag management endpoints."""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock

from tagstudio.api.main import app
from tagstudio.core.library.alchemy.library import Library


class TestTagEndpoints:
    """Test cases for tag management endpoints."""
    
    @patch('tagstudio.api.routes.tags.get_library')
    def test_list_tags_success(self, mock_get_library, test_client: TestClient):
        """Test successful tag listing."""
        # Mock the library instance
        mock_lib = MagicMock(spec=Library)
        mock_lib.engine = MagicMock()  # Library is open
        mock_lib.tags = [
            MagicMock(id=1, name="Tag1", shorthand="t1", color_namespace="test", color_slug="blue", 
                     disambiguation_id=None, is_hidden=False, aliases=[], parent_tags=[], color=None),
            MagicMock(id=2, name="Tag2", shorthand="t2", color_namespace="test", color_slug="red", 
                     disambiguation_id=None, is_hidden=False, aliases=[], parent_tags=[], color=None)
        ]
        mock_get_library.return_value = mock_lib
        
        response = test_client.get("/api/v1/tags")
        
        assert response.status_code == 200
        data = response.json()
        assert data["total_count"] == 2
        assert len(data["tags"]) == 2
    
    @patch('tagstudio.api.routes.tags.get_library')
    def test_list_tags_no_library(self, mock_get_library, test_client: TestClient):
        """Test tag listing when no library is open."""
        # Mock the library instance
        mock_lib = MagicMock(spec=Library)
        mock_lib.engine = None  # Library is closed
        mock_get_library.return_value = mock_lib
        
        response = test_client.get("/api/v1/tags")
        
        assert response.status_code == 400
        data = response.json()
        assert "No library is currently open" in data["detail"]
    
    @patch('tagstudio.api.routes.tags.get_library')
    def test_get_tag_success(self, mock_get_library, test_client: TestClient):
        """Test successful tag retrieval."""
        # Mock the library instance
        mock_lib = MagicMock(spec=Library)
        mock_lib.engine = MagicMock()  # Library is open
        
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
        mock_tag.color = None
        
        mock_lib.get_tag.return_value = mock_tag
        mock_get_library.return_value = mock_lib
        
        response = test_client.get("/api/v1/tags/1")
        
        assert response.status_code == 200
        data = response.json()
        assert data["tag"]["id"] == 1
        assert data["tag"]["name"] == "Test Tag"
    
    @patch('tagstudio.api.routes.tags.get_library')
    def test_get_tag_not_found(self, mock_get_library, test_client: TestClient):
        """Test tag retrieval when tag doesn't exist."""
        # Mock the library instance
        mock_lib = MagicMock(spec=Library)
        mock_lib.engine = MagicMock()  # Library is open
        mock_lib.get_tag.return_value = None  # Tag not found
        mock_get_library.return_value = mock_lib
        
        response = test_client.get("/api/v1/tags/999")
        
        assert response.status_code == 404
        data = response.json()
        assert "not found" in data["detail"]
    
    @patch('tagstudio.api.routes.tags.get_library')
    def test_create_tag_success(self, mock_get_library, test_client: TestClient, sample_tag_data):
        """Test successful tag creation."""
        # Mock the library instance
        mock_lib = MagicMock(spec=Library)
        mock_lib.engine = MagicMock()  # Library is open
        
        mock_tag = MagicMock()
        mock_tag.id = 1
        mock_tag.name = sample_tag_data["name"]
        mock_tag.shorthand = sample_tag_data["shorthand"]
        mock_tag.color_namespace = sample_tag_data["color_namespace"]
        mock_tag.color_slug = sample_tag_data["color_slug"]
        mock_tag.is_hidden = sample_tag_data["is_hidden"]
        mock_tag.aliases = []
        mock_tag.parent_tags = []
        mock_tag.color = None
        
        mock_lib.get_tag_by_name.return_value = None  # Tag doesn't exist
        mock_lib.add_tag.return_value = mock_tag
        mock_get_library.return_value = mock_lib
        
        response = test_client.post("/api/v1/tags", json=sample_tag_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["tag"]["name"] == sample_tag_data["name"]
    
    @patch('tagstudio.api.routes.tags.get_library')
    def test_create_tag_already_exists(self, mock_get_library, test_client: TestClient, sample_tag_data):
        """Test tag creation when tag already exists."""
        # Mock the library instance
        mock_lib = MagicMock(spec=Library)
        mock_lib.engine = MagicMock()  # Library is open
        
        # Tag already exists
        mock_lib.get_tag_by_name.return_value = MagicMock()
        mock_get_library.return_value = mock_lib
        
        response = test_client.post("/api/v1/tags", json=sample_tag_data)
        
        assert response.status_code == 400
        data = response.json()
        assert "already exists" in data["detail"]
    
    @patch('tagstudio.api.routes.tags.get_library')
    def test_search_tags_success(self, mock_get_library, test_client: TestClient):
        """Test successful tag search."""
        # Mock the library instance
        mock_lib = MagicMock(spec=Library)
        mock_lib.engine = MagicMock()  # Library is open
        
        mock_tag = MagicMock()
        mock_tag.id = 1
        mock_tag.name = "Search Tag"
        mock_tag.shorthand = "st"
        
        # Mock search results
        mock_lib.search_tags.return_value = ({mock_tag}, set())
        mock_get_library.return_value = mock_lib
        
        search_data = {"name": "Search", "limit": 10}
        response = test_client.post("/api/v1/tags/search", json=search_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["total_count"] == 1
        assert len(data["direct_tags"]) == 1
    
    @patch('tagstudio.api.routes.tags.get_library')
    def test_delete_tag_success(self, mock_get_library, test_client: TestClient):
        """Test successful tag deletion."""
        # Mock the library instance
        mock_lib = MagicMock(spec=Library)
        mock_lib.engine = MagicMock()  # Library is open
        
        mock_tag = MagicMock()
        mock_tag.id = 1
        mock_lib.get_tag.return_value = mock_tag
        mock_get_library.return_value = mock_lib
        
        response = test_client.delete("/api/v1/tags/1")
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "deleted successfully" in data["message"]
        mock_lib.remove_tag.assert_called_once_with(1)
    
    @patch('tagstudio.api.routes.tags.get_library')
    def test_delete_tag_not_found(self, mock_get_library, test_client: TestClient):
        """Test tag deletion when tag doesn't exist."""
        # Mock the library instance
        mock_lib = MagicMock(spec=Library)
        mock_lib.engine = MagicMock()  # Library is open
        mock_lib.get_tag.return_value = None  # Tag not found
        mock_get_library.return_value = mock_lib
        
        response = test_client.delete("/api/v1/tags/999")
        
        assert response.status_code == 404
        data = response.json()
        assert "not found" in data["detail"]


if __name__ == "__main__":
    pytest.main([__file__])