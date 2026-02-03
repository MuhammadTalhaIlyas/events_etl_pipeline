# Order Status Reference

## Overview

This document describes the order status IDs used in the system and how they're handled in the ETL pipeline.

## Order Status IDs

Based on your order_statuses table:

| Status ID | English Name | Arabic Name | Kuwait Name | Tracked in ETL? | Notes |
|-----------|--------------|-------------|-------------|----------------|-------|
| 2 | Confirmed | تم التأكيد | تم التأكيد | ✅ Yes | Order confirmed by customer |
| 3 | Shipped | تم الشحن | تم الشحن | ✅ Yes | Order shipped to customer |
| 4 | Delivered | تم الاستلام | تم استلام | ❌ **EXCLUDED** | **Not synced from order_logs** |
| 5 | Placed | تم الإنشاء | تم الانشاء | ✅ Yes | Initial order placement |
| 6 | Canceled | تم الإلغاء | تم الإلغاء | ✅ Yes | Order canceled |
| 7 | On Hold | قيد المعالجه | قيد المعالجه | ✅ Yes | Order on hold |
| 8 | On Hold by Sales | معلق من المبيعات | معلق من المبيعات | ✅ Yes | On hold by sales team |
| 9 | No Answer | No Answer | No Answer | ✅ Yes | Customer didn't answer |
| 10 | On Hold Refund | refund قيد المعالجه | refund قيد المعالجه | ✅ Yes | Refund in progress |
| 11 | payment refund | payment refund | payment refund | ✅ Yes | Payment refund |
| 12 | payment pending | قيد الانتظار | قيد الانتظار | ✅ Yes | Payment pending |
| 14 | address update pending | address update pending | address update pending | ✅ Yes | Waiting for address update |

## ETL Behavior

### Orders Table
- **All orders** are synced from the `orders` table to ClickHouse
- Each order creates one event with `event_type = 'order_created'`
- The current `order_status_id` at the time of creation is included

### Order Logs Table
- **Most status changes** are synced from `order_logs` to ClickHouse
- Each status change creates one event with `event_type = 'order_status_changed'`
- **Exception**: Status ID 4 (Delivered) is **EXCLUDED**

### Why Exclude Delivered Status (ID=4)?

As per requirements:
- Status ID 4 represents the final "Delivered" state
- This status change is not needed in the analytics events table
- All other status changes are tracked to analyze order lifecycle

## Configuration

To modify which statuses are excluded, edit `config/config.py`:

```python
# Excluded order status IDs (status_id = 4 will be skipped for order_logs)
EXCLUDED_ORDER_STATUS_IDS = [4]  # Add more IDs here if needed
```

## Example Order Lifecycle

### Scenario: Normal Order Flow

```
1. Order Created
   - orders table: order_id=1001, order_status_id=5 (Placed)
   - ClickHouse: event_id=1001, event_type='order_created', order_status_id=5

2. Order Confirmed
   - order_logs table: order_log_id=5001, order_id=1001, order_status_id=2
   - ClickHouse: event_id=5001, event_type='order_status_changed', order_status_id=2

3. Order Shipped
   - order_logs table: order_log_id=5002, order_id=1001, order_status_id=3
   - ClickHouse: event_id=5002, event_type='order_status_changed', order_status_id=3

4. Order Delivered
   - order_logs table: order_log_id=5003, order_id=1001, order_status_id=4
   - ClickHouse: ❌ NOT SYNCED (excluded)
```

### Scenario: Canceled Order

```
1. Order Created
   - ClickHouse: event_type='order_created', order_status_id=5

2. Order On Hold
   - ClickHouse: event_type='order_status_changed', order_status_id=7

3. Order Canceled
   - ClickHouse: event_type='order_status_changed', order_status_id=6
```

## Data Model in ClickHouse

Each event in the `events_data` table includes:

```sql
event_id              -- Unique event identifier (order_id or order_log_id)
event_type            -- 'order_created' or 'order_status_changed'
event_timestamp       -- When the event occurred
order_id              -- Related order
order_status_id       -- Current status
-- ... plus all order attributes (customer, amounts, etc.)
```

## Queries

### Count Events by Type
```sql
SELECT event_type, COUNT(*) as count
FROM main_data.events_data
GROUP BY event_type;
```

### Count Events by Status
```sql
SELECT order_status_id, COUNT(*) as count
FROM main_data.events_data
GROUP BY order_status_id
ORDER BY order_status_id;
```

### Find Orders with Specific Status Change
```sql
SELECT 
    order_id,
    order_number,
    order_status_id,
    event_timestamp
FROM main_data.events_data
WHERE event_type = 'order_status_changed'
  AND order_status_id = 6  -- Canceled
ORDER BY event_timestamp DESC
LIMIT 100;
```

### Track Order Status History
```sql
SELECT 
    event_id,
    event_type,
    order_status_id,
    event_timestamp
FROM main_data.events_data
WHERE order_id = 1234567
ORDER BY event_timestamp ASC;
```

## Notes

1. **Every order** gets at least one event (when created)
2. **Every status change** (except Delivered) creates an additional event
3. The `order_id` field links all events related to the same order
4. The `event_timestamp` shows when each event occurred
5. Original order data (amounts, customer, etc.) is included in each event

---

**Last Updated:** February 2026
