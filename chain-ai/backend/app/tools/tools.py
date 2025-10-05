import random
import datetime
from typing import Dict
from typing import Dict, List
from agents import function_tool
from schemas.schema import Delay, ReplenishmentOrder, TransportETA, CostSummary, ForecastSummary, InventoryLevels, SupplyChainReportOutput


# —————— Demand Forecasting Tools ————————————————————————————————
@function_tool
def predict_demand(location: str, item_id: str) -> Dict:
    """Predict demand using custom sales history data."""
    sales_history = {
        "2025-06-01": random.randint(80, 120),
        "2025-06-02": random.randint(70, 130),
        "2025-06-03": random.randint(90, 110),
        "2025-06-04": random.randint(100, 140),
    }
    avg_sales = sum(sales_history.values()) // len(sales_history)
    predicted = avg_sales + random.randint(-5, 5)
    return {"location": location, "item_id": item_id, "predicted_quantity": predicted}


# —————— Inventory Management Tools ————————————————————————————————
@function_tool
def get_inventory_status(location: str, item_id: str) -> Dict:
    """Retrieve current stock levels from a custom inventory dataset."""
    inventory_db = {
        "locA": {"item1": 50, "item2": 75},
        "locB": {"item1": 20, "item2": 40},
    }
    current = inventory_db.get(location, {}).get(item_id, 0)
    return {"location": location, "item_id": item_id, "current_stock": current}


# —————— Replenishment Order Tools ————————————————————————————————
@function_tool
def suggest_replenishment(item_id: str, predicted_quantity: int, current_stock: int) -> Dict:
    """Suggest replenishment orders based on forecast and stock."""
    reorder_qty = max(predicted_quantity - current_stock, 0)
    return {"item_id": item_id, "quantity": reorder_qty, "to_location": "warehouse-central"}


# —————— Transport Scheduling Tools ————————————————————————————————
@function_tool
def plan_route(order_id: str, to_location: str) -> Dict:
    """Plan vehicle and route for a given order."""
    waypoints = ["warehouse-central", "hub-1", to_location]
    eta = (datetime.datetime.utcnow() +
           datetime.timedelta(hours=4)).isoformat() + "Z"
    return {"order_id": order_id, "vehicle_id": "veh-42", "route": waypoints, "eta": eta}


# —————— Delay Detection Tools ————————————————————————————————
@function_tool
def check_delay(order_id: str) -> Dict:
    """Check shipment status and compute delay."""
    status = random.choice(["in_transit", "delayed", "delivered"])
    delay = random.randint(0, 180) if status == "delayed" else 0
    return {"order_id": order_id, "status": status, "delay_minutes": delay}


# —————— Cost Analysis Tools ————————————————————————————————
@function_tool
def analyze_costs_tool(item_id: str, shipping_cost: float, storage_cost: float) -> Dict:
    """Compare shipping vs. storage costs and recommend optimal."""
    optimal = "shipping" if shipping_cost < storage_cost else "storage"
    return {"item_id": item_id, "optimal_method": optimal, "shipping_cost": shipping_cost, "storage_cost": storage_cost}


# —————— Reporting Tools ————————————————————————————————
@function_tool(strict_mode=False)
def compile_report(
    timestamp: str,
    cost_summary: Dict[str, float],
    delays: List[Delay],
    forecast_summary: Dict[str, int],
    inventory_levels: Dict[str, int],
    replenishment_orders: List[ReplenishmentOrder],
    transport_eta: List[TransportETA]
) -> SupplyChainReportOutput:
    """
    Compile a consolidated supply chain report from individual agent outputs.
    """
    # Custom data augmentation example:
    total_cost = sum(cost_summary.values())

    return SupplyChainReportOutput(
        timestamp=timestamp,
        cost_summary=CostSummary(**cost_summary),
        delays=delays,
        forecast_summary=ForecastSummary(**forecast_summary),
        inventory_levels=InventoryLevels(**inventory_levels),
        replenishment_orders=replenishment_orders,
        transport_eta=transport_eta
    )
