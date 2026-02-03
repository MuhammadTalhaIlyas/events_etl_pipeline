# Events ETL Pipeline - Project Summary

## 🎯 Project Overview

A complete, production-ready ETL pipeline that synchronizes order and order status data from MySQL to ClickHouse for real-time analytics.

**Created:** February 2026  
**Version:** 1.0.0  
**Status:** Ready for Production

---

## 📊 What This Pipeline Does

### Data Sources (MySQL)
- **Database:** `info_db`
- **Tables:** `orders`, `order_logs`, `customers`
- **Records:** Millions of orders and status changes

### Data Destination (ClickHouse)
- **Database:** `main_data`
- **Table:** `events_data`
- **Purpose:** Fast analytics and reporting

### ETL Flow

```
┌─────────────────────────────────────────────────────────────┐
│                     INITIAL DUMP (One-Time)                  │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  MySQL: info_db.orders                                      │
│  │                                                            │
│  ├─→ Extract all orders (WHERE status=1)                    │
│  ├─→ Transform to events format                             │
│  └─→ Load to ClickHouse.events_data                         │
│       event_type = 'order_created'                          │
│                                                              │
│  MySQL: info_db.order_logs                                  │
│  │                                                            │
│  ├─→ Extract all logs (WHERE status=1 AND                   │
│  │    order_status_id NOT IN (4))                           │
│  ├─→ Join with orders table for full data                   │
│  ├─→ Transform to events format                             │
│  └─→ Load to ClickHouse.events_data                         │
│       event_type = 'order_status_changed'                   │
│                                                              │
│  Result: Complete historical data loaded                     │
│          Checkpoint created with last IDs                    │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│              INCREMENTAL SYNC (Every 5 Minutes)              │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  1. Check checkpoint for last processed IDs                  │
│                                                              │
│  2. Sync New Orders                                          │
│     MySQL: SELECT * FROM orders                              │
│            WHERE order_id > {last_order_id}                  │
│     ↓                                                         │
│     Transform & Load to ClickHouse                           │
│                                                              │
│  3. Sync New Order Logs                                      │
│     MySQL: SELECT * FROM order_logs                          │
│            WHERE order_log_id > {last_order_log_id}          │
│            AND order_status_id NOT IN (4)                    │
│     ↓                                                         │
│     Transform & Load to ClickHouse                           │
│                                                              │
│  4. Update checkpoint with new IDs                           │
│                                                              │
│  5. Log results and complete                                 │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔑 Key Features

### 1. Intelligent Checkpoint System
- Tracks last processed `order_id` and `order_log_id`
- Enables automatic recovery from failures
- Stored in JSON format: `logs/checkpoint.json`

**Example checkpoint:**
```json
{
    "orders": {
        "last_order_id": 7463007,
        "total_records_processed": 5000000
    },
    "order_logs": {
        "last_order_log_id": 6351061,
        "total_records_processed": 3000000
    },
    "last_successful_run": "2026-02-03 15:30:00"
}
```

### 2. Status-Based Filtering
- **Excludes** order_status_id = 4 (Delivered) from order_logs
- **Includes** all other statuses: Confirmed, Shipped, Placed, Canceled, etc.
- Configurable via `EXCLUDED_ORDER_STATUS_IDS` in config

### 3. Comprehensive Logging
- **Daily logs:** `etl_YYYYMMDD.log` - All operations
- **Error logs:** `etl_errors_YYYYMMDD.log` - Only errors
- **Cron output:** `cron_output.log` - Scheduled runs
- **Format:** Timestamp, level, message

### 4. Batch Processing
- Default batch size: 1,000 records
- Optimized for memory and performance
- Configurable in `config/config.py`

### 5. Data Transformation
- Maps MySQL columns to ClickHouse schema
- Handles NULL values appropriately
- Converts data types (decimals, dates, etc.)
- Joins with customers table for enrichment

---

## 📁 Project Structure Explained

```
events_etl_pipeline/
│
├── config/                          # Configuration
│   └── config.py                    # DB credentials, ETL settings
│
├── utils/                           # Utility modules
│   ├── logger.py                    # Logging system
│   ├── checkpoint.py                # Progress tracking
│   ├── db_connection.py            # MySQL & ClickHouse connections
│   └── transformer.py              # Data transformation logic
│
├── scripts/                         # ETL scripts
│   ├── initial_dump_orders.py      # Initial orders load
│   ├── initial_dump_order_logs.py  # Initial logs load
│   ├── initial_dump_complete.py    # Orchestrates both dumps
│   └── incremental_sync.py         # Scheduled incremental sync
│
├── sql/                            # SQL scripts
│   └── clickhouse_schema.sql       # ClickHouse table DDL
│
├── logs/                           # Logs (auto-created)
│   ├── checkpoint.json             # Progress tracking
│   ├── etl_*.log                  # Daily logs
│   └── etl_errors_*.log           # Error logs
│
├── setup.sh                        # Installation script
├── setup_cron.sh                   # Cron job setup
├── diagnose.py                     # Diagnostic tool
│
└── Documentation
    ├── README.md                   # Full documentation
    ├── QUICKSTART.md              # Quick start guide
    ├── INSTALLATION_GUIDE.md      # Detailed installation
    └── ORDER_STATUS_REFERENCE.md  # Status ID reference
