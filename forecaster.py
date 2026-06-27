import os
import requests
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional

class ForecastError(Exception):
    """Base exception class for Inventory Forecasting Client."""
    pass

class InventoryForecastingClient:
    """
    Client for projecting inventory run-out dates and generating replenishment purchase orders
    based on historical sales velocity.
    Supports a mock mode for local testing.
    """
    def __init__(self, api_key: Optional[str] = None, base_url: str = "https://api.inventory-forecast.ai/v1"):
        self.api_key = api_key or os.environ.get("FORECAST_API_KEY")
        self.base_url = base_url.rstrip("/")
        self.mock_mode = self.api_key is None or self.api_key == "mock"
        
        if self.mock_mode:
            print("[InventoryForecastingClient] API Key not set. Running in MOCK Mode.")

    def calculate_velocity(self, sales_history: List[Dict[str, Any]]) -> float:
        """
        Calculates smoothed average daily sales velocity from history, removing >3x outlier spikes.
        """
        if not sales_history:
            raise ForecastError("sales_history cannot be empty.")

        units = [s["units_sold"] for s in sales_history]
        raw_avg = sum(units) / len(units)

        # Remove outlier spikes (>3x average)
        filtered = [u for u in units if u <= raw_avg * 3]
        if not filtered:
            return raw_avg
        
        return round(sum(filtered) / len(filtered), 2)

    def forecast(
        self,
        sku: str,
        current_stock: int,
        sales_history: List[Dict[str, Any]],
        lead_time_days: int,
        safety_stock_days: int
    ) -> Dict[str, Any]:
        """
        Runs a full inventory forecast and replenishment plan for a given SKU.
        """
        velocity = self.calculate_velocity(sales_history)
        
        if velocity <= 0:
            raise ForecastError("Calculated velocity is zero or negative — no sales recorded.")

        # Days of stock remaining
        days_remaining = round(current_stock / velocity, 1)
        
        # Project stockout date from today
        today = datetime(2026, 6, 27)
        stockout_date = today + timedelta(days=days_remaining)
        
        # Reorder trigger date (must order this many days before stockout)
        reorder_buffer = lead_time_days + safety_stock_days
        reorder_trigger_date = stockout_date - timedelta(days=reorder_buffer)
        
        # Suggested order quantity (covers buffer period + 10% spike buffer)
        suggested_qty = int(velocity * reorder_buffer * 1.10)
        
        return {
            "sku": sku,
            "daily_velocity": velocity,
            "days_of_stock_remaining": days_remaining,
            "stockout_date": stockout_date.strftime("%Y-%m-%d"),
            "reorder_trigger_date": reorder_trigger_date.strftime("%Y-%m-%d"),
            "suggested_order_quantity": suggested_qty
        }

    def build_purchase_order(
        self,
        sku: str,
        qty: int,
        reorder_date: str,
        lead_time_days: int,
        unit_cost: float = 0.0
    ) -> Dict[str, Any]:
        """
        Builds a structured purchase order payload draft for ERP/Supplier integration.
        """
        reorder_dt = datetime.strptime(reorder_date, "%Y-%m-%d")
        expected_delivery = reorder_dt + timedelta(days=lead_time_days)
        
        return {
            "purchase_order": {
                "po_number": f"PO-{sku}-{reorder_dt.strftime('%Y%m%d')}",
                "sku": sku,
                "quantity": qty,
                "unit_cost": unit_cost,
                "total_cost": round(unit_cost * qty, 2),
                "order_date": reorder_date,
                "expected_delivery_date": expected_delivery.strftime("%Y-%m-%d"),
                "status": "DRAFT",
                "generated_by": "inventory_forecasting_agent"
            }
        }
