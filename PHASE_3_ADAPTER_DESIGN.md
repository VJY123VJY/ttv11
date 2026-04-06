# Phase 3 — Adapter Module Design

## Module Structure

```
ttv_adapter/
  __init__.py          # Public exports
  adapter.py           # Entry point: run_ttv()
  schema.py            # Pydantic models (validation)
  executor.py          # Execution wrapper & telemetry
```

---

## Component 1: schema.py

**Responsibility:** Input/output validation using Pydantic

**Classes:**
- `TTVRequest` — Validates incoming request against strict schema
- `TTVResponse` — Structures outgoing response

**Key Features:**
- Field validators for each enum
- Rejects invalid values immediately
- No auto-parsing or correction
- Type enforcement

**Exports:** TTVRequest, TTVResponse

---

## Component 2: executor.py

**Responsibility:** Core execution flow with telemetry

**Function:** `execute_ttv(req: TTVRequest)`

**Flow:**
1. Generate `telemetry_session_id` (UUID)
2. Normalize input to engine-compatible format
   - No intelligence, only formatting
   - Preserves input_data as-is
3. Record start time
4. Call `UnifiedVideoGenerator.generate()`
5. Capture response:
   - video_path
   - srt_path
   - metadata
   - generation_id
6. Record end time
7. Build trace object
8. Return structured response

**Error Handling:**
- Catches exceptions
- Returns failed status
- Includes error message in trace
- Does NOT retry

**Exports:** execute_ttv()

---

## Component 3: adapter.py

**Responsibility:** Public interface & validation orchestration

**Function:** `run_ttv(request_json)`

**Flow:**
1. Parse request_json dict
2. Validate via `TTVRequest(**request_json)`
3. On validation error:
   - Return failed TTVResponse
   - Include validation error in trace
4. On validation success:
   - Call `execute_ttv(req)`
   - Return response

**Characteristics:**
- Single entry point for all callers
- Dies fast on invalid input
- Returns structured response in all cases
- No orchestration logic

**Exports:** run_ttv()

---

## Component 4: __init__.py

**Responsibility:** Public API surface

**Exports:**
```python
from .adapter import run_ttv
from .schema import TTVRequest, TTVResponse
from .executor import execute_ttv
```

**Usage:**
```python
from ttv_adapter import run_ttv
```

---

## Isolation Boundaries

### What Adapter DOES
✓ Validate input structure
✓ Format input for TTV engine
✓ Call engine deterministically
✓ Capture & structure output
✓ Record telemetry session IDs
✓ Return structured response

### What Adapter DOES NOT
✗ Decide which engine to use
✗ Modify generation logic
✗ Retry on failure
✗ Auto-correct invalid input
✗ Parse or interpret content
✗ Search for alternative formats
✗ Implement business logic

---

## Caller Integration Points

### Direct Usage
```python
from ttv_adapter import run_ttv

response = run_ttv({
    "request_id": "unique_id",
    "input_type": "lesson",
    "input_data": {...},
    "style": "realistic",
    "speech_rate": 1
})
```

### Via Samachar/Gateways
```python
# Samachar calls adapter
response = run_ttv(request_dict)

# Response is JSON-serializable via response.__dict__
return json.dumps(response)
```

### Error Handling Pattern
```python
response = run_ttv(request)
if response['status'] == 'success':
    video = response['video_path']
else:
    error = response['trace']['error']
    session_id = response['trace']['telemetry_session_id']
    # Log/debug using session_id
```

---

## Dependencies

- **pydantic** — Input validation (>=1.10.0)
- **uuid** — Session ID generation (stdlib)
- **time** — Telemetry timing (stdlib)
- **ttv.core** — UnifiedVideoGenerator (TBD, uncomment in executor.py)

---

## Determinism & Traceability

**Deterministic:**
- Same input → Same validation outcome (success or specific error)
- Same input → Same output structure
- No randomness in adapter logic

**Traceable:**
- Every request gets unique `telemetry_session_id`
- `trace.generation_id` links to engine's ID
- `trace.error` provides debug info
- `request_id` enables end-to-end tracking
