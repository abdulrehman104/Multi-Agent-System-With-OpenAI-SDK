import os
import random   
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


# ————————— Demand Forecasting Agent Output Types —————————————————————————
class DemandForecastOutput(BaseModel):
    location: str = Field(..., description="Location identifier for the forecast")
    item_id: str = Field(..., description="Item identifier for the forecast")
    predicted_quantity: int = Field(..., description="Predicted quantity needed at the location")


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


# —————— Initialization of Demand Forecasting Agent  —————————————————————————
async def main(prompt: str):

    # ————————— Demand Forecasting Agent —————————————————————————
    demand_forecaster = Agent(
        name="Demand Forecaster",
        instructions=(
            "You are the Demand Forecaster agent.\n"
            "Predict stock needs per location using past sales data.\n"
            "Inputs: 'location' and 'item_id'.\n"
            "Output must conform to the DemandForecastOutput schema as JSON."
        ),
        model=model,
        tools=[predict_demand],
        output_type=DemandForecastOutput,
    )

    print(f"Created demand forecaster agent: \n{demand_forecaster.name}\n")
    print("=== Starting Demand Forecaster Agent ===")
    result = await Runner.run(demand_forecaster, prompt)
    print(f"Final output:\n{result.final_output}\n")

if __name__ == "__main__":
    prompt = """
    Predict the demand for item_id 'item1' at location 'locA' using the available sales history data.
    Use only the internal (simulated) sales data provided by the system for your prediction.
    Return the result as a JSON object following the DemandForecastOutput schema.
    """
    asyncio.run(main(prompt))