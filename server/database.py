"""Database models and configuration for UEM Server."""

from sqlalchemy import create_engine, Column, Integer, String, DateTime, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime

DATABASE_URL = "sqlite:///./uem_server.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class Endpoint(Base):
    """Endpoint model representing a managed Linux device."""

    __tablename__ = "endpoints"

    id = Column(Integer, primary_key=True, index=True)
    endpoint_id = Column(String, unique=True, index=True)
    hostname = Column(String)
    ip_address = Column(String)
    os_version = Column(String)
    agent_version = Column(String)
    status = Column(String, default="active")  # active, inactive, offline
    enrolled_at = Column(DateTime, default=datetime.utcnow)
    last_heartbeat = Column(DateTime, default=datetime.utcnow)
    metadata = Column(JSON, default={})


class Policy(Base):
    """Policy model for endpoint configurations."""

    __tablename__ = "policies"

    id = Column(Integer, primary_key=True, index=True)
    policy_id = Column(String, unique=True, index=True)
    name = Column(String)
    policy_type = Column(String)  # hostname, package, service
    target_endpoint = Column(String, nullable=True)  # None = all endpoints
    configuration = Column(JSON)
    status = Column(String, default="active")  # active, inactive
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class PolicyExecution(Base):
    """Track policy execution on endpoints."""

    __tablename__ = "policy_executions"

    id = Column(Integer, primary_key=True, index=True)
    endpoint_id = Column(String)
    policy_id = Column(String)
    status = Column(String)  # pending, success, failed
    result = Column(JSON, default={})
    executed_at = Column(DateTime, default=datetime.utcnow)


def init_db():
    """Initialize database tables."""
    Base.metadata.create_all(bind=engine)


def get_db():
    """Dependency for getting database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
