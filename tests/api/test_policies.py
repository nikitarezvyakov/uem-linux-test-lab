"""Tests for policy management API."""

import pytest


def test_create_hostname_policy(client, sample_endpoint_data):
    """Test creating a hostname change policy."""
    # Enroll endpoint first
    client.post("/enroll", json=sample_endpoint_data)

    policy_data = {
        "name": "Change Hostname",
        "policy_type": "hostname",
        "target_endpoint": sample_endpoint_data["endpoint_id"],
        "configuration": {"hostname": "new-test-host"},
    }

    response = client.post("/policies", json=policy_data)

    assert response.status_code == 200
    policy = response.json()

    assert policy["name"] == policy_data["name"]
    assert policy["policy_type"] == "hostname"
    assert "policy_id" in policy


def test_create_package_policy(client):
    """Test creating a package management policy."""
    policy_data = {
        "name": "Install Nginx",
        "policy_type": "package",
        "target_endpoint": None,  # Apply to all endpoints
        "configuration": {"action": "install", "package": "nginx"},
    }

    response = client.post("/policies", json=policy_data)

    assert response.status_code == 200
    policy = response.json()

    assert policy["policy_type"] == "package"
    assert policy["configuration"]["action"] == "install"
    assert policy["configuration"]["package"] == "nginx"


def test_create_service_policy(client):
    """Test creating a systemd service policy."""
    policy_data = {
        "name": "Enable SSH",
        "policy_type": "service",
        "configuration": {"action": "enable", "service": "ssh"},
    }

    response = client.post("/policies", json=policy_data)

    assert response.status_code == 200
    policy = response.json()

    assert policy["policy_type"] == "service"
    assert policy["status"] == "active"


def test_create_invalid_policy_type(client):
    """Test creating a policy with invalid type."""
    policy_data = {
        "name": "Invalid Policy",
        "policy_type": "invalid_type",
        "configuration": {},
    }

    response = client.post("/policies", json=policy_data)

    assert response.status_code == 400
    assert "Invalid policy type" in response.json()["detail"]


def test_get_all_policies(client):
    """Test retrieving all policies."""
    # Create multiple policies
    policy_types = ["hostname", "package", "service"]

    for i, policy_type in enumerate(policy_types):
        policy_data = {
            "name": f"Test Policy {i}",
            "policy_type": policy_type,
            "configuration": {"test": "data"},
        }
        client.post("/policies", json=policy_data)

    # Get all policies
    response = client.get("/policies")

    assert response.status_code == 200
    policies = response.json()

    assert len(policies) == len(policy_types)


def test_get_specific_policy(client, sample_policy_data):
    """Test retrieving a specific policy."""
    # Create policy
    create_response = client.post("/policies", json=sample_policy_data)
    policy_id = create_response.json()["policy_id"]

    # Get specific policy
    response = client.get(f"/policies/{policy_id}")

    assert response.status_code == 200
    policy = response.json()

    assert policy["policy_id"] == policy_id
    assert policy["name"] == sample_policy_data["name"]


def test_delete_policy(client, sample_policy_data):
    """Test deleting a policy."""
    # Create policy
    create_response = client.post("/policies", json=sample_policy_data)
    policy_id = create_response.json()["policy_id"]

    # Delete policy
    response = client.delete(f"/policies/{policy_id}")

    assert response.status_code == 200
    assert response.json()["success"] is True

    # Verify deletion
    get_response = client.get(f"/policies/{policy_id}")
    assert get_response.status_code == 404


def test_delete_nonexistent_policy(client):
    """Test deleting a non-existent policy."""
    response = client.delete("/policies/nonexistent-id")

    assert response.status_code == 404
