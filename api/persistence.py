import json
import os
from langchain_core.messages import HumanMessage, AIMessage

HISTORY_FILE = "data/history.json"

def ensure_history_dir():
    if not os.path.exists("data"):
        os.makedirs("data")
    if not os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "w") as f:
            json.dump({}, f)

def save_message(user_id: str, role: str, content: str):
    """
    Saves a message to the local JSON history file.
    In production, this would be a database like PostgreSQL or Redis.
    """
    ensure_history_dir()
    
    with open(HISTORY_FILE, "r") as f:
        history = json.load(f)
    
    if user_id not in history:
        history[user_id] = []
        
    history[user_id].append({"role": role, "content": content})
    
    # Keep only the last 10 messages to optimize context window and costs
    if len(history[user_id]) > 10:
        history[user_id] = history[user_id][-10:]
        
    with open(HISTORY_FILE, "w") as f:
        json.dump(history, f, indent=4)

def get_history_as_messages(user_id: str):
    """
    Retrieves history and converts to LangChain message objects.
    """
    ensure_history_dir()
    
    with open(HISTORY_FILE, "r") as f:
        history = json.load(f)
        
    user_history = history.get(user_id, [])
    
    messages = []
    for msg in user_history:
        if msg["role"] == "user":
            messages.append(HumanMessage(content=msg["content"]))
        else:
            messages.append(AIMessage(content=msg["content"]))
            
    return messages

def clear_history(user_id: str):
    ensure_history_dir()
    with open(HISTORY_FILE, "r") as f:
        history = json.load(f)
    if user_id in history:
        del history[user_id]
    with open(HISTORY_FILE, "w") as f:
        json.dump(history, f, indent=4)
