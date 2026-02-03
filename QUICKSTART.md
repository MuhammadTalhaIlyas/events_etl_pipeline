# Quick Start Guide - Events ETL Pipeline

## 🚀 Get Started in 5 Minutes

### Step 1: Setup Environment (2 minutes)

```bash
cd events_etl_pipeline
./setup.sh
```

### Step 2: Configure Databases (1 minute)

Edit `config/config.py`:

```python
MYSQL_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'YOUR_PASSWORD',  # ← Change this
    'database': 'info_db',
}

CH_CONFIG = {
    'host': 'localhost',
    'password': 'YOUR_PASSWORD',  # ← Change this
    'database': 'main_data'
}
```

### Step 3: Create ClickHouse Table (30 seconds)

```bash
clickhouse-client < sql/clickhouse_schema.sql
```

### Step 4: Run Initial Dump (1 minute - varies by data size)

```bash
source venv/bin/activate
python scripts/initial_dump_complete.py
```

### Step 5: Setup Automated Sync (30 seconds)

```bash
./setup_cron.sh
```

## ✅ Verification

```bash
# Check ClickHouse data
clickhouse-client --query="SELECT COUNT(*) FROM main_data.events_data"

# Check cron job
crontab -l

# Monitor logs
tail -f logs/cron_output.log
```

## 🎯 What Happens Next?

- ✅ Every 5 minutes, new orders sync automatically
- ✅ Every 5 minutes, order status changes sync automatically  
- ✅ All operations are logged to `logs/` directory
- ✅ Progress is tracked in `logs/checkpoint.json`

## 📊 Understanding the Data Flow

```
MySQL → Initial Dump → ClickHouse (one-time)
   ↓
MySQL → Incremental Sync → ClickHouse (every 5 min)
```

### What Gets Synced?

1. **Orders Table** → All new orders as they're created
2. **Order Logs Table** → All status changes (except Delivered status)

### What's Excluded?

- Order logs with `order_status_id = 4` (Delivered status)
- Deleted/inactive records (`status = 0`)

## 🔍 Quick Commands

```bash
# View latest checkpoint
cat logs/checkpoint.json

# View today's logs
tail -f logs/etl_$(date +%Y%m%d).log

# View errors only
tail -f logs/etl_errors_$(date +%Y%m%d).log

# Test incremental sync manually
source venv/bin/activate
python scripts/incremental_sync.py

# Check ClickHouse records by event type
clickhouse-client --query="
SELECT event_type, COUNT(*) as count 
FROM main_data.events_data 
GROUP BY event_type
"
```

## 🆘 Need Help?

- **Full documentation**: See `README.md`
- **Logs location**: `logs/` directory
- **Configuration**: `config/config.py`
- **Checkpoint**: `logs/checkpoint.json`

## ⚠️ Important Notes

1. **Run initial dump ONLY ONCE** - It loads all historical data
2. **Check logs regularly** - Errors are logged to `logs/etl_errors_*.log`
3. **Backup checkpoint file** - Before making manual changes
4. **Monitor disk space** - Log files grow over time

---

That's it! Your ETL pipeline is now running automatically. 🎉
