# Copyright (C) 2024 Travis Abendshien (CyanVoxel).
# Licensed under the GPL-3.0 License.
# Created for TagStudio: https://github.com/CyanVoxel/TagStudio

"""Color group management API routes."""

from typing import List, Optional

from fastapi import APIRouter, HTTPException, Query, status

from tagstudio.api.models import (
    ColorGroupCreate, ColorGroupResponse, ColorGroupListResponse
)
from tagstudio.api.serializers import serialize_color_group
from tagstudio.core.library.alchemy.library import Library
from tagstudio.core.library.alchemy.models import TagColorGroup

router = APIRouter()


def get_library() -> Library:
    """Get the global library instance."""
    from tagstudio.api.main import library_instance
    return library_instance


@router.get("/colors", response_model=ColorGroupListResponse)
async def list_color_groups(
    namespace: Optional[str] = Query(None, description="Filter by namespace"),
    page: int = Query(0, ge=0, description="Page number"),
    page_size: int = Query(50, ge=1, le=1000, description="Items per page")
):
    """List color groups with optional namespace filtering and pagination."""
    lib = get_library()
    
    if not lib.engine:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No library is currently open"
        )
    
    try:
        # Get all color groups
        color_groups_dict = lib.tag_color_groups
        
        # Filter by namespace if provided
        if namespace:
            if namespace in color_groups_dict:
                filtered_groups = color_groups_dict[namespace]
            else:
                filtered_groups = []
        else:
            # Flatten all color groups from all namespaces
            filtered_groups = []
            for groups in color_groups_dict.values():
                filtered_groups.extend(groups)
        
        total_count = len(filtered_groups)
        
        # Apply pagination
        start_idx = page * page_size
        end_idx = start_idx + page_size
        page_groups = filtered_groups[start_idx:end_idx]
        
        # Serialize color groups
        groups_data = [serialize_color_group(group) for group in page_groups]
        
        return ColorGroupListResponse(
            color_groups=groups_data,
            total_count=total_count
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list color groups: {str(e)}"
        )


@router.get("/colors/namespaces")
async def get_color_namespaces():
    """Get all color namespaces."""
    lib = get_library()
    
    if not lib.engine:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No library is currently open"
        )
    
    try:
        # Get all color groups
        color_groups_dict = lib.tag_color_groups
        
        namespaces = []
        for namespace, groups in color_groups_dict.items():
            namespace_info = {
                "namespace": namespace,
                "color_count": len(groups),
                "colors": [serialize_color_group(group) for group in groups]
            }
            namespaces.append(namespace_info)
        
        return {
            "success": True,
            "namespaces": namespaces,
            "total_count": len(namespaces)
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get color namespaces: {str(e)}"
        )


@router.get("/colors/{namespace}/{slug}", response_model=ColorGroupResponse)
async def get_color_group(namespace: str, slug: str):
    """Get a specific color group by namespace and slug."""
    lib = get_library()
    
    if not lib.engine:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No library is currently open"
        )
    
    try:
        color_group = lib.get_tag_color(slug, namespace)
        if not color_group:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Color group '{slug}' in namespace '{namespace}' not found"
            )
        
        return ColorGroupResponse(color_group=serialize_color_group(color_group))
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get color group: {str(e)}"
        )


@router.post("/colors", response_model=ColorGroupResponse)
async def create_color_group(color_group: ColorGroupCreate):
    """Create a new color group."""
    lib = get_library()
    
    if not lib.engine:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No library is currently open"
        )
    
    try:
        # Check if color group already exists
        existing_group = lib.get_tag_color(color_group.slug, color_group.namespace)
        if existing_group:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Color group '{color_group.slug}' in namespace '{color_group.namespace}' already exists"
            )
        
        # Create the color group
        from tagstudio.core.library.alchemy.models import TagColorGroup
        
        new_color_group = TagColorGroup(
            namespace=color_group.namespace,
            slug=color_group.slug,
            name=color_group.name,
            primary=color_group.primary,
            secondary=color_group.secondary,
            color_border=color_group.color_border
        )
        
        # Add color group to library
        created_group = lib.add_color(new_color_group)
        
        if not created_group:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create color group"
            )
        
        return ColorGroupResponse(color_group=serialize_color_group(created_group), message="Color group created successfully")
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create color group: {str(e)}"
        )


@router.put("/colors/{namespace}/{slug}", response_model=ColorGroupResponse)
async def update_color_group(
    namespace: str, 
    slug: str, 
    color_group: ColorGroupCreate
):
    """Update an existing color group."""
    lib = get_library()
    
    if not lib.engine:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No library is currently open"
        )
    
    try:
        # Check if color group exists
        existing_group = lib.get_tag_color(slug, namespace)
        if not existing_group:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Color group '{slug}' in namespace '{namespace}' not found"
            )
        
        # Update the color group
        from tagstudio.core.library.alchemy.models import TagColorGroup
        
        updated_color_group = TagColorGroup(
            namespace=color_group.namespace,
            slug=color_group.slug,
            name=color_group.name,
            primary=color_group.primary,
            secondary=color_group.secondary,
            color_border=color_group.color_border
        )
        
        # Update color group in library
        lib.update_color(existing_group, updated_color_group)
        
        # Return updated color group
        updated_group = lib.get_tag_color(color_group.slug, color_group.namespace)
        return ColorGroupResponse(color_group=serialize_color_group(updated_group), message="Color group updated successfully")
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update color group: {str(e)}"
        )


@router.delete("/colors/{namespace}/{slug}")
async def delete_color_group(namespace: str, slug: str):
    """Delete a color group."""
    lib = get_library()
    
    if not lib.engine:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No library is currently open"
        )
    
    try:
        # Check if color group exists
        existing_group = lib.get_tag_color(slug, namespace)
        if not existing_group:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Color group '{slug}' in namespace '{namespace}' not found"
            )
        
        # Remove color group
        lib.delete_color(existing_group)
        
        return {"success": True, "message": f"Color group '{slug}' in namespace '{namespace}' deleted successfully"}
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete color group: {str(e)}"
        )