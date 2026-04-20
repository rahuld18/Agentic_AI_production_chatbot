from fastapi import FastAPI, HTTPException, Request
from .schemas import ChatRequest, ChatResponse, FeedbackRequest
from .persistence import save_message, get_history_as_messages, clear_history
from .middleware import log_request_middleware, calculate_approx_cost, logger
from agent.orchestrator import run_agent
from agent.guardrails import validate_request, sanitize_output
import uvicorn

app = FastAPI(
    title="CloudScale AI Customer Support Agent",
    description="Production-ready agent with RAG, Guardrails, and Observability.",
    version="1.0.0"
)

# Register Middleware
@app.middleware("http")
async def add_logging_middleware(request: Request, call_next):
    return await log_request_middleware(request, call_next)

@app.get("/")
async def root():
    return {"status": "online", "message": "Autonomous Customer Support Agent is ready."}

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    """
    Main chat endpoint for the support agent.
    Includes Guardrails, Persistence, and Brain logic.
    """
    user_id = request.user_id
    user_msg = request.message
    
    # 1. Guardrails: Validate Input
    is_safe, error_msg = validate_request(user_msg)
    if not is_safe:
        logger.warning(f"Guardrail violation for user {user_id}: {user_msg}")
        return ChatResponse(
            response=error_msg,
            needs_human=True,
            status="blocked"
        )
    
    # 2. Persistence: Load History
    history = get_history_as_messages(user_id)
    
    # 3. Brain: Run Agent
    logger.info(f"Processing request for user {user_id}")
    result = run_agent(user_msg, history)
    
    # 4. Guardrails: Sanitize Output
    clean_output = sanitize_output(result["output"])
    
    # 5. Persistence: Save Messages
    save_message(user_id, "user", user_msg)
    save_message(user_id, "assistant", clean_output)
    
    # 6. Observability: Simulated Token/Cost tracking
    # In a real app, you'd pull these from the LLM response metadata
    tokens_in = len(user_msg) // 4 # Rough approximation
    tokens_out = len(clean_output) // 4
    cost = calculate_approx_cost(tokens_in, tokens_out)
    
    return ChatResponse(
        response=clean_output,
        needs_human=result["escalated"],
        status=result["status"],
        tokens_used=tokens_in + tokens_out,
        cost=cost
    )

@app.post("/feedback")
async def feedback_endpoint(request: FeedbackRequest):
    """
    Feedback loop endpoint. 
    Crucial for 'Production-Ready' systems to improve prompt performance.
    """
    logger.info(f"Feedback received from {request.user_id}: {request.rating} stars - {request.comment}")
    # In production, save this to a database to analyze agent performance
    return {"message": "Thank you for your feedback!"}

@app.delete("/history/{user_id}")
async def delete_history(user_id: str):
    clear_history(user_id)
    return {"message": f"History for {user_id} cleared."}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
