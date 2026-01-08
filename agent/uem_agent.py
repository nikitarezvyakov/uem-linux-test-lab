#!/usr/bin/env python3
"""
UEM Linux Endpoint Agent
Manages endpoint enrollment, heartbeat, and policy execution.
"""

import os
import sys
import time
import json
import logging
import socket
import platform
import subprocess
import uuid
import requests
from datetime import datetime
from pathlib import Path

# Configuration
UEM_SERVER_URL = os.getenv("UEM_SERVER_URL", "http://localhost:8000")
HEARTBEAT_INTERVAL = int(os.getenv("HEARTBEAT_INTERVAL", "60"))  # seconds
AGENT_VERSION = "1.0.0"
LOG_FILE = "/var/log/uem-agent.log"
STATE_FILE = "/var/lib/uem-agent/state.json"

# Setup logging
os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger(__name__)


class UEMAgent:
    """Main UEM Agent class."""

    def __init__(self):
        """Initialize the agent."""
        self.endpoint_id = self._get_or_create_endpoint_id()
        self.hostname = socket.gethostname()
        self.ip_address = self._get_ip_address()
        self.os_version = self._get_os_version()
        self.agent_version = AGENT_VERSION
        self.running = True

        logger.info(f"UEM Agent initialized - Endpoint ID: {self.endpoint_id}")

    def _get_or_create_endpoint_id(self):
        """Get existing endpoint ID or create a new one."""
        os.makedirs(os.path.dirname(STATE_FILE), exist_ok=True)

        if os.path.exists(STATE_FILE):
            try:
                with open(STATE_FILE, "r") as f:
                    state = json.load(f)
                    return state.get("endpoint_id")
            except Exception as e:
                logger.warning(f"Could not read state file: {e}")

        # Generate new endpoint ID
        endpoint_id = str(uuid.uuid4())
        self._save_state({"endpoint_id": endpoint_id})
        return endpoint_id

    def _save_state(self, state):
        """Save agent state to file."""
        try:
            with open(STATE_FILE, "w") as f:
                json.dump(state, f)
        except Exception as e:
            logger.error(f"Could not save state file: {e}")

    def _get_ip_address(self):
        """Get the primary IP address."""
        try:
            # Create a socket to determine the primary IP
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except Exception:
            return "127.0.0.1"

    def _get_os_version(self):
        """Get OS version information."""
        try:
            return f"{platform.system()} {platform.release()}"
        except Exception:
            return "Unknown"

    def enroll(self):
        """Enroll this endpoint with the UEM server."""
        logger.info("Attempting to enroll with UEM server...")

        payload = {
            "endpoint_id": self.endpoint_id,
            "hostname": self.hostname,
            "ip_address": self.ip_address,
            "os_version": self.os_version,
            "agent_version": self.agent_version,
            "metadata": {
                "platform": platform.platform(),
                "python_version": platform.python_version(),
            },
        }

        try:
            response = requests.post(
                f"{UEM_SERVER_URL}/enroll", json=payload, timeout=10
            )
            response.raise_for_status()

            data = response.json()
            logger.info(f"Enrollment successful: {data['message']}")
            return True
        except requests.exceptions.RequestException as e:
            logger.error(f"Enrollment failed: {e}")
            return False

    def send_heartbeat(self):
        """Send heartbeat to UEM server and receive policies."""
        payload = {
            "endpoint_id": self.endpoint_id,
            "status": "active",
            "metadata": {"timestamp": datetime.utcnow().isoformat()},
        }

        try:
            response = requests.post(
                f"{UEM_SERVER_URL}/heartbeat", json=payload, timeout=10
            )
            response.raise_for_status()

            data = response.json()
            logger.debug("Heartbeat sent successfully")

            # Process policies
            policies = data.get("policies", [])
            if policies:
                logger.info(f"Received {len(policies)} policies to execute")
                for policy in policies:
                    self.execute_policy(policy)

            return True
        except requests.exceptions.RequestException as e:
            logger.error(f"Heartbeat failed: {e}")
            return False

    def execute_policy(self, policy):
        """Execute a policy on this endpoint."""
        policy_id = policy.get("policy_id")
        policy_type = policy.get("policy_type")
        config = policy.get("configuration", {})

        logger.info(f"Executing policy {policy_id} (type: {policy_type})")

        result = {"status": "failed", "message": "Unknown error"}

        try:
            if policy_type == "hostname":
                result = self._execute_hostname_policy(config)
            elif policy_type == "package":
                result = self._execute_package_policy(config)
            elif policy_type == "service":
                result = self._execute_service_policy(config)
            else:
                result = {
                    "status": "failed",
                    "message": f"Unknown policy type: {policy_type}",
                }
        except Exception as e:
            logger.error(f"Policy execution error: {e}")
            result = {"status": "failed", "message": str(e)}

        # Report execution result
        self._report_policy_execution(policy_id, result)

    def _execute_hostname_policy(self, config):
        """Execute hostname change policy."""
        new_hostname = config.get("hostname")

        if not new_hostname:
            return {"status": "failed", "message": "No hostname specified"}

        try:
            # Set hostname
            subprocess.run(
                ["sudo", "hostnamectl", "set-hostname", new_hostname],
                check=True,
                capture_output=True,
            )

            logger.info(f"Hostname changed to: {new_hostname}")
            self.hostname = new_hostname

            return {
                "status": "success",
                "message": f"Hostname changed to {new_hostname}",
            }
        except subprocess.CalledProcessError as e:
            return {"status": "failed", "message": f"Failed to change hostname: {e}"}

    def _execute_package_policy(self, config):
        """Execute package install/remove policy."""
        action = config.get("action")  # install or remove
        package = config.get("package")

        if not action or not package:
            return {"status": "failed", "message": "Missing action or package name"}

        try:
            if action == "install":
                # Try apt-get first (Debian/Ubuntu)
                cmd = ["sudo", "apt-get", "install", "-y", package]
                subprocess.run(cmd, check=True, capture_output=True)
                message = f"Package {package} installed successfully"
            elif action == "remove":
                cmd = ["sudo", "apt-get", "remove", "-y", package]
                subprocess.run(cmd, check=True, capture_output=True)
                message = f"Package {package} removed successfully"
            else:
                return {"status": "failed", "message": f"Unknown action: {action}"}

            logger.info(message)
            return {"status": "success", "message": message}
        except subprocess.CalledProcessError as e:
            return {
                "status": "failed",
                "message": f"Package operation failed: {e.stderr.decode() if e.stderr else str(e)}",
            }

    def _execute_service_policy(self, config):
        """Execute systemd service enable/disable policy."""
        action = config.get("action")  # enable, disable, start, stop
        service = config.get("service")

        if not action or not service:
            return {"status": "failed", "message": "Missing action or service name"}

        try:
            cmd = ["sudo", "systemctl", action, service]
            subprocess.run(cmd, check=True, capture_output=True)

            message = f"Service {service} {action}d successfully"
            logger.info(message)
            return {"status": "success", "message": message}
        except subprocess.CalledProcessError as e:
            return {
                "status": "failed",
                "message": f"Service operation failed: {e.stderr.decode() if e.stderr else str(e)}",
            }

    def _report_policy_execution(self, policy_id, result):
        """Report policy execution result to server."""
        try:
            params = {
                "endpoint_id": self.endpoint_id,
                "policy_id": policy_id,
                "status": result.get("status", "failed"),
                "result": result,
            }

            response = requests.post(
                f"{UEM_SERVER_URL}/policy-execution", params=params, timeout=10
            )
            response.raise_for_status()
            logger.debug(f"Policy execution result reported for {policy_id}")
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to report policy execution: {e}")

    def run(self):
        """Main agent loop."""
        logger.info("Starting UEM Agent...")

        # Initial enrollment
        retry_count = 0
        max_retries = 5

        while not self.enroll() and retry_count < max_retries:
            retry_count += 1
            logger.warning(f"Enrollment retry {retry_count}/{max_retries}")
            time.sleep(10)

        if retry_count >= max_retries:
            logger.error("Failed to enroll after maximum retries. Exiting.")
            return

        # Main loop
        logger.info(f"Agent running - Heartbeat interval: {HEARTBEAT_INTERVAL}s")

        while self.running:
            try:
                self.send_heartbeat()
                time.sleep(HEARTBEAT_INTERVAL)
            except KeyboardInterrupt:
                logger.info("Agent stopped by user")
                self.running = False
            except Exception as e:
                logger.error(f"Unexpected error in main loop: {e}")
                time.sleep(HEARTBEAT_INTERVAL)

        logger.info("UEM Agent stopped")


def main():
    """Main entry point."""
    agent = UEMAgent()
    agent.run()


if __name__ == "__main__":
    main()
