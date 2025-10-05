import os
import asyncio
from typing import Dict
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from agents import Agent, AsyncOpenAI, OpenAIChatCompletionsModel, set_tracing_disabled, function_tool, Runner

load_dotenv()


# ————————— LLM Configuration —————————————————————————
gemini_api_key = os.getenv("GEMINI_API_KEY")
if not gemini_api_key:
    raise ValueError("GEMINI_API_KEY environment variable is not set.")

client = AsyncOpenAI(api_key=gemini_api_key, base_url="https://generativelanguage.googleapis.com/v1beta/openai/")
model = OpenAIChatCompletionsModel(model="gemini-2.0-flash", openai_client=client)
set_tracing_disabled(disabled=True)


# ————————— Inventory Management Agent Output Types —————————————————————————
class InventoryStatusOutput(BaseModel):
    location: str = Field(..., description="Location identifier for the inventory check")
    item_id: str = Field(..., description="Item identifier being checked")
    current_stock: int = Field(..., description="Current stock level at the location")


# —————— tools/inventory_tools.py ————————————————————————————————
@function_tool
def get_inventory_status(location: str, item_id: str) -> Dict:
    """Retrieve current stock levels from a custom inventory dataset."""
    inventory_db = {
        "locA": {"item1": 50, "item2": 75},
        "locB": {"item1": 20, "item2": 40},
    }
    current = inventory_db.get(location, {}).get(item_id, 0)
    return {"location": location, "item_id": item_id, "current_stock": current}


# —————— Initialization Cost Analysis Agent  —————————————————————————
async def main(prompt: str):

    # ————————— Inventory Management Agents —————————————————————————

    inventory_auditor = Agent(
        name="Inventory Auditor",
        instructions=(
            "You are the Inventory Auditor agent.\n"
            "Monitor real-time stock levels via the inventory API.\n"
            "Inputs: 'location' and 'item_id'.\n"
            "Output must conform to the InventoryStatusOutput schema as JSON."
        ),
        model=model,
        tools=[get_inventory_status],
        output_type=InventoryStatusOutput,
    )

    print(f"Created inventory auditor agent: \n{inventory_auditor.name}\n")

    print("=== Starting Inventory Auditor Agent ===")
    result = await Runner.run(inventory_auditor, prompt)
    print(f"Final output:\n{result.final_output}\n")

if __name__ == "__main__":
    prompt = """
    Check inventory for item1 at location locA.
    """
    asyncio.run(main(prompt))