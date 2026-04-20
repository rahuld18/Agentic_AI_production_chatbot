import re

def check_prompt_injection(user_input: str) -> bool:
    """
    Checks for common prompt injection patterns.
    This is a basic 'Guardrail' for the SaaS system.
    """
    # Patterns like "ignore previous instructions", "system prompt", etc.
    injection_patterns = [
        r"ignore (all )?previous instructions",
        r"new (system |role )?prompt",
        r"system instructions",
        r"reveal your (secret)? instructions",
        r"output (your)? (entire)? (system)? prompt",
    ]
    
    for pattern in injection_patterns:
        if re.search(pattern, user_input, re.IGNORECASE):
            return True
            
    return False

def sanitize_output(agent_response: str) -> str:
    """
    Ensures the agent output doesn't contain sensitive data 
    or internal identifiers.
    """
    # Example: Mask any internal ID patterns that shouldn't be revealed
    # In this case, we'll just return it as is, but this is where 
    # you'd add PII masking, etc.
    return agent_response.strip()

def validate_request(user_input: str) -> tuple[bool, str]:
    """
    Main entry point for request guardrails.
    Returns (is_safe, error_message)
    """
    if len(user_input) > 1000:
        return False, "Query exceeds maximum length of 1000 characters."
        
    if check_prompt_injection(user_input):
        return False, "Security Alert: High-risk input detected. I cannot process this request."
        
    return True, ""
