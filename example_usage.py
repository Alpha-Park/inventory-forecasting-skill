import sys
import json
from forecaster import InventoryForecastingClient

def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    
    print("=== Inventory Demand Forecasting Agent Example ===")
    
    client = InventoryForecastingClient()

    # Simulate 30 days of sales history with one spike outlier
    sales_history = [
        {"date": "2026-05-28", "units_sold": 18},
        {"date": "2026-05-29", "units_sold": 21},
        {"date": "2026-05-30", "units_sold": 17},
        {"date": "2026-05-31", "units_sold": 20},
        {"date": "2026-06-01", "units_sold": 95}, # spike outlier (flash sale)
        {"date": "2026-06-02", "units_sold": 19},
        {"date": "2026-06-03", "units_sold": 22},
        {"date": "2026-06-04", "units_sold": 18},
        {"date": "2026-06-05", "units_sold": 24},
        {"date": "2026-06-06", "units_sold": 20},
        {"date": "2026-06-07", "units_sold": 16},
        {"date": "2026-06-08", "units_sold": 21},
        {"date": "2026-06-09", "units_sold": 19},
        {"date": "2026-06-10", "units_sold": 23},
        {"date": "2026-06-11", "units_sold": 17},
        {"date": "2026-06-12", "units_sold": 20},
        {"date": "2026-06-13", "units_sold": 22},
        {"date": "2026-06-14", "units_sold": 18},
        {"date": "2026-06-15", "units_sold": 21},
        {"date": "2026-06-16", "units_sold": 19},
        {"date": "2026-06-17", "units_sold": 20},
        {"date": "2026-06-18", "units_sold": 25},
        {"date": "2026-06-19", "units_sold": 17},
        {"date": "2026-06-20", "units_sold": 22},
        {"date": "2026-06-21", "units_sold": 18},
        {"date": "2026-06-22", "units_sold": 23},
        {"date": "2026-06-23", "units_sold": 20},
        {"date": "2026-06-24", "units_sold": 19},
        {"date": "2026-06-25", "units_sold": 21},
        {"date": "2026-06-26", "units_sold": 18},
    ]

    sku = "SKU-ZENITH-BT100"
    current_stock = 450
    lead_time = 14   # 14 days from supplier
    safety_days = 7  # 7 days buffer

    print(f"\n--- Forecast for SKU: {sku} ---")
    print(f"Current Stock: {current_stock} units | Lead Time: {lead_time}d | Safety Buffer: {safety_days}d")

    result = client.forecast(sku, current_stock, sales_history, lead_time, safety_days)
    
    print(f"\nSmoothed Daily Velocity:    {result['daily_velocity']} units/day")
    print(f"Days of Stock Remaining:    {result['days_of_stock_remaining']} days")
    print(f"Projected Stockout Date:    {result['stockout_date']}")
    print(f"Reorder Must Be Placed By:  {result['reorder_trigger_date']}")
    print(f"Suggested Order Quantity:   {result['suggested_order_quantity']} units")

    # Build a draft Purchase Order
    po = client.build_purchase_order(sku, result['suggested_order_quantity'], result['reorder_trigger_date'], lead_time, unit_cost=12.50)
    print("\n[Purchase Order Draft for ERP/Supplier]:")
    print(json.dumps(po, indent=2))

if __name__ == "__main__":
    main()
