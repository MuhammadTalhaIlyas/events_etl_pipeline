-- ClickHouse Schema for events_data table
-- This script creates the events_data table in ClickHouse main_data database

CREATE DATABASE IF NOT EXISTS main_data;

USE main_data;

-- Drop table if exists (for clean setup)
-- DROP TABLE IF EXISTS events_data;

-- Create events_data table
CREATE TABLE IF NOT EXISTS events_data
(
    event_id UInt64,
    event_type String,
    event_timestamp DateTime,
    order_id UInt64,
    order_number UInt64,
    order_status_id UInt32,
    order_type_id Nullable(UInt32),
    customer_id UInt64,
    segment_id UInt32,
    customer_type Nullable(String),
    is_first_order Nullable(UInt8),
    is_favourite_order Nullable(UInt8),
    new_customer_foc UInt8,
    grand_total Nullable(Decimal(13, 2)),
    vat Nullable(Decimal(13, 2)),
    delivery_fee Nullable(Decimal(13, 2)),
    discount Nullable(Decimal(13, 2)),
    wallet_amount Nullable(Decimal(13, 2)),
    wallet_discount Nullable(Decimal(13, 2)),
    wallet_cashback Nullable(Decimal(13, 2)),
    is_cash_back Nullable(UInt8),
    invoice_amount Nullable(Decimal(13, 2)),
    payment_method_id Nullable(UInt32),
    promocode_id Nullable(UInt32),
    promotion_id Nullable(UInt32),
    coupon_quantity Nullable(UInt32),
    reward Nullable(Float32),
    qitaf_rewardpoints Nullable(Float32),
    delivery_date Nullable(String),
    delivery_time Nullable(UInt8),
    delivery_type Nullable(String),
    delivered_quantity Nullable(UInt32),
    country_id Nullable(UInt32),
    city_id Nullable(UInt32),
    area_id UInt32,
    store_id Nullable(UInt32),
    sale_office_id Nullable(UInt32),
    route_id Nullable(UInt32),
    agent_id Nullable(UInt32),
    address_id UInt64,
    source_id UInt32,
    channel_id Nullable(UInt32),
    sub_channel_id Nullable(UInt32),
    device_type Nullable(String),
    app_version Nullable(String),
    total_items_quantity Nullable(UInt32),
    total_unique_item_count Nullable(UInt32),
    gift_item_quantity Nullable(UInt32),
    foc_item_quantity Nullable(UInt32),
    is_recurring Nullable(UInt8),
    is_split_order Nullable(UInt8),
    corporate_invoice Nullable(UInt32),
    loyalty_programs Nullable(String),
    is_bfm_customer Nullable(UInt8),
    order_customer_bfm_club_id Nullable(UInt32),
    is_stc_tayamouz_customer Nullable(UInt8),
    fulfilment_id Nullable(UInt32),
    invoice_date Nullable(DateTime),
    created_at DateTime,
    updated_at Nullable(DateTime)
)
ENGINE = MergeTree()
ORDER BY (order_id, event_timestamp)
PARTITION BY toYYYYMM(event_timestamp)
SETTINGS index_granularity = 8192;

-- Create index for faster queries
-- ALTER TABLE events_data ADD INDEX idx_customer_id customer_id TYPE minmax GRANULARITY 3;
-- ALTER TABLE events_data ADD INDEX idx_order_status order_status_id TYPE set(0) GRANULARITY 1;

-- Verify table creation
SELECT 
    table, 
    engine, 
    partition_key,
    sorting_key,
    primary_key
FROM system.tables 
WHERE database = 'main_data' AND table = 'events_data';
