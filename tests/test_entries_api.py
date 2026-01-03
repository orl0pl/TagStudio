# Copyright (C) 2024 Travis Abendshien (CyanVoxel).
# Licensed under the GPL-3.0 License.
# Created for TagStudio: https://github.com/CyanVoxel/TagStudio

"""Unit tests for TagStudio REST API entry management endpoints."""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock

from tagstudio.api.main import app
from tagstudio.core.library.alchemy.library import Library


class TestEntryEndpoints:
    """Test cases for entry management endpoints."""
    
    @patch('tagstudio.api.routes.entries.get_library')
    def test_list_entries_success(self, mock_get_library, test_client: TestClient):
        """Test successful entry listing."""
        # Mock the library instance
        mock_lib = MagicMock(spec=Library)
        mock_lib.engine = MagicMock()  # Library is open
        mock_lib.entries_count = 2
        
        mock_entry1 = MagicMock()
        mock_entry1.id = 1
        mock_entry1.path = MagicMock()
        mock_entry1.path.__str__ = lambda self: "/test/photo1.jpg"
        mock_entry1.filename = "photo1.jpg"
        mock_entry1.date_added = MagicMock()
        mock_entry1.date_added.isoformat.return_value = "2024-01-01T12:00:00"
        mock_entry1.fields = []
        mock_entry1.tags = []
        
        mock_entry2 = MagicMock()
        mock_entry2.id = 2
        mock_entry2.path = MagicMock()
        mock_entry2.path.__str__ = lambda self: "/test/photo2.jpg"
        mock_entry2.filename = "photo2.jpg"
        mock_entry2.date_added = MagicMock()
        mock_entry2.date_added.isoformat.return_value = "2024-01-02T12:00:00"
        mock_entry2.fields = []
        mock_entry2.tags = []
        
        mock_lib.all_entries.return_value = [mock_entry1, mock_entry2]
        mock_get_library.return_value = mock_lib
        
        response = test_client.get("/api/v1/entries")
        
        assert response.status_code == 200
        data = response.json()
        assert data["total_count"] == 2
        assert data["page_size"] == 50
        assert len(data["entries"]) == 2
    
    @patch('tagstudio.api.routes.entries.get_library')
    def test_list_entries_no_library(self, mock_get_library, test_client: TestClient):
        """Test entry listing when no library is open."""
        # Mock the library instance
        mock_lib = MagicMock(spec=Library)
        mock_lib.engine = None  # Library is closed
        mock_get_library.return_value = mock_lib
        
        response = test_client.get("/api/v1/entries")
        
        assert response.status_code == 400
        data = response.json()
        assert "No library is currently open" in data["detail"]
    
    @patch('tagstudio.api.routes.entries.get_library')
    def test_get_entry_success(self, mock_get_library, test_client: TestClient):
        """Test successful entry retrieval."""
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
        
        mock_lib.get_entry_full.return_value = mock_entry
        mock_get_library.return_value = mock_lib
        
        response = test_client.get("/api/v1/entries/1")
        
        assert response.status_code == 200
        data = response.json()
        assert data["entry"]["id"] == 1
        assert data["entry"]["filename"] == "photo.jpg"
    
    @patch('tagstudio.api.routes.entries.get_library')
    def test_get_entry_not_found(self, mock_get_library, test_client: TestClient):
        """Test entry retrieval when entry doesn't exist."""
        # Mock the library instance
        mock_lib = MagicMock(spec=Library)
        mock_lib.engine = MagicMock()  # Library is open
        mock_lib.get_entry_full.return_value = None  # Entry not found
        mock_get_library.return_value = mock_lib
        
        response = test_client.get("/api/v1/entries/999")
        
        assert response.status_code == 404
        data = response.json()
        assert "not found" in data["detail"]
    
    @patch('tagstudio.api.routes.entries.get_library')
    def test_create_entry_success(self, mock_get_library, test_client: TestClient, sample_entry_data):
        """Test successful entry creation."""
        # Mock the library instance
        mock_lib = MagicMock(spec=Library)
        mock_lib.engine = MagicMock()  # Library is open
        
        mock_entry = MagicMock()
        mock_entry.id = 1
        mock_entry.path = MagicMock()
        mock_entry.path.__str__ = lambda self: sample_entry_data["path"]
        mock_entry.filename = sample_entry_data["filename"]
        mock_entry.date_added = MagicMock()
        mock_entry.date_added.isoformat.return_value = "2024-01-01T12:00:00"
        mock_entry.fields = []
        mock_entry.tags = []
        
        mock_lib.has_path_entry.return_value = False  # Path doesn't exist
        mock_lib.folder = MagicMock()
        mock_lib.add_entries.return_value = [1]  # Return new entry ID
        mock_lib.add_field_to_entry.return_value = True
        mock_lib.add_tags_to_entries.return_value = 3
        mock_lib.get_entry_full.return_value = mock_entry
        mock_get_library.return_value = mock_lib
        
        response = test_client.post("/api/v1/entries", json=sample_entry_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["entry"]["filename"] == sample_entry_data["filename"]
    
    @patch('tagstudio.api.routes.entries.get_library')
    def test_create_entry_already_exists(self, mock_get_library, test_client: TestClient, sample_entry_data):
        """Test entry creation when entry already exists."""
        # Mock the library instance
        mock_lib = MagicMock(spec=Library)
        mock_lib.engine = MagicMock()  # Library is open
        mock_lib.has_path_entry.return_value = True  # Path already exists
        mock_get_library.return_value = mock_lib
        
        response = test_client.post("/api/v1/entries", json=sample_entry_data)
        
        assert response.status_code == 400
        data = response.json()
        assert "already exists" in data["detail"]
    
    @patch('tagstudio.api.routes.entries.get_library')
    def test_delete_entry_success(self, mock_get_library, test_client: TestClient):
        """Test successful entry deletion."""
        # Mock the library instance
        mock_lib = MagicMock(spec=Library)
        mock_lib.engine = MagicMock()  # Library is open
        
        mock_entry = MagicMock()
        mock_entry.id = 1
        mock_lib.get_entry.return_value = mock_entry
        mock_get_library.return_value = mock_lib
        
        response = test_client.delete("/api/v1/entries/1")
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "deleted successfully" in data["message"]
        mock_lib.remove_entries.assert_called_once_with([1])
    
    @patch('tagstudio.api.routes.entries.get_library')
    def test_add_field_to_entry_success(self, mock_get_library, test_client: TestClient):
        """Test successful field addition to entry."""
        # Mock the library instance
        mock_lib = MagicMock(spec=Library)
        mock_lib.engine = MagicMock()  # Library is open
        
        mock_entry = MagicMock()
        mock_entry.id = 1
        
        mock_field = MagicMock()
        mock_field.id = 1
        mock_field.type = "TEXT_LINE"
        mock_field.type_key = "TITLE"
        mock_field.position = 0
        mock_field.value = "Test Title"
        
        mock_lib.get_entry.return_value = mock_entry
        mock_lib.add_field_to_entry.return_value = True
        mock_lib.get_entry_full.return_value = MagicMock(fields=[mock_field])
        mock_get_library.return_value = mock_lib
        
        field_data = {"field_id": "TITLE", "value": "Test Title"}
        response = test_client.post("/api/v1/entries/1/fields", json=field_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "Field added successfully" in data["message"]
    
    @patch('tagstudio.api.routes.entries.get_library')
    def test_bulk_add_tags_success(self, mock_get_library, test_client: TestClient):
        """Test successful bulk tag addition."""
        # Mock the library instance
        mock_lib = MagicMock(spec=Library)
        mock_lib.engine = MagicMock()  # Library is open
        mock_lib.add_tags_to_entries.return_value = 6  # 2 entries * 3 tags
        mock_get_library.return_value = mock_lib
        
        bulk_data = {
            "entry_ids": [1, 2],
            "tag_ids": [1, 2, 3]
        }
        response = test_client.post("/api/v1/entries/bulk/add-tags", json=bulk_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["affected_count"] == 6


if __name__ == "__main__":
    pytest.main([__file__])