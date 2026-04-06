# Phase 4 — Execution Wrapper (CORRECTED)

## Architecture: Pure Execution Model

```
┌─────────────────┐
│  Caller System  │  (Gurukul, Samachar, Core, etc.)
│  (Any System)   │
└────────┬────────┘
         │ JSON request
         ▼
┌─────────────────────────────────────────────┐
│        ADAPTER LAYER (Contract Boundary)    │
├─────────────────────────────────────────────┤
│  validate_and_normalize(request_json)       │
│  ├─ Validate TTVRequest schema              │
│  ├─ Reject if invalid (no correction)       │
│  └─ Return TTVRequest object                │
│                                             │
│  Does NOT:                                  │
│  ✗ Execute anything                         │
│  ✗ Make decisions                          │
│  ✗ Track state                             │
└─────────────────┬───────────────────────────┘
                  │ TTVRequest
                  ▼
┌─────────────────────────────────────────────┐
│  EXECUTOR (Pure Execution Unit)             │
├─────────────────────────────────────────────┤
│  execute_ttv(request: TTVRequest)           │
│  ├─ Normalize input (format only)           │
│  ├─ Call TTV engine                        │
│  ├─ Capture raw output                      │
│  └─ Return structured response              │
│                                             │
│  Characteristics:                           │
│  ✓ Deterministic (same input → same output) │
│  ✓ Stateless (no persistent state)          │
│  ✓ Pure (no side effects except telemetry)  │
│  ✓ Traceable (complete trace in response)   │
└─────────────────┬───────────────────────────┘
                  │ Normalized input
                  ▼
┌─────────────────────────────────────────────┐
│        TTV ENGINE (Pure Callable)           │
├─────────────────────────────────────────────┤
│  call_ttv_engine(normalized_input)          │
│  ├─ No validation                           │
│  ├─ No governance                           │
│  ├─ No registry                             │
│  ├─ Pure execution                          │
│  └─ Return raw output                       │
└─────────────────┬───────────────────────────┘
                  │ Raw output
                  ▼
┌─────────────────────────────────────────────┐
│      OUTPUT STRUCTURING (Response Builder)  │
├─────────────────────────────────────────────┤
│  build_success_response(...)                │
│  ├─ Wrap raw output                         │
│  ├─ Add telemetry metadata (emit-only)      │
│  ├─ Structure TTVResponse                   │
│  └─ Return response dict                    │
└─────────────────┬───────────────────────────┘
                  │ TTVResponse (JSON)
                  ▼
         ┌──────────────────┐
         │  Caller System   │  (Consumes response)
         └──────────────────┘
```

---

## Component Responsibilities

### 1. Adapter Layer (`adapter.py`)
**Single Function:** `validate_and_normalize(request_json)`

**Responsibility:**
- Contract enforcement (schema validation)
- Format normalization (no intelligence)
- Fail fast on invalid input

**Does NOT:**
- Execute TTV
- Make decisions
- Track state
- Implement governance

**Failure Mode:**
- Raises `ValidationError` → Caught by main entry point

---

### 2. TTV Engine (`ttv_engine.py`)
**Single Function:** `call_ttv_engine(normalized_input)`

**Responsibility:**
- Abstract actual engine invocation
- Pure execution (no validation, governance, or registry)
- Return raw output

**Does NOT:**
- Validate input
- Catch errors
- Track execution
- Make decisions

**Failure Mode:**
- Raises exception → Propagated to executor

---

### 3. Executor (`executor.py`)
**Single Function:** `execute_ttv(request: TTVRequest)`

**Responsibility:**
- Orchestrate flow: adapter → engine → response builder
- Handle exceptions
- Time execution

**Does NOT:**
- Validate input (adapter does)
- Implement governance
- Store registry
- Make smart decisions

**Failure Mode:**
- Exception caught → Converted to failure response

---

### 4. Response Builder (`response_builder.py`)
**Two Functions:** `build_success_response()` + `build_failure_response()`

**Responsibility:**
- Wrap raw output in TTVResponse
- Add telemetry metadata (emit-only)
- Structure response for consumers

**Does NOT:**
- Execute anything
- Store logs
- Track state
- Make decisions

---

## Public API

### Entry Point: `run_ttv(request_json)`

```python
from ttv_adapter import run_ttv

response = run_ttv({
    "request_id": "req_001",
    "input_type": "lesson",
    "input_data": {"title": "Physics", "content": "..."},
    "style": "realistic",
    "speech_rate": 1
})
```

**Behavior:**
- Always returns `TTVResponse` dict (never raises)
- Validation error → Returns failed response
- Execution error → Returns failed response
- Success → Returns success response with output paths

---

## Purity Enforcement

### Determinism
- Same input → Same validation outcome
- Same input → Same execution path
- No randomness in adapter or executor logic

### Statelessness  
- No persistent state ✓
- No execution registry ✓
- No governance tracking ✓
- No local storage ✓

### Telemetry (Emit-Only)
- Telemetry session ID generated per request
- Included in response trace (not stored)
- Caller responsible for logging/aggregation

---

## Error Handling

### Invalid Input
```
run_ttv({}) 
→ ValidationError caught
→ Failed response with error message
```

### Engine Failure
```
execute_ttv(valid_request)
→ Engine raises exception
→ Caught by executor
→ Failed response with error message
```

### Network/File Error
```
Engine call fails
→ Exception propagated
→ Executor catches
→ Failed response
```

---

## Integration Points

### How Does This Fit BHIV?

**Caller (Gurukul/Samachar):**
```python
from ttv_adapter import run_ttv
response = run_ttv(request_json)
```

**Sarathi (Governance Layer):**
- Uses telemetry_session_id from trace
- Validates business rules (NOT inside TTV)
- Tracks execution (NOT inside TTV)
- Enforces policies (NOT inside TTV)

**Data Flow:**
```
Caller JSON
  ↓
Adapter validates
  ↓
Executor orchestrates  
  ↓
TTV engine executes
  ↓
Response structured
  ↓
Caller gets response
  ↓
Sarathi uses trace for governance
```

---

## Statelessness Proof

**Adapter:** Pure function, converts dict to object
**Executor:** No file writes, no registry updates, deterministic
**TTV Engine:** Abstract (pure call-through)
**Response Builder:** Generates UUIDs (telemetry-only), structures data

**Conclusion:** TTV adapter is completely stateless ✓
