# from ttv.core import UnifiedVideoGenerator

"""
Pure TTV Engine Callable

This module wraps UnifiedVideoGenerator.

Responsibility:
- Abstract actual engine invocation
- Pure execution (no validation, no governance, no registry)
- Return raw engine output

Does NOT:
- Validate input
- Track execution
- Implement governance
- Make decisions
"""

def call_ttv_engine(normalized_input):
    """
    Call TTV engine with normalized input.
    
    Args:
        normalized_input: Dict with keys {type, data, style, speech_rate}
        
    Returns:
        Raw engine output:
        {
            "video_path": str,
            "srt_path": str,
            "metadata": {
                "duration": int,
                "total_clips": int,
                "style": str
            },
            "generation_id": str
        }
        
    Raises:
        Exception: On engine failure (propagated, not caught)
    """
    # Placeholder: Replace with actual engine call
    # result = UnifiedVideoGenerator.generate(normalized_input)
    # return result
    
    # For testing:
    return {
        "video_path": "/output/video.mp4",
        "srt_path": "/output/video.srt",
        "metadata": {
            "duration": 120,
            "total_clips": 8,
            "style": normalized_input.get("style", "unknown")
        },
        "generation_id": "gen_" + str(hash(str(normalized_input)))[:8]
    }
