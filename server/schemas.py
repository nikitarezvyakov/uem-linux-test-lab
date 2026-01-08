"""Pydantic schemas for request/response validation."""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime


class EnrollRequest(BaseModel):
    """Request schema for endpoint enrollment."""

    endpoint_id: str = Field(..., description="Unique endpoint identifier")
    hostname: str
    ip_address: str
    os_version: str
    agent_version: str
    metadata: Optional[Dict[str, Any]] = {}


class EnrollResponse(BaseModel):
    """Response schema for enrollment."""

    success: bool
    message: str
    endpoint_id: str


class HeartbeatRequest(BaseModel):
    """Request schema for endpoint heartbeat."""

    endpoint_id: str
    status: str = "active"
    metadata: Optional[Dict[str, Any]] = {}


class EndpointResponse(BaseModel):
    """Response schema for endpoint information."""

    id: int
    endpoint_id: str
    hostname: str
    ip_address: str
    os_version: str
    agent_version: str
    status: str
    enrolled_at: datetime
    last_heartbeat: datetime
    metadata: Dict[str, Any]

    class Config:
        from_attributes = True


class PolicyRequest(BaseModel):
    """Request schema for creating a policy."""

    name: str
    policy_type: str = Field(..., description="Type: hostname, package, service")
    target_endpoint: Optional[str] = None
    configuration: Dict[str, Any]


class PolicyResponse(BaseModel):
    """Response schema for policy information."""

    id: int
    policy_id: str
    name: str
    policy_type: str
    target_endpoint: Optional[str]
    configuration: Dict[str, Any]
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


class StatusResponse(BaseModel):
    """Response schema for server status."""

    status: str
    version: str
    total_endpoints: int
    active_endpoints: int
    total_policies: int
