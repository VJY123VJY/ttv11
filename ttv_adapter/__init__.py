from .adapter import validate_and_normalize
from .executor import execute_ttv
from .schema import TTVRequest, TTVResponse
from pydantic import ValidationError

def run_ttv(request_json):
    """
    Universal entry point for TTV execution.
    
    Flow:
    1. Adapter: Validate + normalize input
    2. Executor: Execute TTV
    3. Return: Structured response
    
    Args:
        request_json: Dict matching TTVRequest schema
        
    Returns:
        TTVResponse dict (JSON-serializable)
        Always returns structured response (never raises)
    """
    request_id = request_json.get('request_id', 'unknown')
    
    try:
        # Step 1: Adapter - Validate & normalize
        validated_request = validate_and_normalize(request_json)
        
        # Step 2: Executor - Execute TTV
        response = execute_ttv(validated_request)
        
        # Step 3: Return - Already structured
        return response
        
    except ValidationError as ve:
        # Contract violation - return structured error
        return TTVResponse(
            request_id=request_id,
            status='failed',
            video_path='',
            srt_path='',
            metadata={},
            trace={'error': f'Validation failed: {str(ve)}'}
        ).dict()

__all__ = ['run_ttv', 'validate_and_normalize', 'execute_ttv', 'TTVRequest', 'TTVResponse']
