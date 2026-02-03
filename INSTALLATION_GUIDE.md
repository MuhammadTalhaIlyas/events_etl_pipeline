# Events ETL Pipeline - Installation & Deployment Guide

## 📦 Complete Package Contents

This package contains a production-ready ETL pipeline for syncing MySQL orders to ClickHouse.

```
events_etl_pipeline/
├── 📁 config/
│   ├── __init__.py
│   └── config.py                      # Database configurations
│
├── 📁 utils/
│   ├── __init__.py
│   ├── logger.py                      # Logging system
│   ├── checkpoint.py                  # Progress tracking
│   ├── db_connection.py              # Database connections
│   └── transformer.py                 # Data transformation
│
├── 📁 scripts/
│   ├── __init__.py
│   ├── initial_dump_orders.py        # Initial orders dump
│   ├── initial_dump_order_logs.py    # Initial logs dump  
│   ├── initial_dump_complete.py      # Complete initial dump
│   └── incremental_sync.py           # Incremental sync (cron)
│
├── 📁 sql/
│   └── clickhouse_schema.sql         # ClickHouse DDL
│
├── 📁 logs/                          # Auto-created
│   ├── checkpoint.json               # Progress tracking
│   ├── etl_YYYYMMDD.log             # Daily logs
│   └── etl_errors_YYYYMMDD.log      # Error logs
│
├── 📄 requirements.txt               # Python dependencies
├── 📄 setup.sh                       # Setup script
├── 📄 setup_cron.sh                  # Cron configuration
├── 📄 diagnose.py                    # Diagnostic tool
├── 📄 README.md                      # Full documentation
├── 📄 QUICKSTART.md                  # Quick start guide
└── 📄 ORDER_STATUS_REFERENCE.md     # Status ID reference
```

## 🚀 Installation Steps

### Prerequisites

Before you begin, ensure you have:

- ✅ Python 3.8+ installed
- ✅ MySQL 5.7+ running with `info_db` database
- ✅ ClickHouse 20.x+ installed and running
- ✅ Terminal access to the server
- ✅ Database credentials ready

### Step 1: Extract Files

```bash
# Navigate to your desired installation location
cd /opt  # or wherever you want to install

# Extract or copy the events_etl_pipeline folder
# If you received a zip file:
unzip events_etl_pipeline.zip

# Or if copying:
cp -r /path/to/events_etl_pipeline .

# Navigate into the directory
cd events_etl_pipeline
```

### Step 2: Run Setup

```bash
# Make setup script executable
chmod +x setup.sh

# Run setup
./setup.sh
```

**What this does:**
- Creates Python virtual environment
- Installs all dependencies (pymysql, clickhouse-driver)
- Creates logs directory
- Sets up Python package structure

### Step 3: Configure Database Credentials

Edit `config/config.py` with your database details:

```bash
nano config/config.py
# or
vi config/config.py
```

Update these sections:

```python
# MySQL Configuration
MYSQL_CONFIG = {
    'host': 'localhost',           # Your MySQL host
    'user': 'root',                # Your MySQL user
    'password': 'YOUR_PASSWORD',   # ← UPDATE THIS
    'database': 'info_db',         # Your database name
    'port': 3306
}

# ClickHouse Configuration
CH_CONFIG = {
    'host': 'localhost',           # Your ClickHouse host
    'port': 8123,                  # HTTP port (or 9000 for native)
    'username': 'default',         # Your ClickHouse user
    'password': 'YOUR_PASSWORD',   # ← UPDATE THIS
    'database': 'main_data'        # Your ClickHouse database
}
```

Save and exit.

### Step 4: Create ClickHouse Table

```bash
# Method 1: Using clickhouse-client
clickhouse-client < sql/clickhouse_schema.sql

# Method 2: If you need to specify connection details
clickhouse-client --host=localhost --user=default --password=YOUR_PASSWORD < sql/clickhouse_schema.sql

# Method 3: Manually execute
clickhouse-client --query="$(cat sql/clickhouse_schema.sql)"
```

**Verify table creation:**

```bash
clickhouse-client --query="
SELECT table, engine, partition_key, sorting_key 
FROM system.tables 
WHERE database = 'main_data' AND table = 'events_data'
"
```

Expected output:
```
events_data    MergeTree    toYYYYMM(event_timestamp)    order_id, event_timestamp
```

### Step 5: Test Installation

```bash
# Activate virtual environment
source venv/bin/activate

# Run diagnostic check
python diagnose.py
```

