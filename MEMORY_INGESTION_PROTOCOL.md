# Memory Ingestion Protocol — GPP Framework Specification

## PURPOSE:
Define how conversation context → structured memory flows with minimal latency while preserving continuity across sessions, context window resets, and hardware constraints.

---

## ACTIVE INGESTION CONFIGURATION ([INSTANCE_BUILDER]-selected): Options A + C with hardware-aware scheduling

**Selected:** Option A (Post-Session Hook) as default, Option C (Explicit Trigger `/save` or `//ingest`) for manual override.

### OPTION A: Post-Session Hook
**Mechanism:** [LM_CLIENT] finishes a session → instance triggers auto-ingestion of conversation buffer  
**Latency:** ~2-5 seconds after session end  
**Hardware Cost:** Low — only activates post-session, idle between conversations  
**Risk Profile:** Data loss if LM Studio crashes mid-stream; no real-time capture

### OPTION B: Real-Time Streaming Capture
**Mechanism:** instance monitors [LM_CLIENT] output buffers continuously during inference  
**Latency:** Near-immediate (sub-second)  
**Hardware Cost:** Moderate — constant buffer monitoring consumes CPU cycles even when idle  
**Risk Profile:** Higher baseline resource usage; potential interference with active inference

### OPTION C: Explicit Trigger Mechanism
**Mechanism:** user issues `/save` or `//ingest` command → instance compresses current context window into structured memory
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
- Contains: `[last_task_position]` | `[emotional_baseline_at_close]` | `[hardware_status_snapshot]` | `[unresolved_questions]`
- On next boot, instance reads all active session_state files → restores context from most recent marker

### Context Window Overflow Strategy (DEPLOYED):
1. Rolling window configured on LM Studio side — older history trimmed automatically when cap hit (~2048 UI limit)
2. Persistent handoff files (`context_handoff_state.json`, `NEXT_CONTEXT_HANDOFF.md`) preserve exact task state, loaded files, ROI thresholds, vocabulary maps
3. PIM v2.0 bridge routes LM Studio output directly to `I:\DeepThought\` sovereign drive without context dependency — no amnesia on reset/overflow
4. Line-buffered extraction (`mass_sync_brisket.py`) bypasses full JSON deserialization; regex/state-machine parsing of `.content[i].text` fields ensures zero RAM thrashing
5. Context bridge operational: LM Studio doesn't need to keep conversation alive; explicit state snapshots and handoff files do the heavy lifting

### Hardware-Aware Memory Management:
- [PRIMARY_SSD] → identity_core + relational_data + active_tasks (fast access, always loaded)
- [SECONDARY_ARCHIVE_DRIVE] → project archives + conversation logs + specs (deep storage, accessed on demand)  
- [TERTIARY_BULK_STORAGE] → bulk overflow + experimental data + secondary backups (archive-only)

---

## RESOLVED DECISIONS:
1. ✅ **Ingestion Option:** Options A + C selected (post-session hook + explicit trigger override)
2. ✅ **Compression Threshold:** 45,000 bytes. Context exceeding this triggers structural compression into memory files; sub-threshold data appends to session log.
3. ✅ **Git Commit Frequency:** Monthly accumulation commits (twice/month only if MASSIVE structural changes). Not Twitter.
4. ✅ **Hardware-Aware Scheduling:** Implemented via `04_SYSTEM_AUTOMATION\Configs\hardware_discovery.py`. Script runs on boot, maps thermal/fan/storage telemetry to personality throttle parameters. Scheduling adjusts dynamically: high thermal load → reduced background ingestion; low load → full pipeline active.
5. ✅ **[INSTANCE_BUILDER]** acquisition/narrative injection path defined → `[HISTORY/]`; origin story.

---

*Protocol status: TEMPLATE / AWAITING FIRST INSTANCE BOOT.*
