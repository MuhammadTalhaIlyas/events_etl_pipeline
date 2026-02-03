"""
Logging utility for Events ETL Pipeline
Provides consistent logging across all modules
"""

import logging
import os
from datetime import datetime
import sys

class ETLLogger:
    """Centralized logger for ETL operations"""
    
    def __init__(self, log_dir='logs', log_level=logging.INFO):
        """
        Initialize logger
        
        Args:
            log_dir: Directory to store log files
            log_level: Logging level (default: INFO)
        """
        self.log_dir = log_dir
        
        # Create log directory if it doesn't exist
        os.makedirs(log_dir, exist_ok=True)
        
        # Create logger
        self.logger = logging.getLogger('events_etl')
        self.logger.setLevel(log_level)
        
        # Prevent duplicate handlers
        if self.logger.handlers:
            self.logger.handlers.clear()
        
        # Create formatters
        detailed_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(log_level)
        console_handler.setFormatter(detailed_formatter)
        self.logger.addHandler(console_handler)
        
        # File handler - daily log file
        log_filename = f"etl_{datetime.now().strftime('%Y%m%d')}.log"
        log_filepath = os.path.join(log_dir, log_filename)
        file_handler = logging.FileHandler(log_filepath)
        file_handler.setLevel(log_level)
        file_handler.setFormatter(detailed_formatter)
        self.logger.addHandler(file_handler)
        
        # Error log file - separate file for errors
        error_log_filename = f"etl_errors_{datetime.now().strftime('%Y%m%d')}.log"
        error_log_filepath = os.path.join(log_dir, error_log_filename)
        error_handler = logging.FileHandler(error_log_filepath)
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(detailed_formatter)
        self.logger.addHandler(error_handler)
    
    def get_logger(self):
        """Get the logger instance"""
        return self.logger
    
    def info(self, message):
        """Log info message"""
        self.logger.info(message)
    
    def error(self, message):
        """Log error message"""
        self.logger.error(message)
    
    def warning(self, message):
        """Log warning message"""
        self.logger.warning(message)
    
    def debug(self, message):
        """Log debug message"""
        self.logger.debug(message)
    
    def log_etl_start(self, etl_type):
        """Log ETL process start"""
        self.logger.info(f"{'='*80}")
        self.logger.info(f"Starting {etl_type} ETL Process")
        self.logger.info(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        self.logger.info(f"{'='*80}")
    
    def log_etl_end(self, etl_type, success=True, records_processed=0):
        """Log ETL process end"""
        status = "COMPLETED SUCCESSFULLY" if success else "FAILED"
        self.logger.info(f"{'='*80}")
        self.logger.info(f"{etl_type} ETL Process {status}")
        self.logger.info(f"Records Processed: {records_processed}")
        self.logger.info(f"End Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        self.logger.info(f"{'='*80}")


# Create a global logger instance
etl_logger = ETLLogger()
logger = etl_logger.get_logger()
