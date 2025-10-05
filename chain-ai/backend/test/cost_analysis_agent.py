import os
import asyncio
from dotenv import load_dotenv
from typing import Dict
from pydantic import BaseModel, Field
from agents import Agent, function_tool, Runner, AsyncOpenAI, OpenAIChatCompletionsModel, set_tracing_disabled

load_dotenv()

# —————— Configuration for Gemini API Key —————————————————————————
gemini_api_key= os.getenv("GEMINI_API_KEY")
if not gemini_api_key:
    raise ValueError("GEMINI_API_KEY environment variable is not set.")

client = AsyncOpenAI(api_key=gemini_api_key, base_url="https://generativelanguage.googleapis.com/v1beta/openai/")
model = OpenAIChatCompletionsModel(model="gemini-2.0-flash", openai_client=client)
set_tracing_disabled(disabled=True)


# —————— Cost Analysis Agent Output Type —————————————————————————   
class CostAnalysis(BaseModel):
    item_id: str = Field(..., description="Item identifier being analyzed")
    optimal_method: str = Field(..., description="Recommended cost optimization method: 'shipping' or 'storage'")
    shipping_cost: float = Field(..., description="Estimated shipping cost")
    storage_cost: float = Field(..., description="Estimated storage cost")


# —————— tools/cost_tools.py —————————————————————————
@function_tool
def analyze_costs_tool(item_id: str, shipping_cost: float, storage_cost: float) -> Dict:
    """Compare shipping vs. storage costs and recommend optimal."""
    optimal = "shipping" if shipping_cost < storage_cost else "storage"
    return {"item_id": item_id, "optimal_method": optimal, "shipping_cost": shipping_cost, "storage_cost": storage_cost}


# —————— Initialization Cost Analysis Agent  —————————————————————————
async def main(promot: str):

    # —————— Cost Analysis Agent —————————————————————————
    cost_analyzer = Agent(
        name="Cost Analyzer",
        instructions=(
            "You are the Cost Analyzer agent.\n"
            "Continuously evaluate shipping vs. storage costs.\n"
            "Input: 'item_id', 'shipping_cost', 'storage_cost'.\n"
            "Output must conform to the CostAnalysis schema as JSON."
        ),
        model=model,
        tools=[analyze_costs_tool],
        output_type=CostAnalysis,
    )

    # —————— Create the agent and run it —————————————————————————
    print(f"Created cost analysis agent: \n{cost_analyzer.name}\n")

    print("=== Starting Cost Analysis Agent ===") 
    result = await Runner.run(cost_analyzer, promot)
    print(f"Final output:\n{result.final_output}\n")


if __name__ == "__main__":
    
    prompt = """
    Analyze the cost for item123:
    - Shipping cost: 50.0
    - Storage cost: 70.0
    """

    asyncio.run(main(prompt))
