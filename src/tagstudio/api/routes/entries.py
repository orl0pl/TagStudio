# Copyright (C) 2024 Travis Abendshien (CyanVoxel).
# Licensed under the GPL-3.0 License.
# Created for TagStudio: https://github.com/CyanVoxel/TagStudio

"""Entry management API routes."""

from datetime import datetime
from pathlib import Path
from typing import List, Optional

from fastapi import APIRouter, HTTPException, Query, status

from tagstudio.api.models import (
    EntryCreate, EntryResponse, EntryListResponse, EntryUpdate,
    FieldCreate, FieldResponse, BulkOperationResponse, BulkTagOperation
)
from tagstudio.api.serializers import serialize_entry, serialize_field, parse_field_id
from tagstudio.core.library.alchemy.library import Library
from tagstudio.core.library.alchemy.models import Entry

router = APIRouter()


def get_library() -> Library:
    """Get the global library instance."""
    from tagstudio.api.main import library_instance
    return library_instance


@router.get("/entries", response_model=EntryListResponse)
async def list_entries(
    page: int = Query(0, ge=0, description="Page number"),
    page_size: int = Query(50, ge=1, le=1000, description="Items per page"),
    sort_by: Optional[str] = Query(None, description="Sort field"),
    sort_order: str = Query("asc", regex="^(asc|desc)$", description="Sort order")
):
    """List entries with pagination."""
    lib = get_library()
    
    if not lib.engine:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No library is currently open"
        )
    
    try:
        # Get total count
        total_count = lib.entries_count
        
        # Get entries for current page
        # For now, we'll get all entries and slice them
        # TODO: Implement proper offset/limit in the library
        all_entries = list(lib.all_entries(with_joins=True))
        
        # Apply sorting
        if sort_by:
            reverse = sort_order == "desc"
            if sort_by == "filename":
                all_entries.sort(key=lambda e: e.filename.lower(), reverse=reverse)
            elif sort_by == "path":
                all_entries.sort(key=lambda e: str(e.path).lower(), reverse=reverse)
            elif sort_by == "date_added":
                all_entries.sort(key=lambda e: e.date_added or datetime.min, reverse=reverse)
        
        # Apply pagination
        start_idx = page * page_size
        end_idx = start_idx + page_size
        page_entries = all_entries[start_idx:end_idx]
        
        # Serialize entries
        entries_data = [serialize_entry(entry) for entry in page_entries]
        
        return EntryListResponse(
            entries=entries_data,
            total_count=total_count,
            page=page,
            page_size=page_size,
            has_next=end_idx < total_count,
            has_previous=page > 0
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list entries: {str(e)}"
        )


@router.get("/entries/{entry_id}", response_model=EntryResponse)
async def get_entry(entry_id: int):
    """Get a specific entry by ID."""
    lib = get_library()
    
    if not lib.engine:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No library is currently open"
        )
    
    try:
        entry = lib.get_entry_full(entry_id)
        if not entry:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Entry with ID {entry_id} not found"
            )
        
        return EntryResponse(entry=serialize_entry(entry))
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get entry: {str(e)}"
        )


@router.post("/entries", response_model=EntryResponse)
async def create_entry(entry: EntryCreate):
    """Create a new entry."""
    lib = get_library()
    
    if not lib.engine:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No library is currently open"
        )
    
    try:
        # Check if entry already exists
        if lib.has_path_entry(entry.path):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Entry with path {entry.path} already exists"
            )
        
        # Create the entry
        from tagstudio.core.library.alchemy.models import Entry, Folder
        from uuid import uuid4
        
        if not lib.folder:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Library folder not initialized"
            )
        
        new_entry = Entry(
            path=entry.path,
            folder=lib.folder,
            fields=[],
            date_added=datetime.now()
        )
        
        # Add entry to library
        new_ids = lib.add_entries([new_entry])
        if not new_ids:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create entry"
            )
        
        entry_id = new_ids[0]
        
        # Add fields if provided
        if entry.fields:
            for field_data in entry.fields:
                field_id = parse_field_id(field_data["field_id"])
                value = field_data["value"]
                lib.add_field_to_entry(entry_id, field_id=field_id, value=value)
        
        # Add tags if provided
        if entry.tag_ids:
            lib.add_tags_to_entries(entry_id, entry.tag_ids)
        
        # Return the created entry
        created_entry = lib.get_entry_full(entry_id)
        return EntryResponse(entry=serialize_entry(created_entry), message="Entry created successfully")
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create entry: {str(e)}"
        )


