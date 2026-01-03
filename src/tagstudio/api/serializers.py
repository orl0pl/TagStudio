# Copyright (C) 2024 Travis Abendshien (CyanVoxel).
# Licensed under the GPL-3.0 License.
# Created for TagStudio: https://github.com/CyanVoxel/TagStudio

"""Serialization utilities for TagStudio REST API."""

from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

from tagstudio.core.library.alchemy.models import (
    Entry, Tag, TagAlias, TagColorGroup, Namespace, 
    TextField, DatetimeField
)
from tagstudio.core.library.alchemy.fields import FieldID


def serialize_entry(entry: Entry, include_joins: bool = True) -> Dict[str, Any]:
    """Serialize an Entry object to dictionary."""
    data = {
        "id": entry.id,
        "path": str(entry.path),
        "filename": entry.filename,
        "date_added": entry.date_added.isoformat() if entry.date_added else None,
    }
    
    if include_joins:
        # Serialize fields
        data["fields"] = []
        for field in entry.fields:
            if isinstance(field, TextField):
                data["fields"].append({
                    "id": field.id,
                    "type": field.type,
                    "type_key": field.type_key,
                    "value": field.value,
                    "position": field.position
                })
            elif isinstance(field, DatetimeField):
                data["fields"].append({
                    "id": field.id,
                    "type": field.type,
                    "type_key": field.type_key,
                    "value": field.value.isoformat() if field.value else None,
                    "position": field.position
                })
        
        # Serialize tags
        data["tags"] = []
        for tag in entry.tags:
            data["tags"].append(serialize_tag(tag, include_joins=False))
    
    return data


def serialize_tag(tag: Tag, include_joins: bool = True) -> Dict[str, Any]:
    """Serialize a Tag object to dictionary."""
    data = {
        "id": tag.id,
        "name": tag.name,
        "shorthand": tag.shorthand,
        "color_namespace": tag.color_namespace,
        "color_slug": tag.color_slug,
        "disambiguation_id": tag.disambiguation_id,
        "is_hidden": tag.is_hidden,
    }
    
    if include_joins:
        # Serialize aliases
        data["aliases"] = []
        for alias in tag.aliases:
            data["aliases"].append({
                "id": alias.id,
                "name": alias.name,
                "tag_id": alias.tag_id
            })
        
        # Serialize parent tags
        data["parent_tags"] = []
        for parent in tag.parent_tags:
            data["parent_tags"].append({
                "id": parent.id,
                "name": parent.name,
                "shorthand": parent.shorthand
            })
        
        # Serialize color
        if hasattr(tag, 'color') and tag.color:
            data["color"] = serialize_color_group(tag.color)
    
    return data


def serialize_tag_alias(alias: TagAlias) -> Dict[str, Any]:
    """Serialize a TagAlias object to dictionary."""
    return {
        "id": alias.id,
        "name": alias.name,
        "tag_id": alias.tag_id
    }


def serialize_color_group(color: TagColorGroup) -> Dict[str, Any]:
    """Serialize a TagColorGroup object to dictionary."""
    return {
        "id": color.id,
        "namespace": color.namespace,
        "slug": color.slug,
        "name": color.name,
        "primary": color.primary,
        "secondary": color.secondary,
        "color_border": color.color_border
    }


def serialize_namespace(namespace: Namespace) -> Dict[str, Any]:
    """Serialize a Namespace object to dictionary."""
    return {
        "id": namespace.id,
        "namespace": namespace.namespace,
        "name": namespace.name
    }


def serialize_field(field: Union[TextField, DatetimeField]) -> Dict[str, Any]:
    """Serialize a field object to dictionary."""
    data = {
        "id": field.id,
        "type": field.type,
        "type_key": field.type_key,
        "position": field.position
    }
    
    if isinstance(field, TextField):
        data["value"] = field.value
    elif isinstance(field, DatetimeField):
        data["value"] = field.value.isoformat() if field.value else None
    
    return data


def deserialize_field_data(field_data: Dict[str, Any], entry_id: int) -> Dict[str, Any]:
    """Deserialize field data for creating/updating fields."""
    return {
        "entry_id": entry_id,
        "field_id": field_data.get("field_id"),
        "value": field_data.get("value")
    }


def parse_field_id(field_id: Union[str, int]) -> str:
    """Parse field ID from string or integer to field name string."""
    if isinstance(field_id, int):
        # Convert integer field ID to FieldID enum name
        for field in FieldID:
            if field.value.id == field_id:
                return field.name
        raise ValueError(f"Invalid field ID: {field_id}")
    return field_id


def validate_library_path(path: Path) -> bool:
    """Validate that a library path exists and is accessible."""
    if not path.exists():
        return False
    if not path.is_dir():
        return False
    return True


def validate_file_path(path: Path) -> bool:
    """Validate that a file path is accessible."""
    if not path.exists():
        return False
    if not path.is_file():
        return False
    return True


def create_paginated_response(items: List[Any], page: int, page_size: int, total_count: int) -> Dict[str, Any]:
    """Create a paginated response dictionary."""
    total_pages = (total_count + page_size - 1) // page_size  # Ceiling division
    
    return {
        "items": items,
        "pagination": {
            "page": page,
            "page_size": page_size,
            "total_count": total_count,
            "total_pages": total_pages,
            "has_next": page < total_pages - 1,
            "has_previous": page > 0
        }
    }