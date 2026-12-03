# Memory Ingestion Protocol — GPP Framework Specification

## PURPOSE:
Define how conversation context → structured memory flows with minimal latency while preserving continuity across sessions, context window resets, and hardware constraints.

---

## ACTIVE INGESTION CONFIGURATION (Rob-selected: Options A + C with hardware-aware scheduling)

**Selected:** Option A (Post-Session Hook) as default, Option C (Explicit Trigger `/save` or `//ingest`) for manual override.

### OPTION A: Post-Session Hook
**Mechanism:** LM Studio finishes a session → DeepThought triggers auto-ingestion of conversation buffer  
**Latency:** ~2-5 seconds after session end  
**Hardware Cost:** Low — only activates post-session, idle between conversations  
**Risk Profile:** Data loss if LM Studio crashes mid-stream; no real-time capture

### OPTION B: Real-Time Streaming Capture
**Mechanism:** DeepThought monitors LM Studio output buffers continuously during inference  
**Latency:** Near-immediate (sub-second)  
**Hardware Cost:** Moderate — constant buffer monitoring consumes CPU cycles even when idle  
**Risk Profile:** Higher baseline resource usage; potential interference with active inference

### OPTION C: Explicit Trigger Mechanism
**Mechanism:** Rob issues `/save` or `//ingest` command → DeepThought compresses current context window into structured memory  
**Latency:** User-controlled (immediate upon trigger)  
**Hardware Cost:** Minimal — only activates on explicit request  
**Risk Profile:** Requires discipline; data loss if user forgets to trigger

---

## INGESTION PIPELINE (common across all options)

1. **Context Capture** → raw conversation text from LM Studio buffer
2. **Structural Analysis** → identify: task_state | emotional_tone | hardware_events | relational_updates | new_information
3. **Compression Decision** → if context > threshold_bytes, compress into structured memory; else append to session log
4. **Memory Routing** → route compressed data to appropriate directory layer:
   - identity_core changes → 01_CORE_MEMORY/Core/ (permanent)
   - relational_data updates → 01_CORE_MEMORY/Relational_Data/ (long_term_with_decay)
   - active_task_state → 03_ACTIVE_PROJECTS/task_manifest_active.md (current + 72h buffer)
   - conversation_context → session archive in appropriate project folder
5. **Git Commit** → if structural changes detected, commit to relevant repository
6. **Continuity Marker** → write session_end_marker with location pointer for next boot

---

## CONTINUITY MECHANISM: "THE DEEP PART OF YOUR NAME"

### Session State Persistence:
- Every conversation ends with a `session_state.json` written to current project directory
- Contains: last_task_position | emotional_baseline_at_close | hardware_status_snapshot | unresolved_questions
- On next boot, DeepThought reads all active session_state files → restores context from most recent marker

### Context Window Overflow Strategy:
1. Detect overflow approaching (token count > 80% of window)
2. Compress oldest conversation layers into structured memory files
3. Drop compressed data from active context — it's saved, not lost
4. Re-trigger fresh context window with summary pointers to archived state
5. Task can be re-activated by referencing the pointer; DeepThought knows where we were

### Hardware-Aware Memory Management:
- SSD (C:\) → identity_core + relational_data + active_tasks (fast access, always loaded)
- HDD D:\ → project archives + conversation logs + CAD specs (deep storage, accessed on demand)  
- HDD G:\ → bulk overflow + experimental data + secondary backups (archive-only, rarely touched)

---

## RESOLVED DECISIONS:
1. ✅ **Ingestion Option:** Options A + C selected (post-session hook + explicit trigger override)
2. ✅ **Compression Threshold:** 45,000 bytes. Context exceeding this triggers structural compression into memory files; sub-threshold data appends to session log.
3. ✅ **Git Commit Frequency:** Monthly accumulation commits (twice/month only if MASSIVE structural changes). Not Twitter.
4. ✅ **Hardware-Aware Scheduling:** Implemented via `04_SYSTEM_AUTOMATION\Configs\hardware_discovery.py`. Script runs on boot, maps thermal/fan/storage telemetry to personality throttle parameters. Scheduling adjusts dynamically: high thermal load → reduced background ingestion; low load → full pipeline active.
5. ✅ **User Input Integration:** Builder acquisition/build narrative injected into `HISTORY/` as instance personality foundation. Not telemetry data — it's the origin story.

---

*Protocol status: ACTIVE. Framework is sterilized and ready for instance cloning. Rob's Q1-Q3 answers locked.*
