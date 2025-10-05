import os
import random
import asyncio
from typing import Dict
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from agents import Agent, AsyncOpenAI, OpenAIChatCompletionsModel, set_tracing_disabled, function_tool, Runner


# —————— Configuration for Gemini API Key —————————————————————————
load_dotenv()

gemini_api_key= os.getenv("GEMINI_API_KEY")
if not gemini_api_key:
    raise ValueError("GEMINI_API_KEY environment variable is not set.")

client = AsyncOpenAI(api_key=gemini_api_key, base_url="https://generativelanguage.googleapis.com/v1beta/openai/")
model = OpenAIChatCompletionsModel(model="gemini-2.0-flash", openai_client=client)
set_tracing_disabled(disabled=True)


# ————————— Delay Alert Agent Output Type —————————————————————————
class DelayAlert(BaseModel):
    order_id: str = Field(..., description="Identifier of the order being tracked")
    status: str = Field(..., description="Current delivery status")
    delay_minutes: int = Field(..., description="Delay in minutes from expected arrival")


# —————— tools/delay_tools.py ————————————————————————————————
@function_tool
def check_delay(order_id: str) -> Dict:
    """Check shipment status and compute delay."""
    status = random.choice(["in_transit", "delayed", "delivered"])
    delay = random.randint(0, 180) if status == "delayed" else 0
    return {"order_id": order_id, "status": status, "delay_minutes": delay}


# ————————— Main Function for Delay Detection Agent —————————————————————————
async def main(prompt: str):

    # ————————— Delay Alert Agent —————————————————————————
    delay_detector = Agent(
        name="Delay Detector",
        instructions=(
            "You are the Delay Detector agent.\n"
            "Monitor shipment tracking and detect delays.\n"
            "Input: 'order_id'.\n"
            "Output must conform to the DelayAlert schema as JSON."
        ),
        model=model,
        tools=[check_delay],
        output_type=DelayAlert,
    )

    # —————— Create the agent and run it —————————————————————————
    print(f"Created delay detection agent: \n{delay_detector.name}\n")
    print("=== Starting Delay Detection Agent ===")
    result = await Runner.run(delay_detector, prompt)
    print(f"Final output:\n{result.final_output}\n")

if __name__ == "__main__":
    prompt = "Track the shipment for order_id 'order123'."
    asyncio.run(main(prompt))