"""
API endpoint tests.
"""

import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_root_endpoint():
    """Test root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "name" in data
    assert "version" in data
    assert data["status"] == "running"


def test_health_check():
    """Test health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data
    assert "timestamp" in data


def test_api_health_check():
    """Test API health check"""
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"


def test_create_screening():
    """Test creating a screening"""
    payload = {
        "job_description": "Senior Python Engineer with 5 years experience in FastAPI and PostgreSQL",
        "screening_name": "Test Screening"
    }
    
    response = client.post("/api/screenings", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert "screening_id" in data
    assert "job_requirements" in data
    assert data["status"] == "CREATED"


def test_list_screenings():
    """Test listing screenings"""
    response = client.get("/api/screenings")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
