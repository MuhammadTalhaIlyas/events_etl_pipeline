"""
Data Transformer
Transforms MySQL data to ClickHouse format
"""

from datetime import datetime
from utils.logger import logger


class DataTransformer:
    """Transforms data from MySQL to ClickHouse format"""
    
    @staticmethod
    def transform_order_to_event(order_data, event_type='order_created'):
        """
        Transform order data from MySQL to ClickHouse events_data format
        
        Args:
            order_data: Dictionary containing order data from MySQL
            event_type: Type of event (default: 'order_created')
            
        Returns:
            Tuple of values ready for ClickHouse insertion
        """
        try:
            return (
                order_data.get('order_id', 0),  # event_id (using order_id as event_id)
                event_type,  # event_type
                DataTransformer._parse_datetime(order_data.get('created_at')),  # event_timestamp
                order_data.get('order_id', 0),  # order_id
                order_data.get('order_number', 0),  # order_number
                order_data.get('order_status_id', 5),  # order_status_id
                order_data.get('order_type_id'),  # order_type_id
                order_data.get('customer_id', 0),  # customer_id
                order_data.get('segment_id', 0),  # segment_id
                order_data.get('customer_type'),  # customer_type
                order_data.get('is_first_order'),  # is_first_order
                order_data.get('is_favourite'),  # is_favourite_order
                order_data.get('new_customer_foc', 0),  # new_customer_foc
                DataTransformer._parse_decimal(order_data.get('grand_total')),  # grand_total
                DataTransformer._parse_decimal(order_data.get('vat')),  # vat
                DataTransformer._parse_decimal(order_data.get('delivery_fee')),  # delivery_fee
                DataTransformer._parse_decimal(order_data.get('discount')),  # discount
                DataTransformer._parse_decimal(order_data.get('wallet_amount')),  # wallet_amount
                DataTransformer._parse_decimal(order_data.get('wallet_discount')),  # wallet_discount
                DataTransformer._parse_decimal(order_data.get('wallet_cashback')),  # wallet_cashback
                order_data.get('is_cash_back'),  # is_cash_back
                None,  # invoice_amount (to be joined from invoices table)
                order_data.get('payment_method_id'),  # payment_method_id
                order_data.get('promocode_id'),  # promocode_id
                None,  # promotion_id (to be joined)
                order_data.get('coupon_qty'),  # coupon_quantity
                None,  # reward (to be joined)
                order_data.get('qitaf_rewardpoints'),  # qitaf_rewardpoints
                order_data.get('delivery_date'),  # delivery_date
                order_data.get('delivery_time'),  # delivery_time
                order_data.get('delivery_type'),  # delivery_type
                None,  # delivered_quantity (to be aggregated from order_items)
                order_data.get('country_id'),  # country_id
                None,  # city_id (from addresses)
                order_data.get('area_id', 0),  # area_id
                None,  # store_id
                None,  # sale_office_id
                order_data.get('route_id'),  # route_id
                order_data.get('agent_id'),  # agent_id
                order_data.get('shipping_address_id', 0),  # address_id
                order_data.get('source_id', 0),  # source_id
                None,  # channel_id
                order_data.get('sub_source_id'),  # sub_channel_id
                order_data.get('device_type'),  # device_type
                None,  # app_version
                None,  # total_items_quantity (to be aggregated)
                None,  # total_unique_item_count (to be aggregated)
                None,  # gift_item_quantity
                None,  # foc_item_quantity
                None,  # is_recurring
                None,  # is_split_order
                order_data.get('corporate_invoice_data_id'),  # corporate_invoice
                None,  # loyalty_programs
                None,  # is_bfm_customer (from customers)
                None,  # order_customer_bfm_club_id
                None,  # is_stc_tayamouz_customer
                order_data.get('fulfilment_id'),  # fulfilment_id
                None,  # invoice_date
                DataTransformer._parse_datetime(order_data.get('created_at')),  # created_at
                DataTransformer._parse_datetime(order_data.get('updated_at'))  # updated_at
            )
        except Exception as e:
            logger.error(f"Error transforming order data: {str(e)}")
            logger.error(f"Order data: {order_data}")
            raise
    
    @staticmethod
    def transform_order_log_to_event(order_log_data, order_data, event_type='order_status_changed'):
        """
        Transform order_log data to ClickHouse events_data format
        
        Args:
            order_log_data: Dictionary containing order_log data
            order_data: Dictionary containing related order data
            event_type: Type of event (default: 'order_status_changed')
            
        Returns:
            Tuple of values ready for ClickHouse insertion
        """
        try:
            return (
                order_log_data.get('order_log_id', 0),  # event_id (using order_log_id)
                event_type,  # event_type
                DataTransformer._parse_datetime(order_log_data.get('created_at')),  # event_timestamp
                order_log_data.get('order_id', 0),  # order_id
                order_data.get('order_number', 0),  # order_number
                order_log_data.get('order_status_id', 5),  # order_status_id
                order_data.get('order_type_id'),  # order_type_id
                order_data.get('customer_id', 0),  # customer_id
                order_data.get('segment_id', 0),  # segment_id
                order_data.get('customer_type'),  # customer_type
                order_data.get('is_first_order'),  # is_first_order
                order_data.get('is_favourite'),  # is_favourite_order
                order_data.get('new_customer_foc', 0),  # new_customer_foc
                DataTransformer._parse_decimal(order_data.get('grand_total')),  # grand_total
                DataTransformer._parse_decimal(order_data.get('vat')),  # vat
                DataTransformer._parse_decimal(order_data.get('delivery_fee')),  # delivery_fee
                DataTransformer._parse_decimal(order_data.get('discount')),  # discount
                DataTransformer._parse_decimal(order_data.get('wallet_amount')),  # wallet_amount
                DataTransformer._parse_decimal(order_data.get('wallet_discount')),  # wallet_discount
                DataTransformer._parse_decimal(order_data.get('wallet_cashback')),  # wallet_cashback
                order_data.get('is_cash_back'),  # is_cash_back
                None,  # invoice_amount
                order_data.get('payment_method_id'),  # payment_method_id
                order_data.get('promocode_id'),  # promocode_id
                None,  # promotion_id
                order_data.get('coupon_qty'),  # coupon_quantity
                None,  # reward
                order_data.get('qitaf_rewardpoints'),  # qitaf_rewardpoints
                order_data.get('delivery_date'),  # delivery_date
                order_data.get('delivery_time'),  # delivery_time
                order_data.get('delivery_type'),  # delivery_type
                None,  # delivered_quantity
                order_data.get('country_id'),  # country_id
                None,  # city_id
                order_data.get('area_id', 0),  # area_id
                None,  # store_id
                None,  # sale_office_id
                order_data.get('route_id'),  # route_id
                order_data.get('agent_id'),  # agent_id
                order_data.get('shipping_address_id', 0),  # address_id
                order_data.get('source_id', 0),  # source_id
                None,  # channel_id
                order_data.get('sub_source_id'),  # sub_channel_id
                order_data.get('device_type'),  # device_type
                None,  # app_version
                None,  # total_items_quantity
                None,  # total_unique_item_count
                None,  # gift_item_quantity
                None,  # foc_item_quantity
                None,  # is_recurring
                None,  # is_split_order
                order_data.get('corporate_invoice_data_id'),  # corporate_invoice
                None,  # loyalty_programs
                None,  # is_bfm_customer
                None,  # order_customer_bfm_club_id
                None,  # is_stc_tayamouz_customer
                order_data.get('fulfilment_id'),  # fulfilment_id
                None,  # invoice_date
                DataTransformer._parse_datetime(order_data.get('created_at')),  # created_at
                DataTransformer._parse_datetime(order_data.get('updated_at'))  # updated_at
            )
        except Exception as e:
            logger.error(f"Error transforming order_log data: {str(e)}")
            logger.error(f"Order log data: {order_log_data}")
            logger.error(f"Order data: {order_data}")
            raise
    
    @staticmethod
    def _parse_datetime(value):
        """Parse datetime value"""
        if value is None:
            return None
        if isinstance(value, datetime):
            return value
        if isinstance(value, str):
            try:
                return datetime.strptime(value, '%Y-%m-%d %H:%M:%S')
            except:
                return None
        return None
    
    @staticmethod
    def _parse_decimal(value):
        """Parse decimal value"""
        if value is None:
            return None
        try:
            return float(value)
        except:
            return None
    
    @staticmethod
    def get_column_names():
        """Get list of column names for events_data table"""
        return [
            'event_id', 'event_type', 'event_timestamp', 'order_id', 'order_number',
            'order_status_id', 'order_type_id', 'customer_id', 'segment_id', 'customer_type',
            'is_first_order', 'is_favourite_order', 'new_customer_foc', 'grand_total', 'vat',
            'delivery_fee', 'discount', 'wallet_amount', 'wallet_discount', 'wallet_cashback',
            'is_cash_back', 'invoice_amount', 'payment_method_id', 'promocode_id', 'promotion_id',
            'coupon_quantity', 'reward', 'qitaf_rewardpoints', 'delivery_date', 'delivery_time',
            'delivery_type', 'delivered_quantity', 'country_id', 'city_id', 'area_id',
            'store_id', 'sale_office_id', 'route_id', 'agent_id', 'address_id',
            'source_id', 'channel_id', 'sub_channel_id', 'device_type', 'app_version',
            'total_items_quantity', 'total_unique_item_count', 'gift_item_quantity', 'foc_item_quantity',
            'is_recurring', 'is_split_order', 'corporate_invoice', 'loyalty_programs',
            'is_bfm_customer', 'order_customer_bfm_club_id', 'is_stc_tayamouz_customer',
            'fulfilment_id', 'invoice_date', 'created_at', 'updated_at'
        ]
