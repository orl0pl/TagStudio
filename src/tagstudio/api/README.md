# TagStudio REST API Server

A comprehensive REST API server for TagStudio, providing programmatic access to TagStudio's file metadata management functionality.

## Features

- **Complete API Coverage**: Access all major TagStudio functionality via REST endpoints
- **FastAPI Framework**: Modern, fast, and fully documented API with automatic OpenAPI/Swagger docs
- **Type Safety**: Full Pydantic model validation for requests and responses
- **Async Support**: Full async/await support for concurrent operations
- **Error Handling**: Comprehensive error handling with proper HTTP status codes
- **No App Modification**: Uses only TagStudio core APIs without modifying the main application

## API Endpoints

### Library Management
- `POST /api/v1/libraries/open` - Open a library
- `POST /api/v1/libraries/create` - Create new library  
- `GET /api/v1/libraries/status` - Get library status
- `POST /api/v1/libraries/close` - Close library
- `GET /api/v1/libraries/backup` - Create library backup

### Entry Operations
- `GET /api/v1/entries` - List/search entries with pagination
- `GET /api/v1/entries/{entry_id}` - Get specific entry
- `POST /api/v1/entries` - Create new entry
- `PUT /api/v1/entries/{entry_id}` - Update entry
- `DELETE /api/v1/entries/{entry_id}` - Delete entry
- `POST /api/v1/entries/{entry_id}/fields` - Add field to entry
- `POST /api/v1/entries/bulk/add-tags` - Bulk add tags to entries
- `POST /api/v1/entries/bulk/remove-tags` - Bulk remove tags from entries

### Tag Management
- `GET /api/v1/tags` - List/search tags
- `GET /api/v1/tags/{tag_id}` - Get specific tag
- `GET /api/v1/tags/by-name/{tag_name}` - Get tag by name
- `POST /api/v1/tags` - Create new tag
- `PUT /api/v1/tags/{tag_id}` - Update tag
- `DELETE /api/v1/tags/{tag_id}` - Delete tag
- `POST /api/v1/tags/{tag_id}/aliases` - Add tag alias
- `POST /api/v1/tags/{tag_id}/parents` - Add parent relationship
- `GET /api/v1/tags/{tag_id}/hierarchy` - Get tag hierarchy
- `POST /api/v1/tags/search` - Search tags

### Search
- `POST /api/v1/search/entries` - Search entries using TagStudio query language
- `GET /api/v1/search/entries` - Search entries (GET parameters)
- `POST /api/v1/search/tags` - Search tags by name
- `GET /api/v1/search/tags` - Search tags (GET parameters)
- `GET /api/v1/search/suggestions/{query}` - Get search suggestions
- `GET /api/v1/search/stats` - Get search statistics

### Color Management
- `GET /api/v1/colors` - List color groups
- `GET /api/v1/colors/namespaces` - Get all color namespaces
- `GET /api/v1/colors/{namespace}/{slug}` - Get specific color group
- `POST /api/v1/colors` - Create color group
- `PUT /api/v1/colors/{namespace}/{slug}` - Update color group
- `DELETE /api/v1/colors/{namespace}/{slug}` - Delete color group

### Namespace Management
- `GET /api/v1/namespaces` - List namespaces
- `GET /api/v1/namespaces/{namespace}` - Get specific namespace
- `POST /api/v1/namespaces` - Create namespace
- `PUT /api/v1/namespaces/{namespace}` - Update namespace
- `DELETE /api/v1/namespaces/{namespace}` - Delete namespace
- `GET /api/v1/namespaces/{namespace}/colors` - Get namespace colors

## Installation

1. Ensure you have the TagStudio project dependencies installed
2. Install additional API dependencies:
   ```bash
   pip install fastapi uvicorn httpx
   ```

## Usage

### Starting the Server

```bash
# Start the API server
python -m tagstudio.api.main

# Or run directly
python src/tagstudio/api/main.py
```

