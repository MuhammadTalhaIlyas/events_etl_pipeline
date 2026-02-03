"""
Initial Dump Script for Order Logs
Performs one-time initial load of all order_logs from MySQL to ClickHouse
Excludes order_status_id = 4 (Delivered status)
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
from config.config import ETL_CONFIG, EXCLUDED_ORDER_STATUS_IDS


def initial_dump_order_logs():
    """
    Perform initial dump of all order_logs from MySQL to ClickHouse
    Skips order_status_id = 4 (Delivered)
    """
    logger.info("="*80)
    logger.info("STARTING INITIAL DUMP FOR ORDER LOGS")
    logger.info("="*80)
    
    checkpoint_manager = CheckpointManager()
    
    # Check if initial dump already completed
    if checkpoint_manager.is_initial_dump_completed():
        logger.warning("Initial dump already completed. Use incremental script instead.")
        return False
    
    try:
        # Get MySQL connection
        mysql_connection = mysql_conn.get_connection()
        
        # Build exclusion clause
        excluded_status_str = ','.join(map(str, EXCLUDED_ORDER_STATUS_IDS))
        
        # Query to fetch all order_logs (excluding status_id = 4)
        query = f"""
            SELECT 
                ol.order_log_id,
                ol.order_id,
                ol.order_status_id,
                ol.created_at,
                o.order_number,
                o.customer_id,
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
                o.created_at as order_created_at,
                o.updated_at as order_updated_at,
                o.is_favourite
            FROM order_logs ol
            INNER JOIN orders o ON ol.order_id = o.order_id
            WHERE ol.status = 1 
            AND ol.order_status_id NOT IN ({excluded_status_str})
            ORDER BY ol.order_log_id ASC
        """
        
        logger.info(f"Fetching order_logs from MySQL (excluding status_ids: {excluded_status_str})...")
        
        # Process in batches
        batch_size = ETL_CONFIG['batch_size']
        total_processed = 0
        batch_num = 0
        last_order_log_id = 0
        
        with mysql_connection.cursor() as cursor:
            cursor.execute(query)
            
            while True:
                batch = cursor.fetchmany(batch_size)
                if not batch:
                    break
                
                batch_num += 1
                logger.info(f"Processing batch {batch_num} with {len(batch)} order logs...")
                
                # Transform data
                transformed_data = []
                for order_log in batch:
                    try:
                        # Prepare order data dict from joined result
                        order_data = {
                            'order_id': order_log['order_id'],
                            'order_number': order_log['order_number'],
                            'customer_id': order_log['customer_id'],
                            'order_type_id': order_log['order_type_id'],
                            'segment_id': order_log['segment_id'],
                            'shipping_address_id': order_log['shipping_address_id'],
                            'area_id': order_log['area_id'],
                            'source_id': order_log['source_id'],
                            'sub_source_id': order_log['sub_source_id'],
                            'route_id': order_log['route_id'],
                            'agent_id': order_log['agent_id'],
                            'payment_method_id': order_log['payment_method_id'],
                            'grand_total': order_log['grand_total'],
                            'vat': order_log['vat'],
                            'delivery_fee': order_log['delivery_fee'],
                            'discount': order_log['discount'],
                            'wallet_amount': order_log['wallet_amount'],
                            'wallet_discount': order_log['wallet_discount'],
                            'wallet_cashback': order_log['wallet_cashback'],
                            'is_cash_back': order_log['is_cash_back'],
                            'promocode_id': order_log['promocode_id'],
                            'coupon_qty': order_log['coupon_qty'],
                            'qitaf_rewardpoints': order_log['qitaf_rewardpoints'],
                            'delivery_date': order_log['delivery_date'],
                            'delivery_time': order_log['delivery_time'],
                            'delivery_type': order_log['delivery_type'],
                            'country_id': order_log['country_id'],
                            'new_customer_foc': order_log['new_customer_foc'],
                            'device_type': order_log['device_type'],
                            'fulfilment_id': order_log['fulfilment_id'],
                            'corporate_invoice_data_id': order_log['corporate_invoice_data_id'],
                            'created_at': order_log['order_created_at'],
                            'updated_at': order_log['order_updated_at'],
                            'is_favourite': order_log['is_favourite']
                        }
                        
                        transformed_row = DataTransformer.transform_order_log_to_event(
                            order_log, 
                            order_data,
                            event_type='order_status_changed'
                        )
                        transformed_data.append(transformed_row)
                        last_order_log_id = order_log['order_log_id']
                    except Exception as e:
                        logger.error(f"Error transforming order_log {order_log.get('order_log_id')}: {str(e)}")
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
        checkpoint_manager.update_order_log_checkpoint(last_order_log_id, total_processed)
        checkpoint_manager.save_checkpoints()
        
        logger.info("="*80)
        logger.info(f"INITIAL DUMP FOR ORDER LOGS COMPLETED SUCCESSFULLY")
        logger.info(f"Total Order Logs Processed: {total_processed}")
        logger.info(f"Last Order Log ID: {last_order_log_id}")
        logger.info(f"Excluded Status IDs: {excluded_status_str}")
        logger.info("="*80)
        
        return True
        
    except Exception as e:
        logger.error(f"Initial dump for order logs failed: {str(e)}")
        raise
    finally:
        mysql_conn.close()


if __name__ == "__main__":
    try:
        success = initial_dump_order_logs()
        if success:
            logger.info("Initial order logs dump completed successfully")
        else:
            logger.warning("Initial order logs dump skipped")
    except Exception as e:
        logger.error(f"Fatal error in initial dump: {str(e)}")
        sys.exit(1)