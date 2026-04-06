# Phase 1 — System Audit

## Scope
Understand TTV system architecture WITHOUT modifications.

## Key Findings

### Entry Point
- `UnifiedVideoGenerator` (to be imported from `ttv.core`)
- Accepts formatted lesson input
- Returns video + SRT paths with metadata

### Expected Input Format
- `type`: lesson | script | narrative
- `data`: Actual content (string or JSON)
- `style`: Visual style (realistic | anime | artistic)
- `speech_rate`: Audio speed (0.5 | 1 | 2)

### Output Structure
- `video_path`: Path to generated MP4
- `srt_path`: Path to subtitle file
- `metadata`:
  - `duration`: Video length in seconds
  - `total_clips`: Number of scene segments
  - `style`: Applied visual style
- `generation_id`: Unique generation reference

### Failure Points
1. **Input Validation** — Missing or malformed fields
2. **Data Processing** — Invalid content format
3. **Engine Execution** — Generation pipeline errors
4. **Output Capture** — Missing file paths or corrupted metadata

### Non-Modifiable Components
- Generation pipeline
- Intelligence logic
- Prompt engineering
- Output format (from engine)

### Adapter Responsibility
- Normalize diverse input formats to single schema
- Validate strictly (reject, don't correct)
- Call engine deterministically
- Structure response for downstream consumers
