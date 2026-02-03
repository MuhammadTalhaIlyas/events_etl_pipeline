"""
Complete Initial Dump Script
Runs both orders and order_logs initial dumps
"""

import sys
import os

# Add parent directory to path
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.append(parent_dir)

from utils.checkpoint import CheckpointManager
from utils.logger import logger
from scripts.initial_dump_orders import initial_dump_orders
from scripts.initial_dump_order_logs import initial_dump_order_logs


def run_complete_initial_dump():
    """
    Run complete initial dump for both orders and order_logs
    """
    logger.info("="*100)
    logger.info("STARTING COMPLETE INITIAL DUMP")
    logger.info("="*100)
    
    checkpoint_manager = CheckpointManager()
    
    # Check if already completed
    if checkpoint_manager.is_initial_dump_completed():
        logger.warning("Initial dump has already been completed!")
        checkpoint_manager.print_checkpoint_summary()
        return
    
    try:
        # Step 1: Dump orders
        logger.info("\n" + "="*100)
        logger.info("STEP 1: DUMPING ORDERS")
        logger.info("="*100)
        orders_success = initial_dump_orders()
        
        if not orders_success:
            logger.error("Orders dump failed or was skipped")
            return
        
        # Step 2: Dump order_logs
        logger.info("\n" + "="*100)
        logger.info("STEP 2: DUMPING ORDER LOGS")
        logger.info("="*100)
        order_logs_success = initial_dump_order_logs()
        
        if not order_logs_success:
            logger.error("Order logs dump failed or was skipped")
            return
        
        # Mark initial dump as completed
        checkpoint_manager.mark_initial_dump_completed()
        checkpoint_manager.save_checkpoints()
        
        # Print summary
        logger.info("\n" + "="*100)
        logger.info("COMPLETE INITIAL DUMP FINISHED SUCCESSFULLY!")
        logger.info("="*100)
        checkpoint_manager.print_checkpoint_summary()
        
        logger.info("\n" + "="*100)
        logger.info("NEXT STEPS:")
        logger.info("1. Verify data in ClickHouse by running: clickhouse-client --query 'SELECT COUNT(*) FROM main_data.events_data'")
        logger.info("2. Set up the cron job to run incremental updates every 5 minutes")
        logger.info("3. Run: python scripts/incremental_sync.py to test incremental sync")
        logger.info("="*100)
        
    except Exception as e:
        logger.error(f"Complete initial dump failed: {str(e)}")
        raise


if __name__ == "__main__":
    try:
        run_complete_initial_dump()
    except Exception as e:
        logger.error(f"Fatal error: {str(e)}")
        sys.exit(1)
