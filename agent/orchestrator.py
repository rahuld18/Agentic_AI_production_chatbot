from langchain.agents import create_tool_calling_agent, AgentExecutor
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from .brain import get_llm, get_system_prompt
from .tools import search_knowledge_base, escalate_to_human, reset_escalation, is_escalated

def get_agent_executor():
    """
    Constructs the Agent Executor orchestration layer.
    This binds the Gemini brain with the available tools.
    """
    llm = get_llm()
    tools = [search_knowledge_base, escalate_to_human]
    
    # Define the prompt template
    prompt = ChatPromptTemplate.from_messages([
        ("system", get_system_prompt()),
        MessagesPlaceholder(variable_name="chat_history"),
        ("human", "{input}"),
        MessagesPlaceholder(variable_name="agent_scratchpad"),
    ])
    
    # Create the agent
    # Gemini models 1.5 and later excel at tool calling.
    agent = create_tool_calling_agent(llm, tools, prompt)
    
    # Create the executor
    # verbose=True helps with 'Observability' during development
    executor = AgentExecutor(
        agent=agent, 
        tools=tools, 
        verbose=True,
        handle_parsing_errors=True
    )
    
    return executor

def run_agent(user_input: str, history: list = None) -> dict:
    """
    Runs a single iteration of the agent.
    Returns a dictionary with the response and metadata.
    """
    reset_escalation() # Clear flag for new request
    executor = get_agent_executor()
    
    # history should be a list of BaseMessage objects or similar
    if history is None:
        history = []
        
    try:
        response = executor.invoke({
            "input": user_input,
            "chat_history": history
        })
        
        return {
            "output": response["output"],
            "escalated": is_escalated(),
            "status": "success"
        }
    except Exception as e:
        return {
            "output": f"I encountered an error while processing your request: {str(e)}",
            "escalated": True, # Escalating on system error is a production best practice
            "status": "error"
        }
