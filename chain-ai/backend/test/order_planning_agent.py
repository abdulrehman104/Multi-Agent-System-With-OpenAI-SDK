import os
import asyncio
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


# ————————— Replenishment Order Agent Output Type —————————————————————————
class ReplenishmentOrder(BaseModel):
    item_id: str = Field(..., description="Item identifier to order")
    quantity: int = Field(..., description="Quantity to be ordered")
    to_location: str = Field(..., description="Destination location for the order")



# —————— tools/order_tools.py ————————————————————————————————
@function_tool
def suggest_replenishment(item_id: str, predicted_quantity: int, current_stock: int) -> Dict:
    """Suggest replenishment orders based on forecast and stock."""
    reorder_qty = max(predicted_quantity - current_stock, 0)
    return {"item_id": item_id, "quantity": reorder_qty, "to_location": "warehouse-central"}


# ————————— Main Function to Run the Agent —————————————————————————
async def main(prompt: str):

    # ————————— Replenishment Order Agent —————————————————————————
    order_planner = Agent(
        name="Order Planner",
        instructions=(
            "You are the Order Planner agent.\n"
            "Based on demand forecasts and current stock, suggest replenishment orders.\n"
            "Inputs: 'item_id', 'predicted_quantity', 'current_stock'.\n"
            "Output must conform to the ReplenishmentOrder schema as JSON."
        ),
        model=model,
        tools=[suggest_replenishment],
        output_type=ReplenishmentOrder,
    )

    # ————————— Run the Agent with the Prompt —————————————————————————
    print("=== Starting Order Planner Agent ===")
    result = await Runner.run(order_planner, prompt)
    print(f"Final output:\n{result.final_output}\n")

if __name__ == "__main__":
    prompt = """
    Suggest a replenishment order for item_id 'item1' with a predicted quantity of 100 and current stock of 30.
    """
    asyncio.run(main(prompt))

