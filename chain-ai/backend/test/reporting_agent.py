import os
import asyncio
from typing import Dict, List
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from agents import Agent, AsyncOpenAI, OpenAIChatCompletionsModel, set_tracing_disabled, function_tool, Runner


# ————————— LLM Configuration —————————————————————————
load_dotenv()
gemini_api_key = os.getenv("GEMINI_API_KEY")
if not gemini_api_key:
    raise ValueError("GEMINI_API_KEY environment variable is not set.")

client = AsyncOpenAI(api_key=gemini_api_key, base_url="https://generativelanguage.googleapis.com/v1beta/openai/")
model = OpenAIChatCompletionsModel(model="gemini-2.0-flash", openai_client=client)
set_tracing_disabled(disabled=True)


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
    
class SupplyChainReport(BaseModel):
    timestamp: str = Field(..., description="ISO 8601 timestamp of the report generation")
    cost_summary: CostSummary
    delays: List[Delay]
    forecast_summary: ForecastSummary
    inventory_levels: InventoryLevels
    replenishment_orders: List[ReplenishmentOrder]
    transport_eta: List[TransportETA]


# —————— tools/reporting_tools.py ————————————————————————————————
@function_tool(strict_mode = False)
def compile_report(
    timestamp: str,
    cost_summary: Dict[str, float],
    delays: List[Delay],
    forecast_summary: Dict[str, int],
    inventory_levels: Dict[str, int],
    replenishment_orders: List[ReplenishmentOrder],
    transport_eta: List[TransportETA]
) -> SupplyChainReport:
    """
    Compile a consolidated supply chain report from individual agent outputs.
    """
    # Custom data augmentation example:
    total_cost = sum(cost_summary.values())
    
    return SupplyChainReport(
        timestamp=timestamp,
        cost_summary=CostSummary(**cost_summary),
        delays=delays,
        forecast_summary=ForecastSummary(**forecast_summary),
        inventory_levels=InventoryLevels(**inventory_levels),
        replenishment_orders=replenishment_orders,
        transport_eta=transport_eta
    )


# ————————— Main Function for Reporting Agent —————————————————————————
async def main(prompt: str):
    reporting_agent = Agent(
        name="Reporting Agent",
        instructions=(
            "You are the Reporting Agent for the supply chain system."
            " Gather outputs from Cost Analyzer, Delay Detector, Demand Forecaster,"
            " Inventory Auditor, Order Planner, and Transport Scheduler."
            " Use the compile_report tool to produce a JSON report conforming to SupplyChainReport schema."
        ),
        model=model,
        tools=[compile_report],
        output_type= SupplyChainReport
    )

    print(f"Created reporting agent: {reporting_agent.name}\n")
    print("=== Starting Reporting Agent ===")
    result = await Runner.run(reporting_agent, prompt)
    print(f"Final report output:\n{result.final_output}\n")


if __name__ == "__main__":
    sample_prompt = """
    Generate a consolidated supply chain report. Use the following sample data:
    - timestamp: 2025-07-22T12:00:00Z
    - cost_summary: {"item1": 120.5, "item2": 75.0},
    - delays: [{"order_id": "order123", "delay_minutes": 30}]
    - forecast_summary: {"locA_item1": 100, "locB_item2": 60},
    - inventory_levels: {"locA_item1": 50, "locB_item2": 40}
    - replenishment_orders: [{"item_id": "item1", "quantity": 50}]
    - transport_eta: [{"order_id": "order123", "vehicle_id": "veh-42", "eta": "2025-07-22T16:00:00Z"}]
    Return the JSON report following the SupplyChainReport schema.
    """
    asyncio.run(main(sample_prompt))