@router.put("/entries/{entry_id}", response_model=EntryResponse)
async def update_entry(entry_id: int, update_data: EntryUpdate):
    """Update an existing entry."""
    lib = get_library()
    
    if not lib.engine:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No library is currently open"
        )
    
    try:
        # Check if entry exists
        existing_entry = lib.get_entry(entry_id)
        if not existing_entry:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Entry with ID {entry_id} not found"
            )
        
        # Update path if provided
        if update_data.path:
            if lib.has_path_entry(update_data.path):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Entry with path {update_data.path} already exists"
                )
            lib.update_entry_path(entry_id, update_data.path)
        
        # Note: Field and tag updates would require more complex logic
        # For now, we'll focus on basic entry updates
        # TODO: Implement field and tag update logic
        
        # Return updated entry
        updated_entry = lib.get_entry_full(entry_id)
        return EntryResponse(entry=serialize_entry(updated_entry), message="Entry updated successfully")
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update entry: {str(e)}"
        )


@router.delete("/entries/{entry_id}")
async def delete_entry(entry_id: int):
    """Delete an entry."""
    lib = get_library()
    
    if not lib.engine:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No library is currently open"
        )
    
    try:
        # Check if entry exists
        existing_entry = lib.get_entry(entry_id)
        if not existing_entry:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Entry with ID {entry_id} not found"
            )
        
        # Remove entry
        lib.remove_entries([entry_id])
        
        return {"success": True, "message": f"Entry {entry_id} deleted successfully"}
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete entry: {str(e)}"
        )


@router.post("/entries/{entry_id}/fields", response_model=FieldResponse)
async def add_field_to_entry(entry_id: int, field: FieldCreate):
    """Add a field to an entry."""
    lib = get_library()
    
    if not lib.engine:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No library is currently open"
        )
    
    try:
        # Check if entry exists
        existing_entry = lib.get_entry(entry_id)
        if not existing_entry:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Entry with ID {entry_id} not found"
            )
        
        # Parse field ID
        field_id = parse_field_id(field.field_id)
        
        # Add field
        success = lib.add_field_to_entry(entry_id, field_id=field_id, value=field.value)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to add field to entry"
            )
        
        # Get updated entry and find the new field
        updated_entry = lib.get_entry_full(entry_id)
        new_field = None
        for f in updated_entry.fields:
            if f.type_key == field_id:
                new_field = f
                break
        
        if new_field:
            return FieldResponse(field=serialize_field(new_field), message="Field added successfully")
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Field was added but could not be retrieved"
            )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to add field: {str(e)}"
        )


@router.post("/entries/bulk/add-tags", response_model=BulkOperationResponse)
async def bulk_add_tags_to_entries(operation: BulkTagOperation):
    """Add tags to multiple entries."""
    lib = get_library()
    
    if not lib.engine:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No library is currently open"
        )
    
    try:
        # Add tags to entries
        affected_count = lib.add_tags_to_entries(operation.entry_ids, operation.tag_ids)
        
        return BulkOperationResponse(
            affected_count=affected_count,
            message=f"Added {affected_count} tag-entry relationships"
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to bulk add tags: {str(e)}"
        )


@router.post("/entries/bulk/remove-tags", response_model=BulkOperationResponse)
async def bulk_remove_tags_from_entries(operation: BulkTagOperation):
    """Remove tags from multiple entries."""
    lib = get_library()
    
    if not lib.engine:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No library is currently open"
        )
    
    try:
        # Remove tags from entries
        success = lib.remove_tags_from_entries(operation.entry_ids, operation.tag_ids)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to bulk remove tags"
            )
        
        return BulkOperationResponse(
            affected_count=len(operation.entry_ids) * len(operation.tag_ids),
            message="Removed tags from entries"
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to bulk remove tags: {str(e)}"
        )