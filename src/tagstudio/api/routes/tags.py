# Copyright (C) 2024 Travis Abendshien (CyanVoxel).
# Licensed under the GPL-3.0 License.
# Created for TagStudio: https://github.com/CyanVoxel/TagStudio

"""Tag management API routes."""

from typing import List, Optional

from fastapi import APIRouter, HTTPException, Query, status

from tagstudio.api.models import (
    TagCreate, TagResponse, TagListResponse, TagUpdate,
    TagAliasCreate, TagAliasResponse, TagParentCreate, TagParentResponse,
    BulkOperationResponse, BulkTagOperation
)
from tagstudio.api.serializers import serialize_tag, serialize_tag_alias
from tagstudio.core.library.alchemy.library import Library
from tagstudio.core.library.alchemy.models import Tag

router = APIRouter()


def get_library() -> Library:
    """Get the global library instance."""
    from tagstudio.api.main import library_instance
    return library_instance


@router.get("/tags", response_model=TagListResponse)
async def list_tags(
    page: int = Query(0, ge=0, description="Page number"),
    page_size: int = Query(50, ge=1, le=1000, description="Items per page"),
    search: Optional[str] = Query(None, description="Search tags by name"),
    include_hidden: bool = Query(False, description="Include hidden tags")
):
    """List tags with optional search and pagination."""
    lib = get_library()
    
    if not lib.engine:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No library is currently open"
        )
    
    try:
        # Get all tags
        all_tags = lib.tags
        
        # Filter by search if provided
        if search:
            search_lower = search.lower()
            all_tags = [
                tag for tag in all_tags 
                if search_lower in tag.name.lower() or 
                   (tag.shorthand and search_lower in tag.shorthand.lower())
            ]
        
        # Filter hidden tags if not requested
        if not include_hidden:
            all_tags = [tag for tag in all_tags if not tag.is_hidden]
        
        total_count = len(all_tags)
        
        # Apply pagination
        start_idx = page * page_size
        end_idx = start_idx + page_size
        page_tags = all_tags[start_idx:end_idx]
        
        # Serialize tags
        tags_data = [serialize_tag(tag) for tag in page_tags]
        
        return TagListResponse(
            tags=tags_data,
            total_count=total_count
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list tags: {str(e)}"
        )


@router.get("/tags/{tag_id}", response_model=TagResponse)
async def get_tag(tag_id: int):
    """Get a specific tag by ID."""
    lib = get_library()
    
    if not lib.engine:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No library is currently open"
        )
    
    try:
        tag = lib.get_tag(tag_id)
        if not tag:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Tag with ID {tag_id} not found"
            )
        
        return TagResponse(tag=serialize_tag(tag))
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get tag: {str(e)}"
        )


@router.get("/tags/by-name/{tag_name}", response_model=TagResponse)
async def get_tag_by_name(tag_name: str):
    """Get a specific tag by name."""
    lib = get_library()
    
    if not lib.engine:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No library is currently open"
        )
    
    try:
        tag = lib.get_tag_by_name(tag_name)
        if not tag:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Tag with name '{tag_name}' not found"
            )
        
        return TagResponse(tag=serialize_tag(tag))
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get tag: {str(e)}"
        )


@router.post("/tags", response_model=TagResponse)
async def create_tag(tag: TagCreate):
    """Create a new tag."""
    lib = get_library()
    
    if not lib.engine:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No library is currently open"
        )
    
    try:
        # Check if tag with same name already exists
        existing_tag = lib.get_tag_by_name(tag.name)
        if existing_tag:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Tag with name '{tag.name}' already exists"
            )
        
        # Create the tag
        from tagstudio.core.library.alchemy.models import Tag
        
        new_tag = Tag(
            name=tag.name,
            shorthand=tag.shorthand,
            color_namespace=tag.color_namespace,
            color_slug=tag.color_slug,
            is_hidden=tag.is_hidden
        )
        
        # Add tag to library
        created_tag = lib.add_tag(
            new_tag, 
            parent_ids=tag.parent_ids,
            alias_names=tag.alias_names,
            alias_ids=tag.alias_ids
        )
        
        if not created_tag:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create tag"
            )
        
        return TagResponse(tag=serialize_tag(created_tag), message="Tag created successfully")
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create tag: {str(e)}"
        )


