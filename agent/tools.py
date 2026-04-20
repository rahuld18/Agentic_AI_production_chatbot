from langchain.tools import tool
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import SentenceTransformerEmbeddings
import os

# Initialize embeddings (must match what was used in ingest_docs.py)
embeddings = SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2")

# Global flag to track if escalation was triggered during a session
# In a real SaaS app, this would be tied to a session ID in a database.
escalation_triggered = False

@tool
def search_knowledge_base(query: str) -> str:
    """
    Searches the CloudScale AI documentation for information related to the user's query.
    Use this for any technical or policy-related questions.
    """
    vectorstore_path = "./data/vectorstore"
    
    if not os.path.exists(vectorstore_path):
        return "ERROR: Knowledge base not initialized. Please run ingestion first."
        
    # Load the vector store
    # allow_dangerous_deserialization is required for loading local FAISS files safely
    db = FAISS.load_local(vectorstore_path, embeddings, allow_dangerous_deserialization=True)
    
    # Perform similarity search
    # k=3 retrieves the top 3 most relevant chunks
    docs = db.similarity_search(query, k=3)
    
    # Combine results into a single string for the LLM
    context = "\n---\n".join([doc.page_content for doc in docs])
    return context

@tool
def escalate_to_human(reason: str) -> str:
    """
    Escalates the support request to a human specialist. 
    Use this if the documentation doesn't have the answer or if the user is dissatisfied.
    """
    global escalation_triggered
    escalation_triggered = True
    
    # In production, this would trigger an API call to a CRM like Zendesk or Salesforce.
    # For this project, we return a confirmation message.
    return f"SUCCESS: The issue has been escalated to a human specialist. Reason provided: {reason}. Ticket #CS-{os.urandom(2).hex().upper()}"

def reset_escalation():
    """Utility to reset the escalation flag for new requests."""
    global escalation_triggered
    escalation_triggered = False

def is_escalated():
    """Utility to check escalation status."""
    return escalation_triggered
