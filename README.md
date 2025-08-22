# nickyspatial_api

Backend API for the [nickyspatial](https://github.com/kshitijrajsharma/nickyspatial) project, a remote sensing analysis tool. This API leverages FastAPI to provide a set of endpoints for geospatial processing, including raster segmentation, classification, and layer management.

## Getting Started

These instructions will get a copy of the project up and running on your local machine for development and testing purposes.

### Installation

Install uv

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Sync dependencies

```bash
uv sync
```

Start the API

```bash
uv run fastapi dev
```

Or using Docker

Build the Docker image:

```bash
docker build -t nickyspatial-api .
```

Run the container:

```bash
docker run -d --name nickyspatial-container -p 8000:8000 nickyspatial-api
```

The API will now be running at <http://localhost:8000>.

Once the container is running, you can access the interactive API documentation (provided by Swagger UI) by navigating to <http://localhost:8000/docs> in your web browser. This page allows you to view all available endpoints and test them directly.

## Project Structure

```graphql
.
├── Dockerfile
│   main.py                         # Entry point for the FastAPI application
└── app/
    ├── __init__.py
    ├── services/
    │   ├── nickyspatial_service.py # Handles core logic for the NickySpatial API
    │   └── session_manager.py      # Manages user sessions
    └── routers/
        ├── __init__.py
        ├── segmentation.py         # Handles segmentation-related endpoints
        ├── classification.py       # Handles classification-related endpoints
        └── layers.py               # Handles layer management endpoints
```
