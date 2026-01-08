"""Tests for endpoint enrollment API."""

import pytest


def test_enroll_new_endpoint(client, sample_endpoint_data):
    """Test enrolling a new endpoint."""
    response = client.post("/enroll", json=sample_endpoint_data)

    assert response.status_code == 200
    data = response.json()

    assert data["success"] is True
    assert data["endpoint_id"] == sample_endpoint_data["endpoint_id"]
    assert "enrolled successfully" in data["message"]


def test_enroll_existing_endpoint(client, sample_endpoint_data):
    """Test re-enrolling an existing endpoint."""
    # First enrollment
    client.post("/enroll", json=sample_endpoint_data)

    # Re-enrollment with updated data
    updated_data = sample_endpoint_data.copy()
    updated_data["hostname"] = "updated-hostname"

    response = client.post("/enroll", json=updated_data)

    assert response.status_code == 200
    data = response.json()

    assert data["success"] is True
    assert "re-enrolled" in data["message"].lower()


def test_enroll_missing_fields(client):
    """Test enrollment with missing required fields."""
    incomplete_data = {
        "endpoint_id": "test-001",
        "hostname": "test-host",
        # Missing other required fields
    }

    response = client.post("/enroll", json=incomplete_data)
    assert response.status_code == 422  # Validation error


def test_get_enrolled_endpoints(client, sample_endpoint_data):
    """Test retrieving all enrolled endpoints."""
    # Enroll an endpoint
    client.post("/enroll", json=sample_endpoint_data)

    # Get all endpoints
    response = client.get("/endpoints")

    assert response.status_code == 200
    endpoints = response.json()

    assert len(endpoints) == 1
    assert endpoints[0]["endpoint_id"] == sample_endpoint_data["endpoint_id"]
    assert endpoints[0]["hostname"] == sample_endpoint_data["hostname"]


def test_get_specific_endpoint(client, sample_endpoint_data):
    """Test retrieving a specific endpoint."""
    # Enroll endpoint
    client.post("/enroll", json=sample_endpoint_data)

    # Get specific endpoint
    endpoint_id = sample_endpoint_data["endpoint_id"]
    response = client.get(f"/endpoints/{endpoint_id}")

    assert response.status_code == 200
    endpoint = response.json()

    assert endpoint["endpoint_id"] == endpoint_id
    assert endpoint["hostname"] == sample_endpoint_data["hostname"]


def test_get_nonexistent_endpoint(client):
    """Test retrieving a non-existent endpoint."""
    response = client.get("/endpoints/nonexistent-id")

    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()