```

---

## 🗄️ Database Schema

### ClickHouse: events_data Table

**60+ columns** capturing comprehensive order information:

**Core Event Fields:**
- `event_id` - Unique event identifier
- `event_type` - 'order_created' or 'order_status_changed'
- `event_timestamp` - When the event occurred

**Order Information:**
- `order_id`, `order_number`, `order_status_id`
- `customer_id`, `segment_id`, `customer_type`

**Financial Fields:**
- `grand_total`, `vat`, `delivery_fee`, `discount`
- `wallet_amount`, `wallet_discount`, `wallet_cashback`

**Location & Delivery:**
- `country_id`, `city_id`, `area_id`, `address_id`
- `delivery_date`, `delivery_time`, `delivery_type`

**Source & Attribution:**
- `source_id`, `channel_id`, `device_type`
- `agent_id`, `route_id`, `store_id`

**And many more...**

**Table Properties:**
- **Engine:** MergeTree
- **Order By:** (order_id, event_timestamp)
- **Partition:** By month (YYYYMM)
- **Optimized for:** Fast analytical queries

---

## ⚙️ Configuration Reference

### MySQL Connection
```python
MYSQL_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'info_db',
    'port': 3306
}
```

### ClickHouse Connection
```python
CH_CONFIG = {
    'host': 'localhost',
    'port': 8123,                    # HTTP port (9000 for native)
    'username': 'default',
    'password': '',
    'database': 'main_data'
}
```

### ETL Settings
```python
ETL_CONFIG = {
    'batch_size': 1000,              # Records per batch
    'log_dir': 'logs',
    'checkpoint_file': 'logs/checkpoint.json',
    'cron_interval_minutes': 5
}

EXCLUDED_ORDER_STATUS_IDS = [4]      # Delivered status
```

---

## 🚀 Deployment Workflow

### 1. Initial Setup (One Time)
```bash
./setup.sh                           # Install dependencies
nano config/config.py                # Configure databases
clickhouse-client < sql/clickhouse_schema.sql  # Create table
python diagnose.py                   # Verify setup
```

### 2. Initial Data Load (One Time)
```bash
source venv/bin/activate
python scripts/initial_dump_complete.py
# Wait for completion (varies by data size)
```

### 3. Automated Sync Setup (One Time)
```bash
./setup_cron.sh                      # Set up cron job
crontab -l                          # Verify
```

### 4. Ongoing Operations (Automated)
- Cron runs every 5 minutes automatically
- Syncs new orders and status changes
- Logs all operations
- Updates checkpoint

---

## 📊 Expected Performance

### Initial Dump
| Records | Estimated Time | Notes |
|---------|---------------|--------|
| 10,000 | 10-30 sec | Very fast |
| 100,000 | 1-2 min | Fast |
| 1,000,000 | 10-20 min | Normal |
| 5,000,000 | 30-60 min | Large dataset |

*Times vary based on server specs and network*

### Incremental Sync (every 5 min)
| New Records | Processing Time |
|-------------|----------------|
| 0-100 | < 5 seconds |
| 100-1,000 | 5-15 seconds |
| 1,000+ | 15-60 seconds |

### ClickHouse Query Performance
- Simple counts: < 100ms
- Aggregations: 100-500ms
- Complex joins: 500ms-2s

---

## 🔍 Monitoring & Maintenance

### Daily Tasks
```bash
# Check errors
cat logs/etl_errors_$(date +%Y%m%d).log

# Verify sync is running
tail logs/cron_output.log

# Check checkpoint
cat logs/checkpoint.json
```

### Weekly Tasks
```bash
# Verify data integrity
clickhouse-client --query="SELECT COUNT(*) FROM main_data.events_data"

# Review logs
grep ERROR logs/etl_*.log