**Expected output:**
```
✅ All checks passed! Your ETL pipeline is ready to use.
```

If any checks fail, review the error messages and fix the issues.

## 📊 Running Initial Data Load

**IMPORTANT:** Run this only ONCE to load historical data.

```bash
# Activate virtual environment (if not already activated)
source venv/bin/activate

# Run complete initial dump
python scripts/initial_dump_complete.py
```

**What happens:**
1. Loads all existing orders from MySQL → ClickHouse
2. Loads all order_logs (excluding status_id=4) from MySQL → ClickHouse
3. Creates checkpoint file with last processed IDs
4. Marks initial dump as completed

**Monitor progress:**
```bash
# In another terminal, watch the logs
tail -f logs/etl_$(date +%Y%m%d).log
```

**Expected duration:**
- 1,000 orders ≈ 10-30 seconds
- 100,000 orders ≈ 5-10 minutes
- 1,000,000 orders ≈ 30-60 minutes

**Verify data loaded:**
```bash
clickhouse-client --query="SELECT event_type, COUNT(*) FROM main_data.events_data GROUP BY event_type"
```

Expected output:
```
order_created           1000000
order_status_changed    2500000
```

## ⏰ Setting Up Automated Sync

After initial dump completes, set up the cron job:

```bash
# Make sure you're in the events_etl_pipeline directory
cd /opt/events_etl_pipeline

# Run cron setup
./setup_cron.sh
```

**What this does:**
- Creates a cron job that runs every 5 minutes
- Syncs new orders and order_logs automatically
- Logs all operations

**Verify cron job:**
```bash
# List cron jobs
crontab -l

# You should see:
# */5 * * * * cd /opt/events_etl_pipeline && /opt/events_etl_pipeline/venv/bin/python scripts/incremental_sync.py >> logs/cron_output.log 2>&1
```

**Monitor cron execution:**
```bash
# Watch cron output
tail -f logs/cron_output.log

# Watch ETL logs
tail -f logs/etl_$(date +%Y%m%d).log
```

## 🔍 Verification & Testing

### Test Manual Incremental Sync

Before relying on cron, test manually:

```bash
source venv/bin/activate
python scripts/incremental_sync.py
```

Expected output:
```
INCREMENTAL SYNC COMPLETED SUCCESSFULLY
Orders Synced: 0
Order Logs Synced: 0
Total Records: 0
```

