"""
Checkpoint Manager for ETL Pipeline
Tracks last processed IDs to enable incremental loading
"""

import json
import os
from datetime import datetime
from utils.logger import logger


class CheckpointManager:
    """Manages ETL checkpoints for incremental data loading"""
    
    def __init__(self, checkpoint_file='logs/checkpoint.json'):
        """
        Initialize checkpoint manager
        
        Args:
            checkpoint_file: Path to checkpoint JSON file
        """
        self.checkpoint_file = checkpoint_file
        self.checkpoints = self._load_checkpoints()
    
    def _load_checkpoints(self):
        """Load checkpoints from file"""
        if os.path.exists(self.checkpoint_file):
            try:
                with open(self.checkpoint_file, 'r') as f:
                    checkpoints = json.load(f)
                logger.info(f"Loaded checkpoints from {self.checkpoint_file}")
                return checkpoints
            except Exception as e:
                logger.error(f"Error loading checkpoints: {str(e)}")
                return self._get_default_checkpoints()
        else:
            logger.info("No checkpoint file found, starting with defaults")
            return self._get_default_checkpoints()
    
    def _get_default_checkpoints(self):
        """Get default checkpoint structure"""
        return {
            'orders': {
                'last_order_id': 0,
                'last_run_timestamp': None,
                'total_records_processed': 0
            },
            'order_logs': {
                'last_order_log_id': 0,
                'last_run_timestamp': None,
                'total_records_processed': 0
            },
            'initial_dump_completed': False,
            'last_successful_run': None
        }
    
    def save_checkpoints(self):
        """Save checkpoints to file"""
        try:
            # Ensure directory exists
            os.makedirs(os.path.dirname(self.checkpoint_file), exist_ok=True)
            
            # Add timestamp
            self.checkpoints['last_successful_run'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            # Save to file
            with open(self.checkpoint_file, 'w') as f:
                json.dump(self.checkpoints, indent=4, fp=f)
            
            logger.info(f"Checkpoints saved to {self.checkpoint_file}")
        except Exception as e:
            logger.error(f"Error saving checkpoints: {str(e)}")
            raise
    
    def get_last_order_id(self):
        """Get last processed order ID"""
        return self.checkpoints['orders']['last_order_id']
    
    def get_last_order_log_id(self):
        """Get last processed order_log ID"""
        return self.checkpoints['order_logs']['last_order_log_id']
    
    def update_order_checkpoint(self, last_order_id, records_processed):
        """
        Update order checkpoint
        
        Args:
            last_order_id: Last processed order ID
            records_processed: Number of records processed in this run
        """
        self.checkpoints['orders']['last_order_id'] = last_order_id
        self.checkpoints['orders']['last_run_timestamp'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        self.checkpoints['orders']['total_records_processed'] += records_processed
        
        logger.info(f"Updated order checkpoint: last_order_id={last_order_id}, "
                   f"records_processed={records_processed}")
    
    def update_order_log_checkpoint(self, last_order_log_id, records_processed):
        """
        Update order_log checkpoint
        
        Args:
            last_order_log_id: Last processed order_log ID
            records_processed: Number of records processed in this run
        """
        self.checkpoints['order_logs']['last_order_log_id'] = last_order_log_id
        self.checkpoints['order_logs']['last_run_timestamp'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        self.checkpoints['order_logs']['total_records_processed'] += records_processed
        
        logger.info(f"Updated order_log checkpoint: last_order_log_id={last_order_log_id}, "
                   f"records_processed={records_processed}")
    
    def mark_initial_dump_completed(self):
        """Mark initial dump as completed"""
        self.checkpoints['initial_dump_completed'] = True
        logger.info("Initial dump marked as completed")
    
    def is_initial_dump_completed(self):
        """Check if initial dump has been completed"""
        return self.checkpoints.get('initial_dump_completed', False)
    
    def get_checkpoint_summary(self):
        """Get summary of current checkpoints"""
        return {
            'Last Order ID': self.checkpoints['orders']['last_order_id'],
            'Last Order Log ID': self.checkpoints['order_logs']['last_order_log_id'],
            'Orders Processed': self.checkpoints['orders']['total_records_processed'],
            'Order Logs Processed': self.checkpoints['order_logs']['total_records_processed'],
            'Initial Dump Completed': self.checkpoints.get('initial_dump_completed', False),
            'Last Successful Run': self.checkpoints.get('last_successful_run', 'Never')
        }
    
    def print_checkpoint_summary(self):
        """Print checkpoint summary"""
        summary = self.get_checkpoint_summary()
        logger.info("="*80)
        logger.info("CHECKPOINT SUMMARY")
        logger.info("="*80)
        for key, value in summary.items():
            logger.info(f"{key}: {value}")
        logger.info("="*80)