The server will start on `http://127.0.0.1:8000` by default.

### Interactive Documentation

Once the server is running, visit:
- **Swagger UI**: http://127.0.0.1:8000/docs
- **ReDoc**: http://127.0.0.1:8000/redoc
- **OpenAPI JSON**: http://127.0.0.1:8000/openapi.json

### Example API Usage

#### 1. Health Check
```bash
curl http://127.0.0.1:8000/health
```

#### 2. Open a Library
```bash
curl -X POST "http://127.0.0.1:8000/api/v1/libraries/open" \
     -H "Content-Type: application/json" \
     -d '{"library_dir": "/path/to/your/library"}'
```

#### 3. Get All Tags
```bash
curl "http://127.0.0.1:8000/api/v1/tags"
```

#### 4. Search Entries
```bash
curl -X POST "http://127.0.0.1:8000/api/v1/search/entries" \
     -H "Content-Type: application/json" \
     -d '{"query": "", "page": 0, "page_size": 50}'
```

#### 5. Create a Tag
```bash
curl -X POST "http://127.0.0.1:8000/api/v1/tags" \
     -H "Content-Type: application/json" \
     -d '{"name": "example tag", "shorthand": "ex"}'
```

#### 6. Create an Entry
```bash
curl -X POST "http://127.0.0.1:8000/api/v1/entries" \
     -H "Content-Type: application/json" \
     -d '{"path": "/path/to/file.jpg", "tag_ids": [1, 2]}'
```

## Testing

A comprehensive test script is provided to verify the API functionality:

```bash
# Run API tests
python tests/test_api.py

# Get usage instructions
python tests/test_api.py --help
```

## API Response Format

All API responses follow a consistent format:

### Success Response
```json
{
  "success": true,
  "message": "Operation completed successfully",
  "timestamp": "2024-01-01T12:00:00Z",
  "data": { ... }  // Response-specific data
}
```

### Error Response
```json
{
  "success": false,
  "message": "Error description",
  "timestamp": "2024-01-01T12:00:00Z",
  "error_code": "ERROR_CODE",
  "details": { ... }  // Additional error details
}
```

### Pagination
List endpoints return paginated results:
```json
{
  "success": true,
  "items": [ ... ],
  "pagination": {
    "page": 0,
    "page_size": 50,
    "total_count": 100,
    "total_pages": 2,
    "has_next": true,
    "has_previous": false
  }
}
```

## Error Handling

The API provides comprehensive error handling:

- **400 Bad Request**: Invalid request data or missing required fields
- **404 Not Found**: Requested resource doesn't exist
- **500 Internal Server Error**: Server-side errors

All errors include descriptive messages and appropriate HTTP status codes.

## Architecture

The API is built with the following structure:

```
src/tagstudio/api/
├── main.py              # FastAPI application and configuration
├── models.py            # Pydantic request/response models
├── serializers.py       # TagStudio object serialization utilities
├── exceptions.py        # Custom exception classes
└── routes/              # API route modules
    ├── __init__.py
    ├── library.py       # Library management endpoints
    ├── entries.py       # Entry CRUD endpoints
    ├── tags.py          # Tag management endpoints
    ├── search.py        # Search endpoints
    ├── colors.py        # Color management endpoints
    └── namespaces.py    # Namespace management endpoints
```

## Development

### Adding New Endpoints

1. Create route functions in the appropriate module under `routes/`
2. Add Pydantic models to `models.py` if needed
3. Update serialization functions in `serializers.py` if needed
4. Import and include the router in `main.py`

### Testing

Add new tests to `tests/test_api.py` following the existing pattern.

## License

This API server is part of the TagStudio project and follows the same GPL-3.0 License.

## Support

For issues and questions:
1. Check the interactive API documentation at `/docs`
2. Review the test script for usage examples
3. Examine the TagStudio core API documentation