(It's normal to see 0 if no new data exists)

### Insert Test Data

To verify the sync is working:

```bash
# In MySQL, create a test order
mysql -u root -p info_db -e "
INSERT INTO orders (customer_id, order_status_id, source_id, shipping_address_id, area_id, created_at)
VALUES (1, 5, 1, 1, 1, NOW());
"

# Wait for next sync (up to 5 minutes) or run manually
python scripts/incremental_sync.py

# Check ClickHouse
clickhouse-client --query="
SELECT order_id, event_type, event_timestamp 
FROM main_data.events_data 
ORDER BY event_id DESC 
LIMIT 5
"
```

### Monitor Checkpoint

```bash
# View current checkpoint
cat logs/checkpoint.json

# Pretty print
python -m json.tool logs/checkpoint.json
```

## 📈 Monitoring in Production

### Daily Monitoring

```bash
# Check today's sync activity
grep "COMPLETED SUCCESSFULLY" logs/etl_$(date +%Y%m%d).log

# Check for errors
cat logs/etl_errors_$(date +%Y%m%d).log

# Check cron execution
tail -100 logs/cron_output.log
```

### Weekly Monitoring

```bash
# Review checkpoint progress
cat logs/checkpoint.json

# Verify ClickHouse data integrity
clickhouse-client --query="
SELECT 
    event_type,
    COUNT(*) as total_events,
    MAX(event_timestamp) as last_event
FROM main_data.events_data
GROUP BY event_type
"
```

### Alerts to Set Up

Consider setting up alerts for:
- Cron job failures
- Error log size increasing
- Checkpoint not updating
- ClickHouse sync lag > 10 minutes

## 🔧 Common Operations

### Restart After Server Reboot

```bash
# Cron should start automatically
# Verify cron is running
sudo systemctl status cron

# Check cron jobs still exist
crontab -l

# If needed, manually run sync
cd /opt/events_etl_pipeline
source venv/bin/activate
python scripts/incremental_sync.py
```

### Update Configuration

```bash
# Edit config
nano config/config.py

# No need to restart - changes take effect on next run
# To apply immediately, run manual sync
python scripts/incremental_sync.py
```

### View Logs by Date

```bash
# View specific date
cat logs/etl_20260203.log

# View errors from specific date
cat logs/etl_errors_20260203.log

# Search for specific order_id in logs
grep "order_id.*12345" logs/etl_*.log
```

### Clean Old Logs

```bash
# Delete logs older than 30 days
find logs/ -name "etl_*.log" -mtime +30 -delete

# Archive logs
tar -czf logs_archive_$(date +%Y%m).tar.gz logs/etl_*.log
```

## 🆘 Troubleshooting

### Issue: Initial dump fails midway

**Solution:**
```bash
# Check checkpoint
cat logs/checkpoint.json

# Resume from checkpoint
python scripts/initial_dump_complete.py
# It will skip the completed part and continue
```

### Issue: Cron job not running

**Check cron service:**
```bash
sudo systemctl status cron
sudo systemctl start cron
```

**Check cron logs:**
```bash
grep CRON /var/log/syslog | tail -20
```

**Verify cron job exists:**
```bash
crontab -l
```

### Issue: Database connection errors

**Test connections:**
```bash
source venv/bin/activate
python diagnose.py
```

**Test MySQL manually:**
```bash
mysql -u root -p -h localhost info_db -e "SELECT 1"
```

**Test ClickHouse manually:**
```bash
clickhouse-client --query="SELECT 1"
```

### Issue: Duplicate data in ClickHouse

**Cause:** Running initial dump multiple times

**Solution:**
```bash
# Check if initial dump was completed
cat logs/checkpoint.json | grep initial_dump_completed

# If true and you have duplicates, you may need to truncate and re-run
clickhouse-client --query="TRUNCATE TABLE main_data.events_data"

# Reset checkpoint
rm logs/checkpoint.json

# Re-run initial dump
python scripts/initial_dump_complete.py
```

## 🔒 Security Best Practices

### File Permissions

```bash
# Restrict config file access
chmod 600 config/config.py

# Set appropriate ownership
chown -R your_user:your_group /opt/events_etl_pipeline
```

### Database Users

Create dedicated database users with minimal privileges:

**MySQL:**
```sql
CREATE USER 'etl_user'@'localhost' IDENTIFIED BY 'strong_password';
GRANT SELECT ON info_db.orders TO 'etl_user'@'localhost';
GRANT SELECT ON info_db.order_logs TO 'etl_user'@'localhost';
GRANT SELECT ON info_db.customers TO 'etl_user'@'localhost';
FLUSH PRIVILEGES;
```

**ClickHouse:**
```sql
CREATE USER etl_user IDENTIFIED WITH plaintext_password BY 'strong_password';
GRANT INSERT ON main_data.events_data TO etl_user;
GRANT SELECT ON main_data.events_data TO etl_user;
```

## 📞 Support & Maintenance

### Regular Maintenance Tasks

**Daily:**
- Review error logs
- Verify cron execution
- Check checkpoint updates

**Weekly:**
- Review sync statistics
- Verify data integrity
- Clean old logs (optional)

**Monthly:**
- Review disk space usage
- Update Python packages (if needed)
- Review and optimize ClickHouse table

### Getting Help

1. Check logs: `logs/etl_errors_*.log`
2. Run diagnostics: `python diagnose.py`
3. Review documentation: `README.md`
4. Check checkpoint: `cat logs/checkpoint.json`

## 📋 Uninstallation

If you need to remove the ETL pipeline:

```bash
# Stop cron job
crontab -e
# Delete the line containing incremental_sync.py

# Remove installation directory
rm -rf /opt/events_etl_pipeline

# Optional: Clean ClickHouse
clickhouse-client --query="DROP TABLE main_data.events_data"
```

---

## ✅ Installation Checklist

- [ ] Extracted files to `/opt/events_etl_pipeline`
- [ ] Ran `./setup.sh`
- [ ] Updated `config/config.py` with credentials
- [ ] Created ClickHouse table
- [ ] Ran `python diagnose.py` (all checks passed)
- [ ] Ran `python scripts/initial_dump_complete.py`
- [ ] Verified data in ClickHouse
- [ ] Set up cron job with `./setup_cron.sh`
- [ ] Verified cron job with `crontab -l`
- [ ] Monitored first few cron executions
- [ ] Documented credentials in secure location
- [ ] Set up monitoring/alerts (optional)

---

**Installation Complete!** 🎉

Your ETL pipeline is now running and will automatically sync data every 5 minutes.

**Last Updated:** February 2026  
**Version:** 1.0.0
