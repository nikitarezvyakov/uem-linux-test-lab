"""Pytest configuration and fixtures."""

import pytest
import sys
import os
from pathlib import Path

# Add server directory to path
sys.path.insert(0, str(Path(__file__).parent.parent / "server"))

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from database import Base, get_db
from main import app

# Test database
TEST_DATABASE_URL = "sqlite:///./test_uem.db"


@pytest.fixture(scope="function")
def test_db():
    """Create a test database for each test."""
    engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    # Create tables
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        try:
            db = TestingSessionLocal()
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    yield TestingSessionLocal()

    # Cleanup
    Base.metadata.drop_all(bind=engine)
    if os.path.exists("test_uem.db"):
        os.remove("test_uem.db")


@pytest.fixture(scope="function")
def client(test_db):
    """Create a test client."""
    return TestClient(app)


@pytest.fixture
def sample_endpoint_data():
    """Sample endpoint enrollment data."""
    return {
        "endpoint_id": "test-endpoint-001",
        "hostname": "test-host-01",
        "ip_address": "192.168.1.100",
        "os_version": "Linux 5.15.0",
        "agent_version": "1.0.0",
        "metadata": {"test": True},
    }


@pytest.fixture
def sample_policy_data():
    """Sample policy data."""
    return {
        "name": "Test Hostname Policy",
        "policy_type": "hostname",
        "target_endpoint": "test-endpoint-001",
        "configuration": {"hostname": "new-hostname"},
    }
