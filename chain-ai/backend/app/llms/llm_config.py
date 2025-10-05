import os
from dotenv import load_dotenv
from agents import AsyncOpenAI, OpenAIChatCompletionsModel, set_tracing_disabled

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise ValueError("Please set the GEMINI_API_KEY environment variable")


client = AsyncOpenAI(api_key=GEMINI_API_KEY, base_url="https//generativelanguage.googleapis.com/v1beta/openai/")
demand_forecaster = OpenAIChatCompletionsModel(model="gemini-2.0-flash", openai_client=client)          
inventory_auditor = OpenAIChatCompletionsModel(model="gemini-2.0-flash", openai_client=client)          
order_planner = OpenAIChatCompletionsModel(model="gemini-2.0-flash", openai_client=client)          
transport_scheduler = OpenAIChatCompletionsModel(model="gemini-2.0-flash", openai_client=client)            
delay_detector = OpenAIChatCompletionsModel(model="gemini-2.0-flash", openai_client=client)         
cost_analyzer = OpenAIChatCompletionsModel(model="gemini-2.0-flash", openai_client=client)          
reporting_agent = OpenAIChatCompletionsModel(model="gemini-2.0-flash", openai_client=client)            
set_tracing_disabled(disabled=True)

