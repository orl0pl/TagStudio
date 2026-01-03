# Copyright (C) 2024 Travis Abendshien (CyanVoxel).
# Licensed under the GPL-3.0 License.
# Created for TagStudio: https://github.com/CyanVoxel/TagStudio

"""Main TagStudio REST API Server.

This module provides a FastAPI-based REST API server for TagStudio functionality.
"""

import logging
import sys
from contextlib import asynccontextmanager
from pathlib import Path

import structlog
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from tagstudio.api.routes import library, entries, tags, colors, namespaces, search
from tagstudio.core.library.alchemy.library import Library
from tagstudio.api.exceptions import TagStudioException

# Configure structlog
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger(__name__)

# Global library instance
library_instance = Library()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifespan."""
    # Startup
    logger.info("Starting TagStudio REST API Server")
    yield
    # Shutdown
    logger.info("Shutting down TagStudio REST API Server")
    if library_instance.engine:
        library_instance.close()


# Create FastAPI app
app = FastAPI(
    title="TagStudio REST API",
    description="REST API for TagStudio - a file metadata management system",
    version="1.0.0",
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers
app.include_router(library.router, prefix="/api/v1", tags=["Library Management"])
app.include_router(entries.router, prefix="/api/v1", tags=["Entries"])
app.include_router(tags.router, prefix="/api/v1", tags=["Tags"])
app.include_router(colors.router, prefix="/api/v1", tags=["Colors"])
app.include_router(namespaces.router, prefix="/api/v1", tags=["Namespaces"])
app.include_router(search.router, prefix="/api/v1", tags=["Search"])


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "name": "TagStudio REST API",
        "version": "1.0.0",
        "description": "REST API for TagStudio - a file metadata management system",
        "docs": "/docs",
        "openapi": "/openapi.json"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "library_open": library_instance.engine is not None}


@app.exception_handler(TagStudioException)
async def tagstudio_exception_handler(request, exc: TagStudioException):
    """Handle TagStudio-specific exceptions."""
    logger.error("TagStudio exception occurred", error=str(exc))
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"detail": str(exc), "error_type": "TagStudioException"}
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc: Exception):
    """Handle general exceptions."""
    logger.error("Unhandled exception occurred", error=str(exc), exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Internal server error", "error_type": type(exc).__name__}
    )


def main():
    """Main entry point for the API server."""
    import uvicorn
    uvicorn.run(
        "tagstudio.api.main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
        log_config=None
    )


if __name__ == "__main__":
    main()