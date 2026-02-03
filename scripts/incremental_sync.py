"""
Incremental Sync Script
Runs every 5 minutes to sync new orders and order_logs from MySQL to ClickHouse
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
from datetime import datetime


def sync_new_orders():
    """
    Sync new orders that have been created since last checkpoint
    """
    checkpoint_manager = CheckpointManager()
    last_order_id = checkpoint_manager.get_last_order_id()
    
    logger.info(f"Syncing orders from order_id > {last_order_id}")
    
    try:
        mysql_connection = mysql_conn.get_connection()
        
        # Query for new orders
        query = f"""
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
            WHERE o.order_id > {last_order_id}
            AND o.status = 1
            ORDER BY o.order_id ASC
        """
        
        with mysql_connection.cursor() as cursor:
            cursor.execute(query)
            new_orders = cursor.fetchall()
        
        if not new_orders:
            logger.info("No new orders to sync")
            return 0
        
        logger.info(f"Found {len(new_orders)} new orders to sync")
        
        # Transform and batch insert
        batch_size = ETL_CONFIG['batch_size']
        total_processed = 0
        last_processed_id = last_order_id
        
        for i in range(0, len(new_orders), batch_size):
            batch = new_orders[i:i + batch_size]
            
            # Transform data
            transformed_data = []
            for order in batch:
                try:
                    transformed_row = DataTransformer.transform_order_to_event(
                        order, 
                        event_type='order_created'
                    )
                    transformed_data.append(transformed_row)
                    last_processed_id = order['order_id']
                except Exception as e:
                    logger.error(f"Error transforming order {order.get('order_id')}: {str(e)}")
                    continue
            
            # Insert batch
            if transformed_data:
                try:
                    clickhouse_conn.insert_batch(
                        'events_data',
                        transformed_data,
                        DataTransformer.get_column_names()
                    )
                    total_processed += len(transformed_data)
                    logger.info(f"Inserted batch of {len(transformed_data)} orders")
                except Exception as e:
                    logger.error(f"Error inserting batch: {str(e)}")
                    raise
        
        # Update checkpoint
        checkpoint_manager.update_order_checkpoint(last_processed_id, total_processed)
        
        logger.info(f"Successfully synced {total_processed} new orders")
        return total_processed
        
    except Exception as e:
        logger.error(f"Error syncing new orders: {str(e)}")
        raise


def sync_new_order_logs():
    """
    Sync new order_logs that have been created since last checkpoint
    Excludes order_status_id = 4 (Delivered)
    """
    checkpoint_manager = CheckpointManager()
    last_order_log_id = checkpoint_manager.get_last_order_log_id()
    
    logger.info(f"Syncing order_logs from order_log_id > {last_order_log_id}")
    
    try:
        mysql_connection = mysql_conn.get_connection()
        
        # Build exclusion clause
        excluded_status_str = ','.join(map(str, EXCLUDED_ORDER_STATUS_IDS))
        
        # Query for new order_logs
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
            WHERE ol.order_log_id > {last_order_log_id}
            AND ol.status = 1
            AND ol.order_status_id NOT IN ({excluded_status_str})
            ORDER BY ol.order_log_id ASC
        """
        
        with mysql_connection.cursor() as cursor:
            cursor.execute(query)
            new_order_logs = cursor.fetchall()
        
        if not new_order_logs:
            logger.info("No new order_logs to sync")
            return 0
        
        logger.info(f"Found {len(new_order_logs)} new order_logs to sync")
        
        # Transform and batch insert
        batch_size = ETL_CONFIG['batch_size']
        total_processed = 0
        last_processed_id = last_order_log_id
        
        for i in range(0, len(new_order_logs), batch_size):
            batch = new_order_logs[i:i + batch_size]
            
            # Transform data
            transformed_data = []
            for order_log in batch:
                try:
                    # Prepare order data dict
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
                    last_processed_id = order_log['order_log_id']
                except Exception as e:
                    logger.error(f"Error transforming order_log {order_log.get('order_log_id')}: {str(e)}")
                    continue
            
            # Insert batch
            if transformed_data:
                try:
                    clickhouse_conn.insert_batch(
                        'events_data',
                        transformed_data,
                        DataTransformer.get_column_names()
                    )
                    total_processed += len(transformed_data)
                    logger.info(f"Inserted batch of {len(transformed_data)} order_logs")
                except Exception as e:
                    logger.error(f"Error inserting batch: {str(e)}")
                    raise
        
        # Update checkpoint
        checkpoint_manager.update_order_log_checkpoint(last_processed_id, total_processed)
        
        logger.info(f"Successfully synced {total_processed} new order_logs")
        return total_processed
        
    except Exception as e:
        logger.error(f"Error syncing new order_logs: {str(e)}")
        raise


def run_incremental_sync():
    """
    Run complete incremental sync for both orders and order_logs
    """
    checkpoint_manager = CheckpointManager()
    
    logger.info("="*100)
    logger.info("STARTING INCREMENTAL SYNC")
    logger.info(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("="*100)
    
    # Check if initial dump has been completed
    if not checkpoint_manager.is_initial_dump_completed():
        logger.error("Initial dump not completed! Please run initial_dump_complete.py first")
        return
    
    # Print current checkpoint status
    checkpoint_manager.print_checkpoint_summary()
    
    try:
        # Sync new orders
        logger.info("\n" + "-"*80)
        logger.info("SYNCING NEW ORDERS")
        logger.info("-"*80)
        orders_synced = sync_new_orders()
        
        # Sync new order_logs
        logger.info("\n" + "-"*80)
        logger.info("SYNCING NEW ORDER LOGS")
        logger.info("-"*80)
        order_logs_synced = sync_new_order_logs()
        
        # Save checkpoints
        checkpoint_manager.save_checkpoints()
        
        # Print summary
        logger.info("\n" + "="*100)
        logger.info("INCREMENTAL SYNC COMPLETED SUCCESSFULLY")
        logger.info(f"Orders Synced: {orders_synced}")
        logger.info(f"Order Logs Synced: {order_logs_synced}")
        logger.info(f"Total Records: {orders_synced + order_logs_synced}")
        logger.info(f"End Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        logger.info("="*100)
        
        # Print updated checkpoint summary
        checkpoint_manager.print_checkpoint_summary()
        
    except Exception as e:
        logger.error(f"Incremental sync failed: {str(e)}")
        raise
    finally:
        mysql_conn.close()


if __name__ == "__main__":
    try:
        run_incremental_sync()
    except Exception as e:
        logger.error(f"Fatal error in incremental sync: {str(e)}")
        sys.exit(1)