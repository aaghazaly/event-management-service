#!/bin/bash

# Quick Start Script for Event Management Service

echo "=========================================="
echo "Event Management Service - Quick Start"
echo "=========================================="

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 1. Start Docker services
echo -e "\n${YELLOW}Step 1: Starting Docker services...${NC}"
docker-compose up -d

echo "Waiting for services to be ready..."
sleep 10

# 2. Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo -e "\n${YELLOW}Step 2: Creating virtual environment...${NC}"
    python3 -m venv venv
fi

# 3. Activate virtual environment and install dependencies
echo -e "\n${YELLOW}Step 3: Installing dependencies...${NC}"
source venv/bin/activate
pip install -r requirements.txt

# 4. Seed database
echo -e "\n${YELLOW}Step 4: Seeding database with sample data...${NC}"
python seed_data.py

# 5. Start the application
echo -e "\n${GREEN}=========================================="
echo "Setup complete! Starting application..."
echo "==========================================${NC}"
echo ""
echo "API Documentation: http://localhost:8000/docs"
echo "Health Check: http://localhost:8000/health"
echo ""

python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
