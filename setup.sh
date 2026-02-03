#!/bin/bash

# Events ETL Pipeline - Setup Script
# This script sets up the entire ETL environment

echo "=========================================="
echo "Events ETL Pipeline - Setup"
echo "=========================================="

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

echo "Python 3 found: $(python3 --version)"

# Create virtual environment
echo ""
echo "Creating Python virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip

# Install requirements
echo ""
echo "Installing Python dependencies..."
pip install -r requirements.txt

# Create logs directory
echo ""
echo "Creating logs directory..."
mkdir -p logs

# Create __init__.py files
echo ""
echo "Creating __init__.py files..."
touch config/__init__.py
touch utils/__init__.py
touch scripts/__init__.py

echo ""
echo "=========================================="
echo "Setup completed successfully!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Update config/config.py with your MySQL and ClickHouse credentials"
echo "2. Create ClickHouse table: clickhouse-client < sql/clickhouse_schema.sql"
echo "3. Run initial dump: python scripts/initial_dump_complete.py"
echo "4. Set up cron job: bash setup_cron.sh"
echo ""
echo "To activate the virtual environment in the future, run:"
echo "  source venv/bin/activate"
echo ""
