# Copyright (C) 2024 Travis Abendshien (CyanVoxel).
# Licensed under the GPL-3.0 License.
# Created for TagStudio: https://github.com/CyanVoxel/TagStudio

"""TagStudio REST API exceptions."""


class TagStudioException(Exception):
    """Base exception for TagStudio API errors."""
    pass


class LibraryNotOpenException(TagStudioException):
    """Raised when trying to perform operations on a closed library."""
    pass


class LibraryOpenException(TagStudioException):
    """Raised when trying to open an already open library."""
    pass


class ValidationException(TagStudioException):
    """Raised when request validation fails."""
    pass