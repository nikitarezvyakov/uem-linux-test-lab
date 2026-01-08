FROM ubuntu:22.04

LABEL maintainer="UEM Test Lab"
LABEL description="Linux Endpoint with UEM Agent"

# Prevent interactive prompts during build
ENV DEBIAN_FRONTEND=noninteractive

# Install system dependencies
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    python3 \
    python3-pip \
    systemd \
    systemd-sysv \
    sudo \
    curl \
    iproute2 \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
RUN pip3 install --no-cache-dir requests schedule

# Create directories
RUN mkdir -p /opt/uem-agent \
    /var/lib/uem-agent \
    /var/log

# Copy agent code
COPY agent/uem_agent.py /opt/uem-agent/
RUN chmod +x /opt/uem-agent/uem_agent.py

# Create startup script
RUN echo '#!/bin/bash\n\
python3 /opt/uem-agent/uem_agent.py &\n\
tail -f /dev/null' > /start.sh && \
    chmod +x /start.sh

# Set environment variables
ENV UEM_SERVER_URL=http://uem-server:8000
ENV HEARTBEAT_INTERVAL=60

# Run the agent
CMD ["/start.sh"]