@router.put("/tags/{tag_id}", response_model=TagResponse)
async def update_tag(tag_id: int, update_data: TagUpdate):
    """Update an existing tag."""
    lib = get_library()
    
    if not lib.engine:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No library is currently open"
        )
    
    try:
        # Check if tag exists
        existing_tag = lib.get_tag(tag_id)
        if not existing_tag:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Tag with ID {tag_id} not found"
            )
        
        # Update tag properties
        if update_data.name:
            existing_tag.name = update_data.name
        if update_data.shorthand is not None:
            existing_tag.shorthand = update_data.shorthand
        if update_data.color_namespace is not None:
            existing_tag.color_namespace = update_data.color_namespace
        if update_data.color_slug is not None:
            existing_tag.color_slug = update_data.color_slug
        if update_data.is_hidden is not None:
            existing_tag.is_hidden = update_data.is_hidden
        
        # Update tag in library
        lib.update_tag(
            existing_tag,
            parent_ids=update_data.parent_ids,
            alias_names=update_data.alias_names,
            alias_ids=update_data.alias_ids
        )
        
        # Return updated tag
        updated_tag = lib.get_tag(tag_id)
        return TagResponse(tag=serialize_tag(updated_tag), message="Tag updated successfully")
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update tag: {str(e)}"
        )


@router.delete("/tags/{tag_id}")
async def delete_tag(tag_id: int):
    """Delete a tag."""
    lib = get_library()
    
    if not lib.engine:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No library is currently open"
        )
    
    try:
        # Check if tag exists
        existing_tag = lib.get_tag(tag_id)
        if not existing_tag:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Tag with ID {tag_id} not found"
            )
        
        # Remove tag
        lib.remove_tag(tag_id)
        
        return {"success": True, "message": f"Tag {tag_id} deleted successfully"}
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete tag: {str(e)}"
        )


@router.post("/tags/{tag_id}/aliases", response_model=TagAliasResponse)
async def add_tag_alias(tag_id: int, alias: TagAliasCreate):
    """Add an alias to a tag."""
    lib = get_library()
    
    if not lib.engine:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No library is currently open"
        )
    
    try:
        # Check if tag exists
        existing_tag = lib.get_tag(tag_id)
        if not existing_tag:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Tag with ID {tag_id} not found"
            )
        
        # Add alias
        success = lib.add_alias(alias.name, tag_id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to add alias to tag"
            )
        
        # Get the alias
        # Note: This is a simplified approach - in a real implementation,
        # we'd need to retrieve the specific alias that was just created
        return TagAliasResponse(message="Alias added successfully")
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to add alias: {str(e)}"
        )


@router.post("/tags/{tag_id}/parents", response_model=TagParentResponse)
async def add_tag_parent(tag_id: int, parent: TagParentCreate):
    """Add a parent tag relationship."""
    lib = get_library()
    
    if not lib.engine:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No library is currently open"
        )
    
    try:
        # Check if both tags exist
        child_tag = lib.get_tag(tag_id)
        if not child_tag:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Child tag with ID {tag_id} not found"
            )
        
        parent_tag = lib.get_tag(parent.parent_id)
        if not parent_tag:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Parent tag with ID {parent.parent_id} not found"
            )
        
        # Add parent relationship
        success = lib.add_parent_tag(parent.parent_id, tag_id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to add parent tag relationship"
            )
        
        return TagParentResponse(message="Parent tag relationship added successfully")
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to add parent tag: {str(e)}"
        )


@router.get("/tags/{tag_id}/hierarchy")
async def get_tag_hierarchy(tag_id: int):
    """Get tag hierarchy including all ancestors."""
    lib = get_library()
    
    if not lib.engine:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No library is currently open"
        )
    
    try:
        # Get tag hierarchy
        tag_hierarchy = lib.get_tag_hierarchy([tag_id])
        
        # Serialize all tags in hierarchy
        hierarchy_data = {}
        for tag_id, tag in tag_hierarchy.items():
            hierarchy_data[tag_id] = serialize_tag(tag)
        
        return {
            "success": True,
            "hierarchy": hierarchy_data,
            "root_tag": serialize_tag(tag_hierarchy[tag_id])
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get tag hierarchy: {str(e)}"
        )


@router.post("/tags/search")
async def search_tags(request: dict):
    """Search tags by name."""
    lib = get_library()
    
    if not lib.engine:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No library is currently open"
        )
    
    try:
        name = request.get("name")
        limit = request.get("limit", 100)
        
        # Use the library's search_tags method
        tag_sets = lib.search_tags(name, limit)
        
        direct_tags_data = [serialize_tag(tag) for tag in tag_sets[0]]
        ancestor_tags_data = [serialize_tag(tag) for tag in tag_sets[1]]
        
        return {
            "success": True,
            "direct_tags": direct_tags_data,
            "ancestor_tags": ancestor_tags_data,
            "total_count": len(direct_tags_data) + len(ancestor_tags_data)
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to search tags: {str(e)}"
        )