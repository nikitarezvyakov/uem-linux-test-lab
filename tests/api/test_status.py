"""Tests for server status API."""

import pytest


def test_server_status(client):
    """Test server status endpoint."""
    response = client.get("/status")

    assert response.status_code == 200
    status = response.json()

    assert status["status"] == "online"
    assert "version" in status
    assert "total_endpoints" in status
    assert "active_endpoints" in status
    assert "total_policies" in status


def test_status_counts_endpoints(client, sample_endpoint_data):
    """Test that status correctly counts endpoints."""
    # Get initial status
    response = client.get("/status")
    initial_count = response.json()["total_endpoints"]

    # Enroll endpoints
    for i in range(3):
        data = sample_endpoint_data.copy()
        data["endpoint_id"] = f"endpoint-{i}"
        data["hostname"] = f"host-{i}"
        client.post("/enroll", json=data)

    # Check updated status
    response = client.get("/status")
    status = response.json()

    assert status["total_endpoints"] == initial_count + 3


def test_status_counts_policies(client):
    """Test that status correctly counts policies."""
    # Get initial status
    response = client.get("/status")
    initial_count = response.json()["total_policies"]

    # Create policies
    for i in range(2):
        policy_data = {
            "name": f"Policy {i}",
            "policy_type": "hostname",
            "configuration": {"hostname": f"host-{i}"},
        }
        client.post("/policies", json=policy_data)

    # Check updated status
    response = client.get("/status")
    status = response.json()

    assert status["total_policies"] == initial_count + 2
