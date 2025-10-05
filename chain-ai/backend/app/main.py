import os
import asyncio
from dotenv import load_dotenv
from agents import Agent, Runner, AsyncOpenAI, OpenAIChatCompletionsModel, RunConfig
from all_agents.agents import demand_forecaster, inventory_auditor, order_planner, transport_scheduler, delay_detector, cost_analyzer, reporting_agent      


load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY environment variable is not set.")

client = AsyncOpenAI(api_key=GEMINI_API_KEY, base_url="https://generativelanguage.googleapis.com/v1beta/openai/")
model = OpenAIChatCompletionsModel(model="gemini-1.5-flash", openai_client=client)
config = RunConfig(model=model, model_provider=client, tracing_disabled=True)

async def main(promot):
    # print(f"Processing inquiry: \n{promot}\n")
    print(f"Processing inquiry:")

   # Create a triage agent that can hand off to specialist
    main_agent = Agent(
        name="Main Coordinator",
        instructions="""You are the Main Coordinator agent.
        
        "Coordinate the entire supply chain workflow by handing off tasks to sub-agents: "
        "1. Demand forecasting"
        "2. Inventory auditing"
        "3. Order planning"
        "4. Transport scheduling"
        "5. Delay detection"
        "6. Cost analysis"
        "7. Reporting"
        
        "Handoff each step to the appropriate agent and collect their outputs.
        "The report must be in JSON and match the SupplyChainReportOutput schema.
        "The report must be in JSON and match the SupplyChainReportOutput schema.
        "The report must be in JSON and match the SupplyChainReportOutput schema.
        "The report must be in JSON and match the SupplyChainReportOutput schema.
        """,
        model=model,
        handoffs=[demand_forecaster, inventory_auditor, order_planner,transport_scheduler, delay_detector, cost_analyzer, reporting_agent,],
    )

    print(f"Created triage agent: \n{main_agent.name}\n")

    result = await Runner.run(main_agent, promot, run_config=config)
    print(f"Final output:\n{result.final_output}\n")


if __name__ == "__main__":

    # Example prompt
    example_prompt = """
    > "Test the entire supply chain workflow by running all sub-agents with realistic data.
    >
    > 1. Demand Forecasting:
    > - Predict demand for item1 and item2 at both locA and locB for the next week.
    > - Use past sales data for accuracy.
    >
    > 2. Inventory Auditing:
    > - Check current stock levels for item1 and item2 at locA and locB.
    >
    > 3. Order Planning:
    > - Based on the demand forecast and current inventory, suggest replenishment orders for each item at each location.
    >
    > 4. Transport Scheduling:
    > - For each replenishment order, plan the delivery route and assign a vehicle.
    >
    > 5. Delay Detection:
    > - For each transport order, check if there are any shipment delays and report the delay in minutes.
    >
    > 6. Cost Analysis:
    > - For each item, compare shipping and storage costs and recommend the optimal method.
    > - Use example costs: item1 (shipping: 120, storage: 150), item2 (shipping: 90, storage: 80).
    >
    > 7. Reporting:
    > - Compile a final supply chain report including:
    > - Cost summary
    > - All detected delays
    > - Demand forecast summary
    > - Inventory levels
    > - Replenishment orders
    > - Transport ETAs
    > - The report must be in JSON and match the SupplyChainReportOutput schema.
    >
    > Make sure each sub-agent is called and their output is included in the final report. If any agent fails, include an error message for that step in the report.
    >
    > The report must be in JSON and match the SupplyChainReportOutput schema.
    >
    > The report must be in JSON and match the SupplyChainReportOutput schema.
    >
    > The report must be in JSON and match the SupplyChainReportOutput schema.
    """

    asyncio.run(main(example_prompt))