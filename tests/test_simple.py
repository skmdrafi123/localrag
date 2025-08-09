import httpx
import pytest
import os

# Assuming the backend is running at this address
BACKEND_URL = "http://localhost:8000"
# When running inside docker-compose, it would be http://backend:8000
if os.getenv("DOCKER_ENV"):
    BACKEND_URL = "http://backend:8000"


@pytest.mark.asyncio
async def test_health_check():
    """Tests if the /health endpoint is reachable and returns a 200 OK."""
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{BACKEND_URL}/api/v1/health")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}


@pytest.mark.asyncio
async def test_ingest_sample_file():
    """Tests if the /ingest endpoint can process a simple text file."""
    sample_file_path = os.path.join(
        os.path.dirname(__file__), "..", "sample_docs", "sample.txt"
    )
    assert os.path.exists(sample_file_path), "Sample file not found."

    with open(sample_file_path, "rb") as f:
        files = {"file": ("sample.txt", f, "text/plain")}
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(f"{BACKEND_URL}/api/v1/ingest", files=files)

            assert response.status_code == 200
            response_json = response.json()
            assert response_json["message"] == "File ingested successfully."
            assert response_json["filename"] == "sample.txt"
