"""Tests for endpoint operations via SSH.

These tests require SSH access to test endpoints.
Configure endpoints in pytest.ini or pass via command line.
"""

import pytest
import paramiko
import time


@pytest.fixture
def ssh_client():
    """Create SSH client for endpoint testing."""
    # Configuration from environment or defaults
    import os

    host = os.getenv("TEST_ENDPOINT_HOST", "localhost")
    port = int(os.getenv("TEST_ENDPOINT_PORT", "22"))
    username = os.getenv("TEST_ENDPOINT_USER", "root")
    password = os.getenv("TEST_ENDPOINT_PASSWORD", "")
    key_file = os.getenv("TEST_ENDPOINT_KEY", None)

    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    try:
        if key_file:
            client.connect(hostname=host, port=port, username=username, key_filename=key_file)
        else:
            client.connect(hostname=host, port=port, username=username, password=password)

        yield client
    finally:
        client.close()


@pytest.mark.skipif(
    "not config.getoption('--run-ssh-tests')",
    reason="SSH tests require --run-ssh-tests flag",
)
class TestEndpointOperations:
    """Test endpoint operations via SSH."""

    def test_agent_is_running(self, ssh_client):
        """Test that UEM agent is running on endpoint."""
        stdin, stdout, stderr = ssh_client.exec_command("systemctl is-active uem-agent")
        status = stdout.read().decode().strip()

        assert status == "active", "UEM agent is not running"

    def test_agent_log_exists(self, ssh_client):
        """Test that agent log file exists."""
        stdin, stdout, stderr = ssh_client.exec_command("test -f /var/log/uem-agent.log && echo exists")
        result = stdout.read().decode().strip()

        assert result == "exists", "Agent log file does not exist"

    def test_agent_can_connect_to_server(self, ssh_client):
        """Test that agent can reach UEM server."""
        stdin, stdout, stderr = ssh_client.exec_command(
            "grep 'Enrollment successful' /var/log/uem-agent.log | tail -1"
        )
        result = stdout.read().decode().strip()

        assert "Enrollment successful" in result or "re-enrolled" in result

    def test_hostname_change_policy(self, ssh_client):
        """Test hostname change via policy.

        Note: This is a read-only test that checks if hostname can be read.
        Actual hostname change requires policy execution.
        """
        stdin, stdout, stderr = ssh_client.exec_command("hostname")
        hostname = stdout.read().decode().strip()

        assert len(hostname) > 0, "Could not read hostname"
        assert hostname != "", "Hostname is empty"

    def test_package_installation_capability(self, ssh_client):
        """Test that endpoint can install packages."""
        # Check if apt-get is available
        stdin, stdout, stderr = ssh_client.exec_command("which apt-get")
        result = stdout.read().decode().strip()

        assert "/apt-get" in result, "apt-get not found on endpoint"

    def test_systemctl_availability(self, ssh_client):
        """Test that systemctl is available for service management."""
        stdin, stdout, stderr = ssh_client.exec_command("which systemctl")
        result = stdout.read().decode().strip()

        assert "/systemctl" in result, "systemctl not found on endpoint"

    def test_agent_state_file_exists(self, ssh_client):
        """Test that agent state file exists."""
        stdin, stdout, stderr = ssh_client.exec_command("test -f /var/lib/uem-agent/state.json && echo exists")
        result = stdout.read().decode().strip()

        assert result == "exists", "Agent state file does not exist"

    def test_agent_has_endpoint_id(self, ssh_client):
        """Test that agent has a valid endpoint ID."""
        stdin, stdout, stderr = ssh_client.exec_command("cat /var/lib/uem-agent/state.json")
        state = stdout.read().decode().strip()

        assert "endpoint_id" in state, "No endpoint_id in state file"
        assert len(state) > 20, "State file seems invalid"


def pytest_addoption(parser):
    """Add custom pytest options."""
    parser.addoption(
        "--run-ssh-tests",
        action="store_true",
        default=False,
        help="Run SSH endpoint tests",
    )


def pytest_configure(config):
    """Configure pytest."""
    config.addinivalue_line("markers", "ssh: mark test as requiring SSH access")
