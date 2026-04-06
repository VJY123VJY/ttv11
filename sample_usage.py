"""
Sample usage and test cases for TTV adapter.

Demonstrates:
1. Valid request → Success response
2. Invalid request → Structured failure
3. Missing field → Validation error
"""

from ttv_adapter import run_ttv
import json

# ============================================================================
# Test 1: Valid Request (All fields correct)
# ============================================================================

print("=" * 80)
print("TEST 1: Valid Request (Success Case)")
print("=" * 80)

valid_request = {
    "request_id": "req_lesson_001",
    "input_type": "lesson",
    "input_data": {
        "title": "Understanding Gravity",
        "content": "Gravity is a fundamental force of nature that attracts..."
    },
    "style": "realistic",
    "speech_rate": 1
}

print("\nInput:")
print(json.dumps(valid_request, indent=2))

response = run_ttv(valid_request)

print("\nOutput:")
print(json.dumps(response, indent=2))

print("\nAnalysis:")
print(f"  Status: {response['status']}")
print(f"  Request ID Echo: {response['request_id']} (matches input)")
print(f"  Telemetry Session: {response['trace']['telemetry_session_id']}")
print(f"  Generation ID: {response['trace']['generation_id']}")
print(f"  Duration: {response['trace']['duration_sec']} seconds")
print()

# ============================================================================
# Test 2: Invalid Request (Wrong style value)
# ============================================================================

print("=" * 80)
print("TEST 2: Invalid Request (Invalid Style)")
print("=" * 80)

invalid_style_request = {
    "request_id": "req_002_invalid_style",
    "input_type": "lesson",
    "input_data": "Some content",
    "style": "hologram",  # INVALID: not in {realistic, anime, artistic}
    "speech_rate": 1
}

print("\nInput:")
print(json.dumps(invalid_style_request, indent=2))

response = run_ttv(invalid_style_request)

print("\nOutput:")
print(json.dumps(response, indent=2))

print("\nAnalysis:")
print(f"  Status: {response['status']} (validation failed)")
print(f"  Error: {response['trace']['error']}")
print(f"  Request ID Preserved: {response['request_id']}")
print(f"  Telemetry Session: {response['trace']['telemetry_session_id']} (always unique)")
print()

# ============================================================================
# Test 3: Missing Field (No input_data)
# ============================================================================

print("=" * 80)
print("TEST 3: Missing Required Field")
print("=" * 80)

missing_field_request = {
    "request_id": "req_003_missing_field",
    "input_type": "lesson",
    # MISSING: "input_data" (required)
    "style": "realistic",
    "speech_rate": 1
}

print("\nInput:")
print(json.dumps(missing_field_request, indent=2))

response = run_ttv(missing_field_request)

print("\nOutput:")
print(json.dumps(response, indent=2))

print("\nAnalysis:")
print(f"  Status: {response['status']} (validation failed)")
print(f"  Error: {response['trace']['error']}")
print(f"  Video Path: {response['video_path']} (empty on failure)")
print(f"  Generation ID: {response['trace']['generation_id']} (None on failure)")
print()

# ============================================================================
# Test 4: Invalid speech_rate
# ============================================================================

print("=" * 80)
print("TEST 4: Invalid Speech Rate")
print("=" * 80)

invalid_speech_request = {
    "request_id": "req_004_invalid_speech",
    "input_type": "script",
    "input_data": "Script content...",
    "style": "anime",
    "speech_rate": 1.5  # INVALID: not in {0.5, 1, 2}
}

print("\nInput:")
print(json.dumps(invalid_speech_request, indent=2))

response = run_ttv(invalid_speech_request)

print("\nOutput:")
print(json.dumps(response, indent=2))

print("\nAnalysis:")
print(f"  Status: {response['status']} (validation failed)")
print(f"  Error: {response['trace']['error']}")
print()

# ============================================================================
# Test 5: Different Input Types (narrative)
# ============================================================================

print("=" * 80)
print("TEST 5: Different Input Type (narrative)")
print("=" * 80)

narrative_request = {
    "request_id": "req_005_narrative",
    "input_type": "narrative",
    "input_data": "Once upon a time, in a kingdom far away...",
    "style": "artistic",
    "speech_rate": 0.5
}

print("\nInput:")
print(json.dumps(narrative_request, indent=2))

response = run_ttv(narrative_request)

print("\nOutput:")
print(json.dumps(response, indent=2))

print("\nAnalysis:")
print(f"  Status: {response['status']}")
print(f"  Input Type: {response['trace']['input_type']} (preserved in trace)")
print()

# ============================================================================
# Summary
# ============================================================================

print("=" * 80)
print("SUMMARY")
print("=" * 80)
print("""
Adapter Behavior:
1. ✓ Validates all input fields against schema
2. ✓ Rejects invalid values (no auto-correction)
3. ✓ Always returns structured response
4. ✓ Includes telemetry_session_id in every response
5. ✓ Preserves request_id for tracing
6. ✓ On success: Returns video paths + metadata
7. ✓ On failure: Returns error message + session ID

Key Properties:
✓ Deterministic: Same input → Same validation outcome
✓ Stateless: No persistent state, pure functions
✓ Caller-Agnostic: Works with any system via JSON
✓ Traceable: Every response has telemetry_session_id
✓ Contract-Enforced: Strict validation, never corrects
""")

