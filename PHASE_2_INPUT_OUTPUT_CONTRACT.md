# Phase 2 — Input/Output Contract Design

## Universal Input Schema: TTVRequest

### Fields
| Field | Type | Required | Values | Purpose |
|-------|------|----------|--------|---------|
| `request_id` | str | Yes | Any unique ID | Caller tracking & trace reference |
| `input_type` | str | Yes | lesson, script, narrative | Content format type |
| `input_data` | str or dict | Yes | Varies | Actual content (no auto-parsing) |
| `style` | str | Yes | realistic, anime, artistic | Visual rendering style |
| `speech_rate` | float | Yes | 0.5, 1, 2 | Audio playback speed multiplier |

### Validation Rules
- **No missing fields** — All fields required
- **No auto-correction** — Reject invalid values as-is
- **No parsing** — Accept input_data as provided
- **Strict enum validation** — Only allowed values accepted
- **Type enforcement** — Pydantic validation enforced

### Example Valid Request
```json
{
  "request_id": "abc123_lesson_gravity",
  "input_type": "lesson",
  "input_data": {
    "title": "Gravity",
    "content": "Gravity is a force that..."
  },
  "style": "realistic",
  "speech_rate": 1
}
```

### Example Invalid Request (Rejected)
```json
{
  "request_id": "xyz",
  "input_type": "lesson",
  "input_data": "",  // Empty — rejected
  "style": "neon",   // Invalid style — rejected
  "speech_rate": 1.5 // Invalid rate — rejected
}
```

---

## Universal Output Schema: TTVResponse

### Fields
| Field | Type | When Present | Purpose |
|-------|------|--------------|---------|
| `request_id` | str | Always | Echo caller request ID for tracing |
| `status` | str | Always | success or failed |
| `video_path` | str | On success | Path to MP4 video file |
| `srt_path` | str | On success | Path to SRT subtitle file |
| `metadata` | dict | On success | Duration, clips count, style applied |
| `trace` | dict | Always | generation_id, telemetry_session_id, error, duration_sec |

### Trace Object
Always includes:
- `generation_id`: TTV engine's generation reference (or null on failure)
- `telemetry_session_id`: Adapter's session UUID for this request
- `error`: Error message (empty string on success)
- `duration_sec`: Execution duration in seconds

### Example Success Response
```json
{
  "request_id": "abc123_lesson_gravity",
  "status": "success",
  "video_path": "/output/gravity_video.mp4",
  "srt_path": "/output/gravity_video.srt",
  "metadata": {
    "duration": 120,
    "total_clips": 8,
    "style": "realistic"
  },
  "trace": {
    "generation_id": "gen_xyz789",
    "telemetry_session_id": "telemetry_abc123",
    "error": "",
    "duration_sec": 2.34
  }
}
```

### Example Failure Response
```json
{
  "request_id": "xyz",
  "status": "failed",
  "video_path": "",
  "srt_path": "",
  "metadata": {},
  "trace": {
    "generation_id": null,
    "telemetry_session_id": "telemetry_def456",
    "error": "Validation failed: Invalid style. Must be: realistic | anime | artistic",
    "duration_sec": 0.01
  }
}
```

---

## Contract Guarantees

### Adapter Guarantees
1. ✓ Always returns structured TTVResponse
2. ✓ Always includes request_id and status
3. ✓ Always includes trace object with session_id
4. ✓ Validates before execution (fail fast)
5. ✓ No retries or auto-correction
6. ✓ Deterministic: same input → same validation outcome

### Caller Guarantees
1. Must provide all required fields
2. Must use valid enum values
3. Must handle empty strings for failed requests
4. Use trace.telemetry_session_id for debugging
5. Use status field to determine success/failure
