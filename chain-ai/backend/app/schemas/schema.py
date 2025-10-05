from typing import List
from pydantic import BaseModel, Field
# classes.py


# ————————— Demand Forecasting Agent Output Types —————————————————————————
class DemandForecastOutput(BaseModel):
    location: str = Field(..., description="Location identifier for the forecast")
    item_id: str = Field(..., description="Item identifier for the forecast")
    predicted_quantity: int = Field(..., description="Predicted quantity needed at the location")


# ————————— Inventory Management Agent Output Types —————————————————————————
class InventoryStatusOutput(BaseModel):
    location: str = Field(..., description="Location identifier for the inventory check")
    item_id: str = Field(..., description="Item identifier being checked")
    current_stock: int = Field(..., description="Current stock level at the location")


# ————————— Replenishment Order Agent Output Type —————————————————————————
class ReplenishmentOrder(BaseModel):
    item_id: str = Field(..., description="Item identifier to order")
    quantity: int = Field(..., description="Quantity to be ordered")
    to_location: str = Field(..., description="Destination location for the order")


# ————————— Transport Planning Agent Output Type —————————————————————————
class TransportScheduleOutput(BaseModel):
    order_id: str = Field(..., description="Identifier of the replenishment order")
    vehicle_id: str = Field(..., description="Assigned vehicle identifier")
    route: List[str] = Field(..., description="Ordered list of waypoints or stops")
    eta: str = Field(..., description="Estimated time of arrival (ISO 8601)")


# ————————— Delay Alert Agent Output Type —————————————————————————
class DelayAlertOutput(BaseModel):
    order_id: str = Field(..., description="Identifier of the order being tracked")
    status: str = Field(..., description="Current delivery status")
    delay_minutes: int = Field(..., description="Delay in minutes from expected arrival")


# —————— Cost Analysis Agent Output Type —————————————————————————   
class CostAnalysisOutput(BaseModel):
    item_id: str = Field(..., description="Item identifier being analyzed")
    optimal_method: str = Field(..., description="Recommended cost optimization method: 'shipping' or 'storage'")
    shipping_cost: float = Field(..., description="Estimated shipping cost")
    storage_cost: float = Field(..., description="Estimated storage cost")


# ————————— Reporting Agent Output Type —————————————————————————
class Delay(BaseModel):
    order_id: str
    delay_minutes: int

class ReplenishmentOrder(BaseModel):
    item_id: str
    quantity: int

class TransportETA(BaseModel):
    order_id: str
    vehicle_id: str
    eta: str
    
class CostSummary(BaseModel):
    item1: float
    item2: float

class ForecastSummary(BaseModel):
    locA_item1: int
    locB_item2: int

class InventoryLevels(BaseModel):
    locA_item1: int
    locB_item2: int
    
class SupplyChainReportOutput(BaseModel):
    timestamp: str = Field(..., description="ISO 8601 timestamp of the report generation")
    cost_summary: CostSummary
    delays: List[Delay]
    forecast_summary: ForecastSummary
    inventory_levels: InventoryLevels
    replenishment_orders: List[ReplenishmentOrder]
    transport_eta: List[TransportETA]
