import time
import logging
import os
from fastapi import Request

# Configure logging
logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("data/app.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("ProductionAgent")

# Cost constants (Example for Gemini 2.0 Flash)
# Prices are usually per 1M tokens. 
# Input: ~$0.10 / 1M, Output: ~$0.40 / 1M
COST_PER_1K_INPUT = 0.0001
COST_PER_1K_OUTPUT = 0.0004

async def log_request_middleware(request: Request, call_next):
    """
    Middleware to log requests and calculate latency.
    Essential for 'Observability'.
    """
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    
    logger.info(
        f"Path: {request.url.path} | "
        f"Method: {request.method} | "
        f"Status: {response.status_code} | "
        f"Duration: {process_time:.4f}s"
    )
    
    return response

def calculate_approx_cost(prompt_tokens: int, completion_tokens: int) -> float:
    """
    Utility for 'Cost Optimization' learning.
    Calculates cost based on token counts.
    """
    input_cost = (prompt_tokens / 1000) * COST_PER_1K_INPUT
    output_cost = (completion_tokens / 1000) * COST_PER_1K_OUTPUT
    return round(input_cost + output_cost, 6)
