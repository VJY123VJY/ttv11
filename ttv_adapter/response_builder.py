import uuid
import time
from .schema import TTVResponse

"""
Output Structuring Module

Responsibility:
- Wrap raw TTV output into TTVResponse
- Add telemetry metadata (emit-only, no storage)
- Structure response for downstream consumers

Does NOT:
- Execute TTV
- Validate input (already done by adapter)
- Track registry
- Store logs
"""

def build_success_response(request_id, input_type, ttv_output, execution_time_sec):
    """
    Structure successful TTV execution into TTVResponse.
    
    Args:
        request_id: Original request ID (for tracing)
        input_type: Lesson | script | narrative (for metadata)
        ttv_output: Raw output from TTV engine
        execution_time_sec: Execution duration
        
    Returns:
        TTVResponse dict (JSON-serializable)
    """
    telemetry_session_id = str(uuid.uuid4())
    
    return TTVResponse(
        request_id=request_id,
        status='success',
        video_path=ttv_output.get("video_path", ""),
        srt_path=ttv_output.get("srt_path", ""),
        metadata=ttv_output.get("metadata", {}),
        trace={
            "generation_id": ttv_output.get("generation_id"),
            "telemetry_session_id": telemetry_session_id,
            "error": "",
            "duration_sec": round(execution_time_sec, 2),
            "input_type": input_type
        }
    ).dict()

def build_failure_response(request_id, error_message, execution_time_sec):
    """
    Structure failed TTV execution into TTVResponse.
    
    Args:
        request_id: Original request ID (for tracing)
        error_message: Error description
        execution_time_sec: Execution duration (up to failure point)
        
    Returns:
        TTVResponse dict (JSON-serializable)
    """
    telemetry_session_id = str(uuid.uuid4())
    
    return TTVResponse(
        request_id=request_id,
        status='failed',
        video_path='',
        srt_path='',
        metadata={},
        trace={
            "generation_id": None,
            "telemetry_session_id": telemetry_session_id,
            "error": error_message,
            "duration_sec": round(execution_time_sec, 2)
        }
    ).dict()
