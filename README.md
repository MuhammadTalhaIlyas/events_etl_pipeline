# Events ETL Pipeline - MySQL to ClickHouse

A robust ETL (Extract, Transform, Load) pipeline that synchronizes order and order_log data from MySQL to ClickHouse for analytics and reporting.

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [Monitoring](#monitoring)
- [Troubleshooting](#troubleshooting)

## 🎯 Overview

This ETL pipeline:
1. **Initial Dump**: Performs a one-time complete data migration from MySQL to ClickHouse
2. **Incremental Sync**: Runs every 5 minutes to sync new orders and order status changes
3. **Smart Tracking**: Maintains checkpoints to track processed records and enable recovery
4. **Comprehensive Logging**: Logs all operations for debugging and monitoring

### Data Flow

```
MySQL (info_db)                    ClickHouse (main_data)
├── orders table        ──────►   events_data table
└── order_logs table    ──────►   events_data table
```

## ✨ Features

- ✅ **Initial Dump**: Complete historical data migration
- ✅ **Incremental Loading**: Syncs only new records based on checkpoints
- ✅ **Status Filtering**: Excludes delivered status (order_status_id = 4) from order_logs
- ✅ **Batch Processing**: Efficient batch inserts (default: 1000 records per batch)
- ✅ **Checkpoint Management**: JSON-based tracking of last processed IDs
- ✅ **Comprehensive Logging**: Daily log files with error tracking
- ✅ **Automated Scheduling**: Cron job setup for 5-minute intervals
- ✅ **Error Recovery**: Detailed error logs and checkpoint recovery

## 🏗️ Architecture

```
events_etl_pipeline/
├── config/
│   ├── __init__.py
│   └── config.py                 # MySQL & ClickHouse configs
├── utils/
│   ├── __init__.py
│   ├── logger.py                 # Logging utility
│   ├── checkpoint.py             # Checkpoint manager
│   ├── db_connection.py          # Database connections
│   └── transformer.py            # Data transformation
├── scripts/
│   ├── __init__.py
│   ├── initial_dump_orders.py    # Initial orders dump
│   ├── initial_dump_order_logs.py # Initial logs dump
│   ├── initial_dump_complete.py  # Complete initial dump
│   └── incremental_sync.py       # Incremental sync (cron)
├── sql/
│   └── clickhouse_schema.sql     # ClickHouse table DDL
├── logs/                         # Log files (auto-created)
│   ├── checkpoint.json           # Checkpoint tracking
│   ├── etl_YYYYMMDD.log         # Daily logs
│   └── etl_errors_YYYYMMDD.log  # Error logs
├── requirements.txt              # Python dependencies
├── setup.sh                      # Setup script
├── setup_cron.sh                # Cron setup script
└── README.md                     # This file
```

## 📦 Prerequisites

### Software Requirements

- **Python**: 3.8 or higher
- **MySQL**: 5.7 or higher (with info_db database)
- **ClickHouse**: 20.x or higher
- **Operating System**: Linux/Unix (for cron jobs)

### Database Requirements

**MySQL:**
- Database: `info_db`
- Tables: `orders`, `order_logs`, `customers`
- User with SELECT permissions

**ClickHouse:**
- Database: `main_data`
- User with CREATE/INSERT permissions

## 🚀 Installation

### Step 1: Clone/Download the Project

```bash
# Navigate to your desired directory
cd /path/to/your/projects

# If you have the files, copy them to a new directory
cp -r events_etl_pipeline /path/to/installation
cd /path/to/installation/events_etl_pipeline
```

### Step 2: Run Setup Script

```bash
# Make setup script executable (if not already)
chmod +x setup.sh

# Run setup
./setup.sh
```

This will:
- Create a Python virtual environment
- Install all required dependencies
- Create necessary directories
- Set up Python package structure

### Step 3: Configure Database Connections

Edit `config/config.py`:

```python
# MySQL Configuration
MYSQL_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'your_mysql_password',  # Update this
    'database': 'info_db',
    'port': 3306
}

# ClickHouse Configuration
CH_CONFIG = {
    'host': 'localhost',
    'port': 8123,
    'username': 'default',
    'password': 'your_clickhouse_password',  # Update this
    'database': 'main_data'
}
```

### Step 4: Create ClickHouse Table

```bash
# Using clickhouse-client
clickhouse-client < sql/clickhouse_schema.sql

# Or manually
clickhouse-client --query="$(cat sql/clickhouse_schema.sql)"
```

Verify table creation:

```bash
clickhouse-client --query="SELECT table, engine FROM system.tables WHERE database = 'main_data' AND table = 'events_data'"
```

## ⚙️ Configuration

### ETL Configuration

Edit `config/config.py` to adjust ETL settings:

```python
ETL_CONFIG = {
    'batch_size': 1000,              # Records per batch
    'log_dir': 'logs',               # Log directory
    'checkpoint_file': 'logs/checkpoint.json',
    'cron_interval_minutes': 5       # Sync interval
}

# Exclude specific order status IDs from order_logs
EXCLUDED_ORDER_STATUS_IDS = [4]     # 4 = Delivered status
```

### Order Status Reference

According to your requirements, the following order statuses are tracked:

| Status ID | English Name | Arabic Name | Tracked in order_logs? |
|-----------|--------------|-------------|----------------------|
| 2 | Confirmed | تم التأكيد | ✅ Yes |
| 3 | Shipped | تم الشحن | ✅ Yes |
| 4 | Delivered | تم الاستلام | ❌ No (Excluded) |
| 5 | Placed | تم الإنشاء | ✅ Yes |
| 6 | Canceled | تم الإلغاء | ✅ Yes |
| 7 | On Hold | قيد المعالجه | ✅ Yes |
| ... | ... | ... | ✅ Yes |

## 📊 Usage

### Initial Data Load

Run this **ONCE** to load all historical data:

```bash
# Activate virtual environment
source venv/bin/activate

# Run initial dump
python scripts/initial_dump_complete.py
```

This will:
1. Load all existing orders from MySQL to ClickHouse
2. Load all order_logs (excluding status_id = 4)
3. Create initial checkpoints
4. Mark initial dump as completed

**Expected Output:**
```
================================================================================
STARTING COMPLETE INITIAL DUMP
================================================================================
STEP 1: DUMPING ORDERS
Processing batch 1 with 1000 orders...
...
STEP 2: DUMPING ORDER LOGS
Processing batch 1 with 1000 order logs...
...
COMPLETE INITIAL DUMP FINISHED SUCCESSFULLY!
```

### Set Up Automated Sync

After initial dump, set up the cron job:

```bash
# Run cron setup script
./setup_cron.sh
```

This creates a cron job that runs every 5 minutes:

```
*/5 * * * * cd /path/to/events_etl_pipeline && /path/to/venv/bin/python scripts/incremental_sync.py >> logs/cron_output.log 2>&1
```

### Manual Incremental Sync

You can also run incremental sync manually:

```bash
# Activate virtual environment
source venv/bin/activate

# Run incremental sync
python scripts/incremental_sync.py
```

### Verify Cron Job

```bash
# List all cron jobs
crontab -l

# View cron output
tail -f logs/cron_output.log
```

## 📈 Monitoring

### Checkpoint Tracking

The checkpoint file (`logs/checkpoint.json`) tracks:

```json
{
    "orders": {
        "last_order_id": 7463000,
        "last_run_timestamp": "2026-02-03 15:30:00",
        "total_records_processed": 5000000
    },
    "order_logs": {
        "last_order_log_id": 6351050,
        "last_run_timestamp": "2026-02-03 15:30:00",
        "total_records_processed": 3000000
    },
    "initial_dump_completed": true,
    "last_successful_run": "2026-02-03 15:30:00"
}
```

### Log Files

**Daily Activity Log** (`logs/etl_YYYYMMDD.log`):
```
2026-02-03 15:30:00 - events_etl - INFO - STARTING INCREMENTAL SYNC
2026-02-03 15:30:01 - events_etl - INFO - Syncing orders from order_id > 7463000
2026-02-03 15:30:02 - events_etl - INFO - Found 50 new orders to sync
2026-02-03 15:30:03 - events_etl - INFO - Inserted batch of 50 orders
```

**Error Log** (`logs/etl_errors_YYYYMMDD.log`):
```
2026-02-03 15:30:05 - events_etl - ERROR - Error transforming order 7463025: Invalid data type
```

**Cron Output** (`logs/cron_output.log`):
```
INCREMENTAL SYNC COMPLETED SUCCESSFULLY
Orders Synced: 50
Order Logs Synced: 120
Total Records: 170
```

### ClickHouse Verification

```bash
# Check total records
clickhouse-client --query="SELECT COUNT(*) FROM main_data.events_data"

# Check recent orders
clickhouse-client --query="SELECT event_type, COUNT(*) FROM main_data.events_data GROUP BY event_type"

# Check latest synced data
clickhouse-client --query="SELECT MAX(event_id), MAX(event_timestamp) FROM main_data.events_data WHERE event_type='order_created'"
```

## 🔧 Troubleshooting

### Common Issues

#### 1. MySQL Connection Failed

**Error:** `Failed to connect to MySQL`

**Solution:**
- Verify MySQL is running: `sudo systemctl status mysql`
- Check credentials in `config/config.py`
- Test connection: `mysql -u root -p -h localhost info_db`

#### 2. ClickHouse Connection Failed

**Error:** `Failed to connect to ClickHouse`

**Solution:**
- Verify ClickHouse is running: `sudo systemctl status clickhouse-server`
- Check port: `netstat -tuln | grep 8123`
- Test connection: `clickhouse-client --query="SELECT 1"`

#### 3. Initial Dump Already Completed

**Error:** `Initial dump already completed`

**Solution:**
If you need to re-run initial dump:
```bash
# Backup current checkpoint
cp logs/checkpoint.json logs/checkpoint_backup.json

# Edit checkpoint.json and set:
# "initial_dump_completed": false

# Or delete checkpoint file to start fresh
rm logs/checkpoint.json
```

#### 4. No New Records to Sync

**Info:** `No new orders to sync`

This is normal when there are no new orders/logs in MySQL.

#### 5. Cron Job Not Running

**Solution:**
```bash
# Check cron service
sudo systemctl status cron

# Check cron logs
grep CRON /var/log/syslog

# Verify cron job exists
crontab -l
```

### Recovery from Failures

If the ETL process fails mid-execution:

1. **Check Error Logs:**
   ```bash
   tail -100 logs/etl_errors_$(date +%Y%m%d).log
   ```

2. **Review Checkpoint:**
   ```bash
   cat logs/checkpoint.json
   ```

3. **Resume from Checkpoint:**
   The next run will automatically resume from the last successful checkpoint.

4. **Manual Checkpoint Reset** (if needed):
   Edit `logs/checkpoint.json` and adjust `last_order_id` or `last_order_log_id` to your desired starting point.

## 📋 Maintenance

### Daily Tasks

- Monitor log file sizes (rotate if necessary)
- Review error logs for issues
- Verify sync is running via cron output

### Weekly Tasks

- Review checkpoint progress
- Verify ClickHouse data integrity
- Clean old log files (optional)

### Clean Old Logs

```bash
# Delete logs older than 30 days
find logs/ -name "etl_*.log" -mtime +30 -delete
```

## 🔐 Security Notes

- **Never commit** `config/config.py` with real passwords
- Use environment variables for sensitive data in production
- Restrict file permissions: `chmod 600 config/config.py`
- Use dedicated database users with minimal required permissions

## 📞 Support

For issues or questions:

1. Check this README
2. Review log files in `logs/`
3. Verify checkpoint status
4. Check database connectivity

## 📝 License

This project is internal use only.

---

**Last Updated:** February 2026
**Version:** 1.0.0
