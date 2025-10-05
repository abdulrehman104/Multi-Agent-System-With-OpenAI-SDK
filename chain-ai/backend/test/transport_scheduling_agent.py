import os
import asyncio
import datetime
from typing import List
from typing import Dict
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


# ————————— Transport Planning Agent Output Type —————————————————————————
class TransportScheduleOutput(BaseModel):
    order_id: str = Field(..., description="Identifier of the replenishment order")
    vehicle_id: str = Field(..., description="Assigned vehicle identifier")
    route: List[str] = Field(..., description="Ordered list of waypoints or stops")
    eta: str = Field(..., description="Estimated time of arrival (ISO 8601)")


# —————— tools/transport_tools.py ————————————————————————————————
@function_tool
def plan_route(order_id: str, to_location: str) -> Dict:
    """Plan vehicle and route for a given order."""
    waypoints = ["warehouse-central", "hub-1", to_location]
    eta = (datetime.datetime.utcnow() +
           datetime.timedelta(hours=4)).isoformat() + "Z"
    return {"order_id": order_id, "vehicle_id": "veh-42", "route": waypoints, "eta": eta}


# 
async def main(prompt: str):

    # ————————— Transport Planning Agent —————————————————————————
    transport_scheduler = Agent(
        name="Transport Scheduler",
        instructions=(
            "You are the Transport Scheduler agent.\n"
            "Allocate vehicles and plan routes for deliveries.\n"
            "Inputs: 'order_id', 'to_location'.\n"
            "Output must conform to the TransportScheduleOutput schema as JSON."
        ),
        model=model,
        tools=[plan_route],
        output_type=TransportScheduleOutput,
    )


    # ————————— Run the Agent —————————————————————————
    print("Running Transport Scheduler Agent...")
    result = await Runner.run(transport_scheduler, prompt)
    print("Transport Schedule Output:", result.final_output)

# ————————— Main Execution —————————————————————————
if __name__ == "__main__":
    prompt = """
    Plan a delivery for order_id 'order123' to location 'locA'.
    Use the internal tools provided by the system to generate the transport schedule.
    Return the result as a JSON object following the TransportScheduleOutput schema.
    """
    asyncio.run(main(prompt))
    