"""Tests for heartbeat API."""

import pytest
from datetime import datetime


def test_heartbeat_enrolled_endpoint(client, sample_endpoint_data):
    """Test heartbeat from an enrolled endpoint."""
    # Enroll endpoint first
    client.post("/enroll", json=sample_endpoint_data)

    # Send heartbeat
    heartbeat_data = {
        "endpoint_id": sample_endpoint_data["endpoint_id"],
        "status": "active",
        "metadata": {"timestamp": datetime.utcnow().isoformat()},
    }

    response = client.post("/heartbeat", json=heartbeat_data)

    assert response.status_code == 200
    data = response.json()

    assert data["success"] is True
    assert "Heartbeat received" in data["message"]
    assert "policies" in data


def test_heartbeat_unenrolled_endpoint(client):
    """Test heartbeat from an unenrolled endpoint."""
    heartbeat_data = {
        "endpoint_id": "unenrolled-endpoint",
        "status": "active",
    }

    response = client.post("/heartbeat", json=heartbeat_data)

    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


def test_heartbeat_receives_policies(client, sample_endpoint_data, sample_policy_data):
    """Test that heartbeat returns applicable policies."""
    # Enroll endpoint
    client.post("/enroll", json=sample_endpoint_data)

    # Create a policy for this endpoint
    client.post("/policies", json=sample_policy_data)

    # Send heartbeat
    heartbeat_data = {
        "endpoint_id": sample_endpoint_data["endpoint_id"],
        "status": "active",
    }

    response = client.post("/heartbeat", json=heartbeat_data)

    assert response.status_code == 200
    data = response.json()

    assert len(data["policies"]) >= 1
    policy = data["policies"][0]
    assert policy["policy_type"] == sample_policy_data["policy_type"]
    assert policy["configuration"] == sample_policy_data["configuration"]


def test_heartbeat_updates_status(client, sample_endpoint_data):
    """Test that heartbeat updates endpoint status."""
    # Enroll endpoint
    client.post("/enroll", json=sample_endpoint_data)

    # Get initial status
    endpoint_id = sample_endpoint_data["endpoint_id"]
    response = client.get(f"/endpoints/{endpoint_id}")
    initial_heartbeat = response.json()["last_heartbeat"]

    # Wait a moment and send heartbeat
    import time
    time.sleep(0.1)

    heartbeat_data = {"endpoint_id": endpoint_id, "status": "active"}
    client.post("/heartbeat", json=heartbeat_data)

    # Check updated status
    response = client.get(f"/endpoints/{endpoint_id}")
    updated_heartbeat = response.json()["last_heartbeat"]

    assert updated_heartbeat >= initial_heartbeat
