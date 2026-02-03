#!/bin/bash

# Setup cron job for incremental sync (runs every 5 minutes)

# Get the absolute path to the project directory
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON_PATH="$PROJECT_DIR/venv/bin/python"
SCRIPT_PATH="$PROJECT_DIR/scripts/incremental_sync.py"

echo "=========================================="
echo "Setting up Cron Job for Incremental Sync"
echo "=========================================="
echo ""
echo "Project Directory: $PROJECT_DIR"
echo "Python Path: $PYTHON_PATH"
echo "Script Path: $SCRIPT_PATH"
echo ""

# Check if virtual environment exists
if [ ! -f "$PYTHON_PATH" ]; then
    echo "Error: Virtual environment not found!"
    echo "Please run ./setup.sh first"
    exit 1
fi

# Create cron job entry
CRON_JOB="*/5 * * * * cd $PROJECT_DIR && $PYTHON_PATH $SCRIPT_PATH >> $PROJECT_DIR/logs/cron_output.log 2>&1"

# Check if cron job already exists
crontab -l 2>/dev/null | grep -q "incremental_sync.py"
if [ $? -eq 0 ]; then
    echo "Cron job already exists. Removing old entry..."
    crontab -l | grep -v "incremental_sync.py" | crontab -
fi

# Add new cron job
echo "Adding cron job to run every 5 minutes..."
(crontab -l 2>/dev/null; echo "$CRON_JOB") | crontab -

echo ""
echo "=========================================="
echo "Cron job setup completed!"
echo "=========================================="
echo ""
echo "The incremental sync will run every 5 minutes."
echo ""
echo "To view current cron jobs:"
echo "  crontab -l"
echo ""
echo "To view cron output logs:"
echo "  tail -f logs/cron_output.log"
echo ""
echo "To remove the cron job:"
echo "  crontab -e  (then delete the line containing 'incremental_sync.py')"
echo ""
