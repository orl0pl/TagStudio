# Copyright (C) 2024 Travis Abendshien (CyanVoxel).
# Licensed under the GPL-3.0 License.
# Created for TagStudio: https://github.com/CyanVoxel/TagStudio

"""Pydantic models for TagStudio REST API serialization/deserialization."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any, List, Optional, Set, Union
from uuid import UUID

from pydantic import BaseModel, Field, validator


# Base models
class BaseResponse(BaseModel):
    """Base response model with common fields."""
    success: bool = True
    message: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.now)


class ErrorResponse(BaseResponse):
    """Error response model."""
    success: bool = False
    error_code: Optional[str] = None
    details: Optional[dict[str, Any]] = None


# Library models
class LibraryOpenRequest(BaseModel):
    """Request model for opening a library."""
    library_dir: Path
    storage_path: Optional[Path] = None


class LibraryStatusResponse(BaseResponse):
    """Response model for library status."""
    library_open: bool
    library_path: Optional[Path] = None
    message: Optional[str] = None
    json_migration_required: bool = False


# Entry models
class EntryBase(BaseModel):
    """Base entry model."""
    path: Path
    filename: Optional[str] = None
    date_added: Optional[datetime] = None


class EntryCreate(EntryBase):
    """Model for creating entries."""
    fields: Optional[List[dict[str, Any]]] = []
    tag_ids: Optional[List[int]] = []


class EntryUpdate(BaseModel):
    """Model for updating entries."""
    path: Optional[Path] = None
    filename: Optional[str] = None
    fields: Optional[List[dict[str, Any]]] = None
    tag_ids: Optional[List[int]] = None


class EntryResponse(BaseResponse):
    """Response model for single entry."""
    entry: Optional[dict[str, Any]] = None


class EntryListResponse(BaseResponse):
    """Response model for entry lists."""
    entries: List[dict[str, Any]]
    total_count: int
    page: int
    page_size: int
    has_next: bool
    has_previous: bool


# Field models
class FieldCreate(BaseModel):
    """Model for creating fields."""
    field_id: Union[str, int]
    value: Union[str, datetime]


class FieldResponse(BaseResponse):
    """Response model for field operations."""
    field: Optional[dict[str, Any]] = None


# Tag models
class TagBase(BaseModel):
    """Base tag model."""
    name: str
    shorthand: Optional[str] = None
    color_namespace: Optional[str] = None
    color_slug: Optional[str] = None
    is_hidden: bool = False


class TagCreate(TagBase):
    """Model for creating tags."""
    parent_ids: Optional[List[int]] = []
    alias_names: Optional[List[str]] = []
    alias_ids: Optional[List[int]] = []


class TagUpdate(BaseModel):
    """Model for updating tags."""
    name: Optional[str] = None
    shorthand: Optional[str] = None
    color_namespace: Optional[str] = None
    color_slug: Optional[str] = None
    is_hidden: Optional[bool] = None
    parent_ids: Optional[List[int]] = None
    alias_names: Optional[List[str]] = None
    alias_ids: Optional[List[int]] = None


class TagResponse(BaseResponse):
    """Response model for single tag."""
    tag: Optional[dict[str, Any]] = None


class TagListResponse(BaseResponse):
    """Response model for tag lists."""
    tags: List[dict[str, Any]]
    total_count: int


# Tag relationship models
class TagAliasCreate(BaseModel):
    """Model for creating tag aliases."""
    name: str


class TagAliasResponse(BaseResponse):
    """Response model for tag alias operations."""
    alias: Optional[dict[str, Any]] = None


class TagParentCreate(BaseModel):
    """Model for creating tag parent relationships."""
    parent_id: int


class TagParentResponse(BaseResponse):
    """Response model for tag parent operations."""
    parent: Optional[dict[str, Any]] = None


# Color models
class ColorGroupBase(BaseModel):
    """Base color group model."""
    namespace: str
    slug: str
    name: str
    primary: str
    secondary: str
    color_border: bool = False


class ColorGroupCreate(ColorGroupBase):
    """Model for creating color groups."""
    pass


class ColorGroupResponse(BaseResponse):
    """Response model for color group operations."""
    color_group: Optional[dict[str, Any]] = None


class ColorGroupListResponse(BaseResponse):
    """Response model for color group lists."""
    color_groups: List[dict[str, Any]]
    total_count: int


# Namespace models
class NamespaceBase(BaseModel):
    """Base namespace model."""
    namespace: str
    name: str


class NamespaceCreate(NamespaceBase):
    """Model for creating namespaces."""
    pass


class NamespaceResponse(BaseResponse):
    """Response model for namespace operations."""
    namespace: Optional[dict[str, Any]] = None


class NamespaceListResponse(BaseResponse):
    """Response model for namespace lists."""
    namespaces: List[dict[str, Any]]
    total_count: int


# Search models
class SearchRequest(BaseModel):
    """Model for search requests."""
    query: Optional[str] = ""
    page: int = 0
    page_size: int = 50
    sort_by: Optional[str] = None
    sort_order: str = "asc"  # "asc" or "desc"
    show_hidden_entries: bool = False


class SearchResponse(BaseResponse):
    """Response model for search results."""
    entries: List[dict[str, Any]]
    total_count: int
    page: int
    page_size: int
    has_next: bool
    has_previous: bool


class TagSearchRequest(BaseModel):
    """Model for tag search requests."""
    name: Optional[str] = None
    limit: int = 100


class TagSearchResponse(BaseResponse):
    """Response model for tag search results."""
    direct_tags: List[dict[str, Any]]
    ancestor_tags: List[dict[str, Any]]
    total_count: int


# Bulk operation models
class BulkTagOperation(BaseModel):
    """Model for bulk tag operations."""
    entry_ids: List[int]
    tag_ids: List[int]


class BulkOperationResponse(BaseResponse):
    """Response model for bulk operations."""
    affected_count: int = 0
    errors: Optional[List[str]] = None


# Health and status models
class HealthResponse(BaseResponse):
    """Response model for health checks."""
    status: str = "healthy"
    library_open: bool = False
    version: str = "1.0.0"