"""
Configuration file for Events ETL System
MySQL and ClickHouse connection settings
"""

# MySQL Configuration
MYSQL_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',  # Update if you have a password
    'database': 'info_db',
    'port': 3306
}

# ClickHouse Configuration
CH_CONFIG = {
    'host': 'localhost',
    'port': 9000,
    'username': 'default',
    'password': '',  # Update if you have a password
    'database': 'main_data'
}

# ETL Configuration
ETL_CONFIG = {
    'batch_size': 1000,  # Number of records to process in each batch
    'log_dir': 'logs',
    'checkpoint_file': 'logs/checkpoint.json',
    'cron_interval_minutes': 5
}

# Excluded order status IDs (status_id = 4 will be skipped for order_logs)
EXCLUDED_ORDER_STATUS_IDS = [4]  # 4 = Delivered status
