"""UEM Server - FastAPI application for managing Linux endpoints."""

from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import uuid
import logging

from database import init_db, get_db, Endpoint, Policy, PolicyExecution
from schemas import (
    EnrollRequest,
    EnrollResponse,
    HeartbeatRequest,
    EndpointResponse,
    PolicyRequest,
    PolicyResponse,
    StatusResponse,
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="UEM Server",
    description="Unified Endpoint Management Server for Linux devices",
    version="1.0.0",
)


@app.on_event("startup")
async def startup_event():
    """Initialize database on startup."""
    init_db()
    logger.info("UEM Server started successfully")


@app.get("/", response_class=HTMLResponse)
async def root():
    """Root endpoint with simple web UI."""
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>UEM Server</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 40px; }
            h1 { color: #333; }
            .endpoint { background: #f0f0f0; padding: 10px; margin: 10px 0; border-radius: 5px; }
            .status { color: green; font-weight: bold; }
            a { color: #0066cc; text-decoration: none; }
        </style>
    </head>
    <body>
        <h1>🖥️ UEM Server - Linux Endpoint Management</h1>
        <p>Welcome to the UEM Server API</p>
        <h2>API Endpoints:</h2>
        <ul>
            <li><a href="/docs">📚 API Documentation (Swagger)</a></li>
            <li><a href="/status">📊 Server Status</a></li>
            <li><a href="/endpoints">💻 View Endpoints</a></li>
            <li><a href="/policies">📋 View Policies</a></li>
        </ul>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)


@app.post("/enroll", response_model=EnrollResponse)
async def enroll_endpoint(request: EnrollRequest, db: Session = Depends(get_db)):
    """Enroll a new endpoint or update existing one."""
    logger.info(f"Enrollment request from {request.hostname} ({request.endpoint_id})")

    # Check if endpoint already exists
    existing_endpoint = (
        db.query(Endpoint).filter(Endpoint.endpoint_id == request.endpoint_id).first()
    )

    if existing_endpoint:
        # Update existing endpoint
        existing_endpoint.hostname = request.hostname
        existing_endpoint.ip_address = request.ip_address
        existing_endpoint.os_version = request.os_version
        existing_endpoint.agent_version = request.agent_version
        existing_endpoint.last_heartbeat = datetime.utcnow()
        existing_endpoint.status = "active"
        existing_endpoint.metadata = request.metadata
        db.commit()

        logger.info(f"Re-enrolled endpoint: {request.endpoint_id}")
        return EnrollResponse(
            success=True,
            message="Endpoint re-enrolled successfully",
            endpoint_id=request.endpoint_id,
        )
    else:
        # Create new endpoint
        new_endpoint = Endpoint(
            endpoint_id=request.endpoint_id,
            hostname=request.hostname,
            ip_address=request.ip_address,
            os_version=request.os_version,
            agent_version=request.agent_version,
            metadata=request.metadata,
        )
        db.add(new_endpoint)
        db.commit()

        logger.info(f"New endpoint enrolled: {request.endpoint_id}")
        return EnrollResponse(
            success=True,
            message="Endpoint enrolled successfully",
            endpoint_id=request.endpoint_id,
        )


@app.post("/heartbeat")
async def heartbeat(request: HeartbeatRequest, db: Session = Depends(get_db)):
    """Receive heartbeat from endpoint."""
    endpoint = (
        db.query(Endpoint).filter(Endpoint.endpoint_id == request.endpoint_id).first()
    )

    if not endpoint:
        raise HTTPException(status_code=404, detail="Endpoint not found")

    endpoint.last_heartbeat = datetime.utcnow()
    endpoint.status = request.status
    if request.metadata:
        endpoint.metadata.update(request.metadata)

    db.commit()

    # Get pending policies for this endpoint
    policies = (
        db.query(Policy)
        .filter(
            (Policy.target_endpoint == request.endpoint_id)
            | (Policy.target_endpoint == None),
            Policy.status == "active",
        )
        .all()
    )

    return {
        "success": True,
        "message": "Heartbeat received",
        "policies": [
            {
                "policy_id": p.policy_id,
                "policy_type": p.policy_type,
                "configuration": p.configuration,
            }
            for p in policies
        ],
    }


@app.get("/endpoints", response_model=list[EndpointResponse])
async def get_endpoints(db: Session = Depends(get_db)):
    """Get all enrolled endpoints."""
    endpoints = db.query(Endpoint).all()
    return endpoints


@app.get("/endpoints/{endpoint_id}", response_model=EndpointResponse)
async def get_endpoint(endpoint_id: str, db: Session = Depends(get_db)):
    """Get specific endpoint details."""
    endpoint = (
        db.query(Endpoint).filter(Endpoint.endpoint_id == endpoint_id).first()
    )

    if not endpoint:
        raise HTTPException(status_code=404, detail="Endpoint not found")

    return endpoint


@app.post("/policies", response_model=PolicyResponse)
async def create_policy(request: PolicyRequest, db: Session = Depends(get_db)):
    """Create a new policy."""
    logger.info(f"Creating policy: {request.name} (type: {request.policy_type})")

    # Validate policy type
    valid_types = ["hostname", "package", "service"]
    if request.policy_type not in valid_types:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid policy type. Must be one of: {valid_types}",
        )

    policy_id = str(uuid.uuid4())

    new_policy = Policy(
        policy_id=policy_id,
        name=request.name,
        policy_type=request.policy_type,
        target_endpoint=request.target_endpoint,
        configuration=request.configuration,
    )

    db.add(new_policy)
    db.commit()
    db.refresh(new_policy)

    logger.info(f"Policy created: {policy_id}")
    return new_policy


@app.get("/policies", response_model=list[PolicyResponse])
async def get_policies(db: Session = Depends(get_db)):
    """Get all policies."""
    policies = db.query(Policy).all()
    return policies


@app.get("/policies/{policy_id}", response_model=PolicyResponse)
async def get_policy(policy_id: str, db: Session = Depends(get_db)):
    """Get specific policy details."""
    policy = db.query(Policy).filter(Policy.policy_id == policy_id).first()

    if not policy:
        raise HTTPException(status_code=404, detail="Policy not found")

    return policy


@app.delete("/policies/{policy_id}")
async def delete_policy(policy_id: str, db: Session = Depends(get_db)):
    """Delete a policy."""
    policy = db.query(Policy).filter(Policy.policy_id == policy_id).first()

    if not policy:
        raise HTTPException(status_code=404, detail="Policy not found")

    db.delete(policy)
    db.commit()

    return {"success": True, "message": "Policy deleted successfully"}


@app.post("/policy-execution")
async def report_policy_execution(
    endpoint_id: str,
    policy_id: str,
    status: str,
    result: dict,
    db: Session = Depends(get_db),
):
    """Report policy execution result from endpoint."""
    execution = PolicyExecution(
        endpoint_id=endpoint_id, policy_id=policy_id, status=status, result=result
    )

    db.add(execution)
    db.commit()

    logger.info(f"Policy {policy_id} execution on {endpoint_id}: {status}")

    return {"success": True, "message": "Execution result recorded"}


@app.get("/status", response_model=StatusResponse)
async def get_status(db: Session = Depends(get_db)):
    """Get server status and statistics."""
    total_endpoints = db.query(Endpoint).count()

    # Count active endpoints (heartbeat within last 5 minutes)
    active_threshold = datetime.utcnow() - timedelta(minutes=5)
    active_endpoints = (
        db.query(Endpoint).filter(Endpoint.last_heartbeat >= active_threshold).count()
    )

    total_policies = db.query(Policy).filter(Policy.status == "active").count()

    return StatusResponse(
        status="online",
        version="1.0.0",
        total_endpoints=total_endpoints,
        active_endpoints=active_endpoints,
        total_policies=total_policies,
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
