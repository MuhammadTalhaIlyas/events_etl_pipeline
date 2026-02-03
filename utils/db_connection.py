"""
Database Connection Utilities
Handles MySQL and ClickHouse connections
"""

import pymysql
from clickhouse_driver import Client
from config.config import MYSQL_CONFIG, CH_CONFIG
from utils.logger import logger


class MySQLConnection:
    """MySQL database connection manager"""
    
    def __init__(self):
        """Initialize MySQL connection"""
        self.connection = None
        self.config = MYSQL_CONFIG
    
    def connect(self):
        """Establish MySQL connection"""
        try:
            self.connection = pymysql.connect(
                host=self.config['host'],
                user=self.config['user'],
                password=self.config['password'],
                database=self.config['database'],
                port=self.config.get('port', 3306),
                cursorclass=pymysql.cursors.DictCursor,
                charset='utf8mb4'
            )
            logger.info("MySQL connection established successfully")
            return self.connection
        except Exception as e:
            logger.error(f"Failed to connect to MySQL: {str(e)}")
            raise
    
    def get_connection(self):
        """Get active MySQL connection"""
        if self.connection is None or not self._is_connected():
            return self.connect()
        return self.connection
    
    def _is_connected(self):
        """Check if connection is active"""
        try:
            self.connection.ping(reconnect=True)
            return True
        except:
            return False
    
    def close(self):
        """Close MySQL connection"""
        if self.connection:
            self.connection.close()
            logger.info("MySQL connection closed")
    
    def execute_query(self, query, params=None):
        """
        Execute a SELECT query and return results
        
        Args:
            query: SQL query string
            params: Query parameters (optional)
            
        Returns:
            List of dictionaries containing query results
        """
        try:
            connection = self.get_connection()
            with connection.cursor() as cursor:
                cursor.execute(query, params)
                results = cursor.fetchall()
            return results
        except Exception as e:
            logger.error(f"Error executing MySQL query: {str(e)}")
            raise
    
    def execute_query_batch(self, query, batch_size=1000):
        """
        Execute query and yield results in batches
        
        Args:
            query: SQL query string
            batch_size: Number of records per batch
            
        Yields:
            Batches of query results
        """
        try:
            connection = self.get_connection()
            with connection.cursor() as cursor:
                cursor.execute(query)
                while True:
                    batch = cursor.fetchmany(batch_size)
                    if not batch:
                        break
                    yield batch
        except Exception as e:
            logger.error(f"Error executing MySQL batch query: {str(e)}")
            raise


class ClickHouseConnection:
    """ClickHouse database connection manager"""
    
    def __init__(self):
        """Initialize ClickHouse connection"""
        self.client = None
        self.config = CH_CONFIG
    
    def connect(self):
        """Establish ClickHouse connection"""
        try:
            self.client = Client(
                host=self.config['host'],
                port=self.config.get('port', 9000),
                user=self.config.get('username', 'default'),
                password=self.config.get('password', ''),
                database=self.config['database']
            )
            # Test connection
            self.client.execute('SELECT 1')
            logger.info("ClickHouse connection established successfully")
            return self.client
        except Exception as e:
            logger.error(f"Failed to connect to ClickHouse: {str(e)}")
            raise
    
    def get_client(self):
        """Get ClickHouse client"""
        if self.client is None:
            return self.connect()
        return self.client
    
    def execute(self, query, params=None):
        """
        Execute ClickHouse query
        
        Args:
            query: SQL query string
            params: Query parameters (optional)
            
        Returns:
            Query results
        """
        try:
            client = self.get_client()
            return client.execute(query, params)
        except Exception as e:
            logger.error(f"Error executing ClickHouse query: {str(e)}")
            raise
    
    def insert_batch(self, table_name, data, column_names):
        """
        Insert batch of data into ClickHouse
        
        Args:
            table_name: Target table name
            data: List of tuples/lists containing row data
            column_names: List of column names
            
        Returns:
            Number of rows inserted
        """
        try:
            client = self.get_client()
            
            if not data:
                logger.warning(f"No data to insert into {table_name}")
                return 0
            
            query = f"INSERT INTO {table_name} ({', '.join(column_names)}) VALUES"
            client.execute(query, data)
            
            rows_inserted = len(data)
            logger.info(f"Inserted {rows_inserted} rows into {table_name}")
            return rows_inserted
            
        except Exception as e:
            logger.error(f"Error inserting batch into ClickHouse table {table_name}: {str(e)}")
            raise
    
    def disconnect(self):
        """Disconnect from ClickHouse"""
        if self.client:
            self.client.disconnect()
            logger.info("ClickHouse connection closed")


# Singleton instances
mysql_conn = MySQLConnection()
clickhouse_conn = ClickHouseConnection()
