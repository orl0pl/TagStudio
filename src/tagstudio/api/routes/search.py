# Copyright (C) 2024 Travis Abendshien (CyanVoxel).
# Licensed under the GPL-3.0 License.
# Created for TagStudio: https://github.com/CyanVoxel/TagStudio

"""Search API routes."""

from fastapi import APIRouter, HTTPException, status

from tagstudio.api.models import SearchRequest, SearchResponse, TagSearchRequest, TagSearchResponse
from tagstudio.api.serializers import serialize_entry, serialize_tag
from tagstudio.core.library.alchemy.library import Library
from tagstudio.core.enums import BrowsingState, SortingModeEnum

router = APIRouter()


def get_library() -> Library:
    """Get the global library instance."""
    from tagstudio.api.main import library_instance
    return library_instance


@router.post("/search/entries", response_model=SearchResponse)
async def search_entries(request: SearchRequest):
    """Search entries using TagStudio's query language."""
    lib = get_library()
    
    if not lib.engine:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No library is currently open"
        )
    
    try:
        # Create browsing state for search
        browsing_state = BrowsingState(
            query=request.query or "",
            page_index=request.page,
            show_hidden_entries=request.show_hidden_entries,
            sorting_mode=SortingModeEnum.DATE_ADDED,
            ascending=request.sort_order == "asc",
            random_seed=42  # Default seed for consistent results
        )
        
        # Perform search
        search_result = lib.search_library(browsing_state, request.page_size)
        
        # Get the actual entry objects for the search results
        if search_result.ids:
            entries = list(lib.get_entries_full(search_result.ids))
        else:
            entries = []
        
        # Serialize entries
        entries_data = [serialize_entry(entry) for entry in entries]
        
        return SearchResponse(
            entries=entries_data,
            total_count=search_result.total_count,
            page=request.page,
            page_size=request.page_size,
            has_next=(request.page + 1) * request.page_size < search_result.total_count,
            has_previous=request.page > 0
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to search entries: {str(e)}"
        )


@router.get("/search/entries")
async def search_entries_get(
    query: str = "",
    page: int = 0,
    page_size: int = 50,
    sort_by: str = "date_added",
    sort_order: str = "asc",
    show_hidden: bool = False
):
    """Search entries using GET parameters."""
    # Convert to SearchRequest format
    request = SearchRequest(
        query=query,
        page=page,
        page_size=page_size,
        sort_by=sort_by,
        sort_order=sort_order,
        show_hidden_entries=show_hidden
    )
    
    return await search_entries(request)


@router.post("/search/tags", response_model=TagSearchResponse)
async def search_tags_endpoint(request: TagSearchRequest):
    """Search tags by name."""
    lib = get_library()
    
    if not lib.engine:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No library is currently open"
        )
    
    try:
        # Use the library's search_tags method
        tag_sets = lib.search_tags(request.name, request.limit)
        
        direct_tags_data = [serialize_tag(tag) for tag in tag_sets[0]]
        ancestor_tags_data = [serialize_tag(tag) for tag in tag_sets[1]]
        
        return TagSearchResponse(
            direct_tags=direct_tags_data,
            ancestor_tags=ancestor_tags_data,
            total_count=len(direct_tags_data) + len(ancestor_tags_data)
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to search tags: {str(e)}"
        )


@router.get("/search/tags")
async def search_tags_get(
    name: str = "",
    limit: int = 100
):
    """Search tags by name using GET parameters."""
    request = TagSearchRequest(name=name, limit=limit)
    return await search_tags_endpoint(request)


@router.get("/search/suggestions/{query}")
async def get_search_suggestions(query: str, limit: int = 10):
    """Get search suggestions for a query."""
    lib = get_library()
    
    if not lib.engine:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No library is currently open"
        )
    
    try:
        # Get tag suggestions
        tag_sets = lib.search_tags(query, limit)
        all_tags = list(tag_sets[0]) + list(tag_sets[1])
        
        suggestions = []
        for tag in all_tags[:limit]:
            suggestions.append({
                "type": "tag",
                "id": tag.id,
                "name": tag.name,
                "shorthand": tag.shorthand
            })
        
        return {
            "success": True,
            "suggestions": suggestions,
            "query": query
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get suggestions: {str(e)}"
        )


@router.get("/search/stats")
async def get_search_statistics():
    """Get search-related statistics."""
    lib = get_library()
    
    if not lib.engine:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No library is currently open"
        )
    
    try:
        stats = {
            "total_entries": lib.entries_count,
            "total_tags": len(lib.tags),
            "total_namespaces": len(lib.namespaces),
            "field_types": list(lib.field_types.keys())
        }
        
        return {
            "success": True,
            "statistics": stats
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get statistics: {str(e)}"
        )