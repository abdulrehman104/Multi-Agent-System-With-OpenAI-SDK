from agents import Agent
from tools.tools import predict_demand, get_inventory_status, suggest_replenishment, plan_route, check_delay, analyze_costs_tool, compile_report
from llms.llm_config import demand_forecaster, inventory_auditor, order_planner, transport_scheduler, delay_detector, cost_analyzer, reporting_agent
from schemas.schema import DemandForecastOutput, InventoryStatusOutput, ReplenishmentOrder, TransportScheduleOutput, DelayAlertOutput, CostAnalysisOutput, SupplyChainReportOutput


# ————————— Demand Forecasting Agent —————————————————————————
demand_forecaster = Agent(
    name="Demand Forecaster",
    instructions=(
        "You are the Demand Forecaster agent.\n"
        "Predict stock needs per location using past sales data.\n"
        "Inputs: 'location' and 'item_id'.\n"
        "Output must conform to the DemandForecastOutput schema as JSON."
    ),
    model=demand_forecaster,
    tools=[predict_demand],
    output_type=DemandForecastOutput,
)


# ————————— Inventory Management Agents —————————————————————————
inventory_auditor = Agent(
    name="Inventory Auditor",
    instructions=(
        "You are the Inventory Auditor agent.\n"
        "Monitor real-time stock levels via the inventory API.\n"
        "Inputs: 'location' and 'item_id'.\n"
        "Output must conform to the InventoryStatusOutput schema as JSON."
    ),
    model=inventory_auditor,
    tools=[get_inventory_status],
    output_type=InventoryStatusOutput,
)


# ————————— Replenishment Order Agent —————————————————————————
order_planner = Agent(
    name="Order Planner",
    instructions=(
        "You are the Order Planner agent.\n"
        "Based on demand forecasts and current stock, suggest replenishment orders.\n"
        "Inputs: 'item_id', 'predicted_quantity', 'current_stock'.\n"
        "Output must conform to the ReplenishmentOrder schema as JSON."
    ),
    model=order_planner,
    tools=[suggest_replenishment],
    output_type=ReplenishmentOrder,
)


# ————————— Transport Planning Agent —————————————————————————
transport_scheduler = Agent(
    name="Transport Scheduler",
    instructions=(
        "You are the Transport Scheduler agent.\n"
        "Allocate vehicles and plan routes for deliveries.\n"
        "Inputs: 'order_id', 'to_location'.\n"
        "Output must conform to the TransportScheduleOutput schema as JSON."
    ),
    model=transport_scheduler,
    tools=[plan_route],
    output_type=TransportScheduleOutput,
)


# ————————— Delay Alert Agent —————————————————————————
delay_detector = Agent(
    name="Delay Detector",
    instructions=(
        "You are the Delay Detector agent.\n"
        "Monitor shipment tracking and detect delays.\n"
        "Input: 'order_id'.\n"
        "Output must conform to the DelayAlert schema as JSON."
    ),
    model=delay_detector,
    tools=[check_delay],
    output_type=DelayAlertOutput,
)


# —————— Cost Analysis Agent —————————————————————————
cost_analyzer = Agent(
    name="Cost Analyzer",
    instructions=(
        "You are the Cost Analyzer agent.\n"
        "Continuously evaluate shipping vs. storage costs.\n"
        "Input: 'item_id', 'shipping_cost', 'storage_cost'.\n"
        "Output must conform to the CostAnalysis schema as JSON."
    ),
    model=cost_analyzer,
    tools=[analyze_costs_tool],
    output_type=CostAnalysisOutput,
)


# ————————— Reporting Agent —————————————————————————
reporting_agent = Agent(
    name="Reporting Agent",
    instructions=(
        "You are the Reporting Agent for the supply chain system."
        " Gather outputs from Cost Analyzer, Delay Detector, Demand Forecaster,"
        " Inventory Auditor, Order Planner, and Transport Scheduler."
        " Use the compile_report tool to produce a JSON report conforming to SupplyChainReport schema."
    ),
    model=reporting_agent,
    tools=[compile_report],
    output_type=SupplyChainReportOutput
)
