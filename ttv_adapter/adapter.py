from .schema import TTVRequest
from pydantic import ValidationError

def validate_and_normalize(request_json):
    """
    PURE ADAPTER FUNCTION: Validate contract + normalize input.
    
    Responsibility (ONLY):
    - Contract enforcement (schema validation)
    - Format normalization (no intelligence, no interpretation)
    - Reject invalid input (fast-fail)
    
    Does NOT:
    - Execute TTV
    - Make decisions
    - Track registry
    - Implement governance
    
    Returns:
    - TTVRequest object on success
    - Raises ValidationError on failure
    """
    return TTVRequest(**request_json)
