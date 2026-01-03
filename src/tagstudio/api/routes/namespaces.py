# Copyright (C) 2024 Travis Abendshien (CyanVoxel).
# Licensed under the GPL-3.0 License.
# Created for TagStudio: https://github.com/CyanVoxel/TagStudio

"""Namespace management API routes."""

from typing import List, Optional

from fastapi import APIRouter, HTTPException, Query, status

from tagstudio.api.models import (
    NamespaceCreate, NamespaceResponse, NamespaceListResponse
)
from tagstudio.api.serializers import serialize_namespace, serialize_color_group
from tagstudio.core.library.alchemy.library import Library
from tagstudio.core.library.alchemy.models import Namespace

router = APIRouter()


def get_library() -> Library:
    """Get the global library instance."""
    from tagstudio.api.main import library_instance
    return library_instance


@router.get("/namespaces", response_model=NamespaceListResponse)
async def list_namespaces(
    page: int = Query(0, ge=0, description="Page number"),
    page_size: int = Query(50, ge=1, le=1000, description="Items per page"),
    search: Optional[str] = Query(None, description="Search namespaces by name")
):
    """List namespaces with optional search and pagination."""
    lib = get_library()
    
    if not lib.engine:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No library is currently open"
        )
    
    try:
        # Get all namespaces
        all_namespaces = lib.namespaces
        
        # Filter by search if provided
        if search:
            search_lower = search.lower()
            all_namespaces = [
                namespace for namespace in all_namespaces 
                if search_lower in namespace.name.lower() or 
                   search_lower in namespace.namespace.lower()
            ]
        
        total_count = len(all_namespaces)
        
        # Apply pagination
        start_idx = page * page_size
        end_idx = start_idx + page_size
        page_namespaces = all_namespaces[start_idx:end_idx]
        
        # Serialize namespaces
        namespaces_data = [serialize_namespace(namespace) for namespace in page_namespaces]
        
        return NamespaceListResponse(
            namespaces=namespaces_data,
            total_count=total_count
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list namespaces: {str(e)}"
        )


@router.get("/namespaces/{namespace}", response_model=NamespaceResponse)
async def get_namespace(namespace: str):
    """Get a specific namespace by slug."""
    lib = get_library()
    
    if not lib.engine:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No library is currently open"
        )
    
    try:
        namespace_obj = lib.get_namespace_name(namespace)
        if not namespace_obj:
            # If get_namespace_name returns empty string, namespace doesn't exist
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Namespace '{namespace}' not found"
            )
        
        # Get the actual namespace object
        all_namespaces = lib.namespaces
        namespace_model = None
        for ns in all_namespaces:
            if ns.namespace == namespace:
                namespace_model = ns
                break
        
        if not namespace_model:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Namespace '{namespace}' not found"
            )
        
        return NamespaceResponse(namespace=serialize_namespace(namespace_model))
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get namespace: {str(e)}"
        )


@router.post("/namespaces", response_model=NamespaceResponse)
async def create_namespace(namespace: NamespaceCreate):
    """Create a new namespace."""
    lib = get_library()
    
    if not lib.engine:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No library is currently open"
        )
    
    try:
        # Check if namespace already exists
        existing_namespace = lib.get_namespace_name(namespace.namespace)
        if existing_namespace:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Namespace '{namespace.namespace}' already exists"
            )
        
        # Create the namespace
        from tagstudio.core.library.alchemy.models import Namespace
        
        new_namespace = Namespace(
            namespace=namespace.namespace,
            name=namespace.name
        )
        
        # Add namespace to library
        success = lib.add_namespace(new_namespace)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create namespace"
            )
        
        # Get the created namespace
        created_namespace = None
        all_namespaces = lib.namespaces
        for ns in all_namespaces:
            if ns.namespace == namespace.namespace:
                created_namespace = ns
                break
        
        if not created_namespace:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Namespace was created but could not be retrieved"
            )
        
        return NamespaceResponse(namespace=serialize_namespace(created_namespace), message="Namespace created successfully")
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create namespace: {str(e)}"
        )


@router.put("/namespaces/{namespace}", response_model=NamespaceResponse)
async def update_namespace(namespace: str, namespace_update: NamespaceCreate):
    """Update an existing namespace."""
    lib = get_library()
    
    if not lib.engine:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No library is currently open"
        )
    
    try:
        # Check if namespace exists
        existing_namespace_name = lib.get_namespace_name(namespace)
        if not existing_namespace_name:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Namespace '{namespace}' not found"
            )
        
        # Note: The current TagStudio library doesn't seem to have an update_namespace method
        # This would require more complex logic to update the namespace name
        # For now, we'll just return the existing namespace
        
        all_namespaces = lib.namespaces
        namespace_model = None
        for ns in all_namespaces:
            if ns.namespace == namespace:
                namespace_model = ns
                break
        
        if namespace_model:
            return NamespaceResponse(namespace=serialize_namespace(namespace_model), message="Namespace update not implemented")
        else:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Namespace '{namespace}' not found"
            )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update namespace: {str(e)}"
        )


@router.delete("/namespaces/{namespace}")
async def delete_namespace(namespace: str):
    """Delete a namespace."""
    lib = get_library()
    
    if not lib.engine:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No library is currently open"
        )
    
    try:
        # Check if namespace exists
        existing_namespace_name = lib.get_namespace_name(namespace)
        if not existing_namespace_name:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Namespace '{namespace}' not found"
            )
        
        # Remove namespace
        lib.delete_namespace(namespace)
        
        return {"success": True, "message": f"Namespace '{namespace}' deleted successfully"}
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete namespace: {str(e)}"
        )


@router.get("/namespaces/{namespace}/colors")
async def get_namespace_colors(namespace: str):
    """Get all color groups in a specific namespace."""
    lib = get_library()
    
    if not lib.engine:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No library is currently open"
        )
    
    try:
        # Check if namespace exists
        existing_namespace_name = lib.get_namespace_name(namespace)
        if not existing_namespace_name:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Namespace '{namespace}' not found"
            )
        
        # Get color groups for this namespace
        color_groups_dict = lib.tag_color_groups
        
        if namespace in color_groups_dict:
            colors = [serialize_color_group(group) for group in color_groups_dict[namespace]]
        else:
            colors = []
        
        return {
            "success": True,
            "namespace": namespace,
            "colors": colors,
            "total_count": len(colors)
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get namespace colors: {str(e)}"
        )