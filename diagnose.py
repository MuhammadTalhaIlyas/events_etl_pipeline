#!/usr/bin/env python3
"""
Diagnostic Script for Events ETL Pipeline
Tests database connections and verifies setup
"""

import sys
import os

# Get the directory where this script is located
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(current_dir)

from config.config import MYSQL_CONFIG, CH_CONFIG, ETL_CONFIG
from utils.logger import logger
from utils.checkpoint import CheckpointManager
import pymysql
from clickhouse_driver import Client


def test_mysql_connection():
    """Test MySQL connection"""
    logger.info("Testing MySQL connection...")
    try:
        conn = pymysql.connect(
            host=MYSQL_CONFIG['host'],
            user=MYSQL_CONFIG['user'],
            password=MYSQL_CONFIG['password'],
            database=MYSQL_CONFIG['database'],
            port=MYSQL_CONFIG.get('port', 3306)
        )
        
        with conn.cursor() as cursor:
            cursor.execute("SELECT VERSION()")
            version = cursor.fetchone()
            logger.info(f"✅ MySQL connection successful! Version: {version[0]}")
            
            # Test tables exist
            cursor.execute("SHOW TABLES LIKE 'orders'")
            if cursor.fetchone():
                logger.info("✅ 'orders' table found")
            else:
                logger.error("❌ 'orders' table not found")
            
            cursor.execute("SHOW TABLES LIKE 'order_logs'")
            if cursor.fetchone():
                logger.info("✅ 'order_logs' table found")
            else:
                logger.error("❌ 'order_logs' table not found")
            
            cursor.execute("SHOW TABLES LIKE 'customers'")
            if cursor.fetchone():
                logger.info("✅ 'customers' table found")
            else:
                logger.warning("⚠️  'customers' table not found")
            
            # Count records
            cursor.execute("SELECT COUNT(*) FROM orders WHERE status = 1")
            order_count = cursor.fetchone()[0]
            logger.info(f"📊 Active orders count: {order_count:,}")
            
            cursor.execute("SELECT COUNT(*) FROM order_logs WHERE status = 1")
            log_count = cursor.fetchone()[0]
            logger.info(f"📊 Active order_logs count: {log_count:,}")
        
        conn.close()
        return True
        
    except Exception as e:
        logger.error(f"❌ MySQL connection failed: {str(e)}")
        return False


def test_clickhouse_connection():
    """Test ClickHouse connection"""
    logger.info("\nTesting ClickHouse connection...")
    try:
        client = Client(
            host=CH_CONFIG['host'],
            port=CH_CONFIG.get('port', 9000),
            user=CH_CONFIG.get('username', 'default'),
            password=CH_CONFIG.get('password', ''),
            database=CH_CONFIG['database']
        )
        
        version = client.execute('SELECT version()')[0][0]
        logger.info(f"✅ ClickHouse connection successful! Version: {version}")
        
        # Check if database exists
        db_check = client.execute(f"EXISTS DATABASE {CH_CONFIG['database']}")
        if db_check[0][0] == 1:
            logger.info(f"✅ Database '{CH_CONFIG['database']}' exists")
        else:
            logger.error(f"❌ Database '{CH_CONFIG['database']}' not found")
            return False
        
        # Check if table exists
        table_check = client.execute(
            f"EXISTS TABLE {CH_CONFIG['database']}.events_data"
        )
        if table_check[0][0] == 1:
            logger.info("✅ Table 'events_data' exists")
            
            # Count records
            count = client.execute('SELECT COUNT(*) FROM events_data')[0][0]
            logger.info(f"📊 Current records in events_data: {count:,}")
            
            # Count by event type
            results = client.execute(
                'SELECT event_type, COUNT(*) as cnt FROM events_data GROUP BY event_type'
            )
            if results:
                logger.info("📊 Records by event type:")
                for event_type, cnt in results:
                    logger.info(f"   - {event_type}: {cnt:,}")
        else:
            logger.error("❌ Table 'events_data' not found")
            logger.info("   Run: clickhouse-client < sql/clickhouse_schema.sql")
            return False
        
        client.disconnect()
        return True
        
    except Exception as e:
        logger.error(f"❌ ClickHouse connection failed: {str(e)}")
        return False


def check_checkpoint():
    """Check checkpoint status"""
    logger.info("\nChecking checkpoint status...")
    try:
        checkpoint_manager = CheckpointManager()
        checkpoint_manager.print_checkpoint_summary()
        return True
    except Exception as e:
        logger.error(f"❌ Error reading checkpoint: {str(e)}")
        return False


def check_python_packages():
    """Check if required Python packages are installed"""
    logger.info("\nChecking Python packages...")
    packages = {
        'pymysql': 'MySQL connector',
        'clickhouse_driver': 'ClickHouse connector'
    }
    
    all_ok = True
    for package, description in packages.items():
        try:
            __import__(package)
            logger.info(f"✅ {package} ({description}) - installed")
        except ImportError:
            logger.error(f"❌ {package} ({description}) - NOT installed")
            all_ok = False
    
    return all_ok


def check_file_structure():
    """Check if all required files exist"""
    logger.info("\nChecking file structure...")
    
    required_files = [
        'config/config.py',
        'utils/logger.py',
        'utils/checkpoint.py',
        'utils/db_connection.py',
        'utils/transformer.py',
        'scripts/initial_dump_complete.py',
        'scripts/incremental_sync.py',
        'sql/clickhouse_schema.sql',
        'requirements.txt'
    ]
    
    all_ok = True
    base_dir = current_dir  # Use current directory
    
    for file_path in required_files:
        full_path = os.path.join(base_dir, file_path)
        if os.path.exists(full_path):
            logger.info(f"✅ {file_path}")
        else:
            logger.error(f"❌ {file_path} - NOT FOUND")
            all_ok = False
    
    # Check if logs directory exists
    logs_dir = os.path.join(base_dir, 'logs')
    if os.path.exists(logs_dir):
        logger.info(f"✅ logs/ directory exists")
    else:
        logger.warning(f"⚠️  logs/ directory not found (will be created automatically)")
    
    return all_ok


def main():
    """Run all diagnostic checks"""
    logger.info("="*100)
    logger.info("EVENTS ETL PIPELINE - DIAGNOSTIC CHECK")
    logger.info(f"Working Directory: {current_dir}")
    logger.info("="*100)
    
    results = {
        'File Structure': check_file_structure(),
        'Python Packages': check_python_packages(),
        'MySQL Connection': test_mysql_connection(),
        'ClickHouse Connection': test_clickhouse_connection(),
        'Checkpoint Status': check_checkpoint()
    }
    
    # Summary
    logger.info("\n" + "="*100)
    logger.info("DIAGNOSTIC SUMMARY")
    logger.info("="*100)
    
    all_passed = True
    for check_name, result in results.items():
        status = "✅ PASSED" if result else "❌ FAILED"
        logger.info(f"{check_name}: {status}")
        if not result:
            all_passed = False
    
    logger.info("="*100)
    
    if all_passed:
        logger.info("\n🎉 All checks passed! Your ETL pipeline is ready to use.")
        logger.info("\nNext steps:")
        logger.info("1. Run initial dump: python scripts/initial_dump_complete.py")
        logger.info("2. Setup cron job: ./setup_cron.sh")
    else:
        logger.error("\n⚠️  Some checks failed. Please fix the issues above before proceeding.")
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
