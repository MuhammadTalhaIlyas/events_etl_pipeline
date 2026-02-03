"""
Initial Dump Script for Orders
Performs one-time initial load of all orders from MySQL to ClickHouse
"""

import sys
import os

# Add parent directory to path
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.append(parent_dir)

from utils.db_connection import mysql_conn, clickhouse_conn
from utils.checkpoint import CheckpointManager
from utils.logger import logger
from utils.transformer import DataTransformer
from config.config import ETL_CONFIG


def initial_dump_orders():
    """
    Perform initial dump of all orders from MySQL to ClickHouse
    """
    logger.info("="*80)
    logger.info("STARTING INITIAL DUMP FOR ORDERS")
    logger.info("="*80)
    
    checkpoint_manager = CheckpointManager()
    
    # Check if initial dump already completed
    if checkpoint_manager.is_initial_dump_completed():
        logger.warning("Initial dump already completed. Use incremental script instead.")
        return False
    
    try:
        # Get MySQL connection
        mysql_connection = mysql_conn.get_connection()
        
        # Query to fetch all orders
        query = """
            SELECT 
                o.order_id,
                o.order_number,
                o.customer_id,
                o.order_status_id,
                o.order_type_id,
                o.segment_id,
                o.shipping_address_id,
                o.area_id,
                o.source_id,
                o.sub_source_id,
                o.route_id,
                o.agent_id,
                o.payment_method_id,
                o.grand_total,
                o.vat,
                o.delivery_fee,
                o.discount,
                o.wallet_amount,
                o.wallet_discount,
                o.wallet_cashback,
                o.is_cash_back,
                o.promocode_id,
                o.coupon_qty,
                o.qitaf_rewardpoints,
                o.delivery_date,
                o.delivery_time,
                o.delivery_type,
                o.country_id,
                o.new_customer_foc,
                o.device_type,
                o.fulfilment_id,
                o.corporate_invoice_data_id,
                o.created_at,
                o.updated_at,
                o.is_favourite
            FROM orders o
            WHERE o.status = 1
            ORDER BY o.order_id ASC
        """
        
        logger.info("Fetching orders from MySQL...")
        
        # Process in batches
        batch_size = ETL_CONFIG['batch_size']
        total_processed = 0
        batch_num = 0
        last_order_id = 0
        
        with mysql_connection.cursor() as cursor:
            cursor.execute(query)
            
            while True:
                batch = cursor.fetchmany(batch_size)
                if not batch:
                    break
                
                batch_num += 1
                logger.info(f"Processing batch {batch_num} with {len(batch)} orders...")
                
                # Transform data
                transformed_data = []
                for order in batch:
                    try:
                        transformed_row = DataTransformer.transform_order_to_event(
                            order, 
                            event_type='order_created'
                        )
                        transformed_data.append(transformed_row)
                        last_order_id = order['order_id']
                    except Exception as e:
                        logger.error(f"Error transforming order {order.get('order_id')}: {str(e)}")
                        continue
                
                # Insert into ClickHouse
                if transformed_data:
                    try:
                        clickhouse_conn.insert_batch(
                            'events_data',
                            transformed_data,
                            DataTransformer.get_column_names()
                        )
                        total_processed += len(transformed_data)
                        logger.info(f"Batch {batch_num} inserted successfully. Total processed: {total_processed}")
                    except Exception as e:
                        logger.error(f"Error inserting batch {batch_num}: {str(e)}")
                        raise
        
        # Update checkpoint
        checkpoint_manager.update_order_checkpoint(last_order_id, total_processed)
        checkpoint_manager.save_checkpoints()
        
        logger.info("="*80)
        logger.info(f"INITIAL DUMP COMPLETED SUCCESSFULLY")
        logger.info(f"Total Orders Processed: {total_processed}")
        logger.info(f"Last Order ID: {last_order_id}")
        logger.info("="*80)
        
        return True
        
    except Exception as e:
        logger.error(f"Initial dump failed: {str(e)}")
        raise
    finally:
        mysql_conn.close()


if __name__ == "__main__":
    try:
        success = initial_dump_orders()
        if success:
            logger.info("Initial orders dump completed successfully")
        else:
            logger.warning("Initial orders dump skipped")
    except Exception as e:
        logger.error(f"Fatal error in initial dump: {str(e)}")
        sys.exit(1)