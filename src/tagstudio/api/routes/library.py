# Copyright (C) 2024 Travis Abendshien (CyanVoxel).
# Licensed under the GPL-3.0 License.
# Created for TagStudio: https://github.com/CyanVoxel/TagStudio

"""Library management API routes."""

from pathlib import Path
from typing import Optional

from fastapi import APIRouter, HTTPException, status

from tagstudio.api.models import (
    LibraryOpenRequest, LibraryStatusResponse
)
from tagstudio.api.serializers import validate_library_path
from tagstudio.core.library.alchemy.library import Library

router = APIRouter()

# Global library instance
library_instance: Library = None  # Will be set from main module


def get_library() -> Library:
    """Get the global library instance."""
    global library_instance
    if library_instance is None:
        from tagstudio.api.main import library_instance as main_library
        library_instance = main_library
    return library_instance


@router.post("/libraries/open", response_model=LibraryStatusResponse)
async def open_library(request: LibraryOpenRequest):
    """Open a TagStudio library."""
    lib = get_library()
    
    # Validate library path
    if not validate_library_path(request.library_dir):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Library directory does not exist or is not accessible: {request.library_dir}"
        )
    
    try:
        # Convert paths to Path objects if they're strings
        library_dir = Path(request.library_dir)
        storage_path = Path(request.storage_path) if request.storage_path else None
        
        # Open the library
        status_result = lib.open_library(library_dir, storage_path)
        
        return LibraryStatusResponse(
            library_open=status_result.success,
            library_path=status_result.library_path,
            message=status_result.message,
            json_migration_required=status_result.json_migration_req
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to open library: {str(e)}"
        )


@router.post("/libraries/create", response_model=LibraryStatusResponse)
async def create_library(request: LibraryOpenRequest):
    """Create a new TagStudio library."""
    lib = get_library()
    
    # Validate library path
    library_dir = Path(request.library_dir)
    if library_dir.exists():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Library directory already exists: {library_dir}"
        )
    
    try:
        # Create the directory structure
        library_dir.mkdir(parents=True, exist_ok=True)
        
        # Convert paths to Path objects if they're strings
        storage_path = Path(request.storage_path) if request.storage_path else None
        
        # Open the new library (this will create it)
        status_result = lib.open_library(library_dir, storage_path)
        
        return LibraryStatusResponse(
            library_open=status_result.success,
            library_path=status_result.library_path,
            message="New library created successfully" if status_result.success else "Failed to create library"
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create library: {str(e)}"
        )


@router.get("/libraries/status", response_model=LibraryStatusResponse)
async def get_library_status():
    """Get the current library status."""
    lib = get_library()
    
    return LibraryStatusResponse(
        library_open=lib.engine is not None,
        library_path=lib.library_dir,
        message="Library is open" if lib.engine else "No library open"
    )


@router.post("/libraries/close")
async def close_library():
    """Close the current library."""
    lib = get_library()
    
    try:
        lib.close()
        return {"success": True, "message": "Library closed successfully"}
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to close library: {str(e)}"
        )


@router.get("/libraries/backup")
async def create_library_backup():
    """Create a backup of the current library."""
    lib = get_library()
    
    if not lib.engine:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No library is currently open"
        )
    
    try:
        backup_path = lib.save_library_backup_to_disk()
        return {
            "success": True, 
            "message": "Library backup created successfully",
            "backup_path": str(backup_path)
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create backup: {str(e)}"
        )