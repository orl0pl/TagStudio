# Copyright (C) 2024 Travis Abendshien (CyanVoxel).
# Licensed under the GPL-3.0 License.
# Created for TagStudio: https://github.com/CyanVoxel/TagStudio

"""Unit tests for TagStudio REST API library management endpoints."""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock

from tagstudio.api.main import app
from tagstudio.core.library.alchemy.library import Library


class TestLibraryEndpoints:
    """Test cases for library management endpoints."""
    
    def test_health_check_success(self, test_client: TestClient):
        """Test successful health check."""
        response = test_client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "library_open" in data
    
    def test_root_endpoint(self, test_client: TestClient):
        """Test root endpoint."""
        response = test_client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "TagStudio REST API"
        assert data["version"] == "1.0.0"
        assert "docs" in data
        assert "openapi" in data
    
    @patch('tagstudio.api.routes.library.get_library')
    def test_open_library_success(self, mock_get_library, test_client: TestClient, test_library_dir):
        """Test successful library opening."""
        # Mock the library instance
        mock_lib = MagicMock(spec=Library)
        mock_lib.open_library.return_value = MagicMock(
            success=True,
            library_path=test_library_dir,
            message="Library opened successfully",
            json_migration_req=False
        )
        mock_get_library.return_value = mock_lib
        
        # Mock validate_library_path to return True
        with patch('tagstudio.api.routes.library.validate_library_path', return_value=True):
            response = test_client.post(
                "/api/v1/libraries/open",
                json={"library_dir": str(test_library_dir)}
            )
        
        assert response.status_code == 200
        data = response.json()
        assert data["library_open"] is True
        assert data["message"] == "Library opened successfully"
    
    @patch('tagstudio.api.routes.library.get_library')
    def test_open_library_invalid_path(self, mock_get_library, test_client: TestClient, test_library_dir):
        """Test library opening with invalid path."""
        # Mock the library instance
        mock_lib = MagicMock(spec=Library)
        mock_get_library.return_value = mock_lib
        
        # Mock validate_library_path to return False
        with patch('tagstudio.api.routes.library.validate_library_path', return_value=False):
            response = test_client.post(
                "/api/v1/libraries/open",
                json={"library_dir": str(test_library_dir)}
            )
        
        assert response.status_code == 400
        data = response.json()
        assert "does not exist or is not accessible" in data["detail"]
    
    @patch('tagstudio.api.routes.library.get_library')
    def test_create_library_success(self, mock_get_library, test_client: TestClient, test_library_dir):
        """Test successful library creation."""
        # Use a non-existent subdirectory for library creation
        new_library_dir = test_library_dir / "new_library"
        
        # Mock the library instance
        mock_lib = MagicMock(spec=Library)
        mock_lib.open_library.return_value = MagicMock(
            success=True,
            library_path=new_library_dir,
            message="Library created successfully",
            json_migration_req=False
        )
        mock_get_library.return_value = mock_lib
        
        response = test_client.post(
            "/api/v1/libraries/create",
            json={"library_dir": str(new_library_dir)}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["library_open"] is True
        assert "created successfully" in data["message"]
    
    @patch('tagstudio.api.routes.library.get_library')
    def test_library_status_open(self, mock_get_library, test_client: TestClient):
        """Test library status when library is open."""
        from pathlib import Path
        # Mock the library instance
        mock_lib = MagicMock(spec=Library)
        mock_lib.engine = MagicMock()  # Non-None engine means library is open
        mock_lib.library_dir = Path("/test/library")
        mock_get_library.return_value = mock_lib
        
        response = test_client.get("/api/v1/libraries/status")
        
        assert response.status_code == 200
        data = response.json()
        assert data["library_open"] is True
        assert "Library is open" in data["message"]
    
    @patch('tagstudio.api.routes.library.get_library')
    def test_library_status_closed(self, mock_get_library, test_client: TestClient):
        """Test library status when library is closed."""
        # Mock the library instance
        mock_lib = MagicMock(spec=Library)
        mock_lib.engine = None  # None engine means library is closed
        mock_lib.library_dir = None
        mock_get_library.return_value = mock_lib
        
        response = test_client.get("/api/v1/libraries/status")
        
        assert response.status_code == 200
        data = response.json()
        assert data["library_open"] is False
        assert "No library open" in data["message"]
    
    @patch('tagstudio.api.routes.library.get_library')
    def test_close_library_success(self, mock_get_library, test_client: TestClient):
        """Test successful library closing."""
        # Mock the library instance
        mock_lib = MagicMock(spec=Library)
        mock_get_library.return_value = mock_lib
        
        response = test_client.post("/api/v1/libraries/close")
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "closed successfully" in data["message"]
        mock_lib.close.assert_called_once()


if __name__ == "__main__":
    pytest.main([__file__])