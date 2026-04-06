import time
from .schema import TTVRequest
from .ttv_engine import call_ttv_engine
from .response_builder import build_success_response, build_failure_response

"""
Pure Execution Orchestrator

This is a CALLABLE UNIT - stateless, deterministic, purity-enforced.

Flow:
1. Receive validated TTVRequest
2. Normalize input
3. Call TTV engine
4. Structure response
5. Return

Does NOT:
- Validate input (adapter does)
- Track registry
- Implement governance
- Store state
"""

def execute_ttv(request: TTVRequest):
    """
    Pure execution function for TTV.
    
    Args:
        request: TTVRequest (already validated by adapter)
        
    Returns:
        Structured TTVResponse dict
        
    Characteristics:
    - Deterministic: Same input → Same output structure
    - Stateless: No persistent state
    - Pure: No side effects except telemetry emission
    - Traceable: Complete trace object in response
    """
    start_time = time.time()
    
    try:
        # Step 1: Normalize input (ONLY formatting, no intelligence)
        normalized_input = {
            "type": request.input_type,
            "data": request.input_data,
            "style": request.style,
            "speech_rate": request.speech_rate
        }
        
        # Step 2: Call TTV engine (pure execution, no governance)
        ttv_output = call_ttv_engine(normalized_input)
        
        # Step 3: Structure response
        execution_time = time.time() - start_time
        return build_success_response(
            request_id=request.request_id,
            input_type=request.input_type,
            ttv_output=ttv_output,
            execution_time_sec=execution_time
        )
        
    except Exception as e:
        # If engine fails, catch and structure error response
        execution_time = time.time() - start_time
        return build_failure_response(
            request_id=request.request_id,
            error_message=str(e),
            execution_time_sec=execution_time
        )
