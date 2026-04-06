# Phase 5 — Output Structuring (Stateless Response Building)

## Response Building Model

All output is structured independently - no state, no storage, no persistence.

---

## Success Response

```python
{
    "request_id": "req_001_lesson",
    "status": "success",
    "video_path": "/output/video.mp4",
    "srt_path": "/output/video.srt",
    "metadata": {
        "duration": 120,
        "total_clips": 8,
        "style": "realistic"
    },
    "trace": {
        "generation_id": "gen_abc123xyz",
        "telemetry_session_id": "telemetry_uuid_1234",
        "error": "",
        "duration_sec": 2.45,
        "input_type": "lesson"
    }
}
```

### Components

| Field | Purpose |
|-------|---------|
| `request_id` | Echo caller's request ID for end-to-end tracing |
| `status` | 'success' or 'failed' |
| `video_path` | Output video file path (empty if failed) |
| `srt_path` | Output subtitle file path (empty if failed) |
| `metadata.duration` | Video duration in seconds |
| `metadata.total_clips` | Scene segment count |
| `metadata.style` | Applied visual style |
| `trace.generation_id` | Engine's unique generation ID |
| `trace.telemetry_session_id` | Adapter session UUID (unique per request) |
| `trace.error` | Error message (empty on success) |
| `trace.duration_sec` | Total execution time |
| `trace.input_type` | Echoed input type for context |

---

## Failure Response

```python
{
    "request_id": "req_xyz_invalid",
    "status": "failed",
    "video_path": "",
    "srt_path": "",
    "metadata": {},
    "trace": {
        "generation_id": None,
        "telemetry_session_id": "telemetry_uuid_5678",
        "error": "Validation failed: Invalid style. Must be: realistic | anime | artistic",
        "duration_sec": 0.01
    }
}
```

### Failure Types

| Error Type | Cause | Where Detected |
|------------|-------|-----------------|
| Validation failed | Invalid schema | Adapter |
| Engine execution error | TTV engine failure | Executor → Engine |
| Missing output | Engine didn't produce paths | Response builder |

---

## Telemetry: Emit-Only Model

### What IS Included (Emitted)
- `telemetry_session_id`: UUID for this request
- `generation_id`: Engine's reference
- `duration_sec`: Execution time
- `error`: If present
- `input_type`: For context

### What IS NOT Included (No Storage)
- ✗ History of previous requests
- ✗ Registry of executions
- ✗ Governance decisions
- ✗ User tracking
- ✗ Local logs

### Caller Responsibilities
Receiver of response must:
- Store logs (not TTV)
- Aggregate telemetry (not TTV)
- Enforce governance (not TTV)
- Track registry (not TTV)

---

## Response Builder Functions

### `build_success_response(request_id, input_type, ttv_output, execution_time_sec)`

```python
def build_success_response(request_id, input_type, ttv_output, execution_time_sec):
    telemetry_session_id = str(uuid.uuid4())  # Emit-only
    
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
```

### `build_failure_response(request_id, error_message, execution_time_sec)`

```python
def build_failure_response(request_id, error_message, execution_time_sec):
    telemetry_session_id = str(uuid.uuid4())  # Emit-only
    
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
```

---

## Consumer Integration

### Pattern 1: Direct Check
```python
response = run_ttv(request)

if response['status'] == 'success':
    video = response['video_path']
    srt = response['srt_path']
    # Process outputs
else:
    error = response['trace']['error']
    session = response['trace']['telemetry_session_id']
    # Log error with session ID
```

### Pattern 2: Sarathi Integration (Governance)
```python
response = run_ttv(request)

# Sarathi uses trace for governance
trace = response['trace']
telemetry_session_id = trace['telemetry_session_id']
generation_id = trace['generation_id']
duration = trace['duration_sec']

# Sarathi logs/tracks (not TTV)
governance_layer.track_execution(telemetry_session_id, response['status'])
```

### Pattern 3: Mitra Integration (External Systems)
```python
# Mitra receives response
response = call_ttv_adapter(request)

# Only consumes success outputs + trace for debugging
if response['status'] == 'success':
    call_downstream_system(response['video_path'])
else:
    log_with_session(response['trace']['telemetry_session_id'])
```

---

## Response Guarantees

✓ **Always Structured** — Never raises, always returns TTVResponse
✓ **Always Traceable** — telemetry_session_id in every response
✓ **Always JSON-Serializable** — .dict() output is pure JSON
✓ **Deterministic** — Same input structure → Same response structure
✓ **Stateless** — No side effects, no persistent storage
✓ **Caller-Agnostic** — Works for any system using standard JSON