# Check disk space
df -h
```

### Monthly Tasks
- Archive old logs
- Review and optimize queries
- Update documentation
- Verify backup procedures

---

## 🛡️ Error Handling & Recovery

### Automatic Recovery
- Checkpoints save after each successful batch
- Next run resumes from last checkpoint
- No data loss or duplication

### Manual Recovery
```bash
# View last successful state
cat logs/checkpoint.json

# If needed, manually adjust checkpoint
nano logs/checkpoint.json

# Re-run sync
python scripts/incremental_sync.py
```

### Common Issues & Solutions

**Database Connection Lost:**
- Automatic reconnection on next run
- Check database service status
- Verify credentials

**Duplicate Data:**
- Caused by running initial dump multiple times
- Solution: Truncate table and reset checkpoint

**Missing Records:**
- Check exclusion rules (status_id = 4)
- Verify checkpoint values
- Check MySQL query conditions

---

## 📈 Use Cases & Analytics

### What You Can Analyze

**Order Analytics:**
- Total orders by date/time
- Order value trends
- Customer segments
- Geographic distribution

**Status Change Analytics:**
- Order lifecycle timing
- Cancellation rates
- Shipping performance
- On-hold analysis

**Customer Behavior:**
- First-time vs repeat customers
- Order frequency
- Average order value
- Payment methods

**Operational Metrics:**
- Order processing time
- Status change frequency
- Delivery performance
- Agent performance

### Example Queries

**Daily Orders:**
```sql
SELECT 
    toDate(event_timestamp) as date,
    COUNT(*) as orders,
    SUM(grand_total) as revenue
FROM events_data
WHERE event_type = 'order_created'
GROUP BY date
ORDER BY date DESC
LIMIT 30
```

**Order Status Distribution:**
```sql
SELECT 
    order_status_id,
    COUNT(*) as changes
FROM events_data
WHERE event_type = 'order_status_changed'
GROUP BY order_status_id
ORDER BY changes DESC
```

**Customer Segmentation:**
```sql
SELECT 
    segment_id,
    COUNT(DISTINCT customer_id) as customers,
    COUNT(*) as orders,
    AVG(grand_total) as avg_order_value
FROM events_data
WHERE event_type = 'order_created'
GROUP BY segment_id
```

---

## 🎓 Technical Details

### Technologies Used
- **Python 3.8+** - ETL logic
- **PyMySQL** - MySQL connectivity
- **clickhouse-driver** - ClickHouse connectivity
- **JSON** - Checkpoint storage
- **Cron** - Scheduling
- **Bash** - Setup scripts

### Design Patterns
- **Singleton Pattern** - Database connections
- **Factory Pattern** - Data transformation
- **Strategy Pattern** - Logging
- **Observer Pattern** - Checkpoint management

### Best Practices Implemented
✅ Modular code structure  
✅ Comprehensive error handling  
✅ Detailed logging  
✅ Configuration management  
✅ Checkpoint-based recovery  
✅ Batch processing  
✅ Documentation  
✅ Testing utilities  

---

## 📞 Support & Documentation

### Documentation Files
1. **README.md** - Complete documentation
2. **QUICKSTART.md** - 5-minute quick start
3. **INSTALLATION_GUIDE.md** - Detailed installation
4. **ORDER_STATUS_REFERENCE.md** - Status ID guide
5. **This file** - Project summary

### Getting Help
1. Read documentation
2. Run diagnostic: `python diagnose.py`
3. Check logs: `logs/etl_errors_*.log`
4. Review checkpoint: `cat logs/checkpoint.json`

---

## ✅ Production Readiness Checklist

- [x] Complete code implementation
- [x] Error handling
- [x] Comprehensive logging
- [x] Checkpoint system
- [x] Batch processing
- [x] Configuration management
- [x] Installation scripts
- [x] Diagnostic tools
- [x] Full documentation
- [x] Testing procedures
- [x] Monitoring guidance
- [x] Recovery procedures
- [x] Security considerations
- [x] Performance optimization

---

## 🎉 Summary

This is a **complete, production-ready ETL pipeline** that:

✅ Syncs millions of records efficiently  
✅ Runs automatically every 5 minutes  
✅ Tracks progress with checkpoints  
✅ Recovers from failures automatically  
✅ Logs everything comprehensively  
✅ Excludes delivered status as required  
✅ Includes complete documentation  
✅ Provides diagnostic tools  
✅ Follows best practices  

**Ready to deploy and use immediately!**

---

**Project Created By:** Claude (Anthropic)  
**Date:** February 3, 2026  
**Version:** 1.0.0  
**Status:** Production Ready ✅
