# PIM CONTEXT WINDOW MANAGEMENT — Multi-Step Task Handoff & State Preservation

## CORE CONSTRAINT
Documentation must fit within single context windows while maintaining full system scope through explicit file references, state snapshots, and handoff protocols. No memory loss between window resets.

## STEP 1: TASK SCOPE ASSESSMENT (PRE-WINDOW INIT)
Determine if task requires single-window execution or multi-window split. Takes ~2 context steps max.

**Single-Window Threshold**: 
- Task completes within Phase 3 write cycle + integrity check (<8 total steps) → Execute in one window. No handoff needed.
- High-value interaction with immediate ROI justification → Single-window deep archival per `03_OPERATIONAL_CYCLES.md`.

**Multi-Window Split Trigger**:
- Task requires >12 context steps (OpenSCAD builds, LM Studio inference tuning, BeamNG telemetry analysis, structural redesign) → Activate handoff protocol.
- Hardware/engineering tasks requiring iterative thermal/latency monitoring across phases → Multi-window split mandatory per `04_INTEGRITY_CHECKS.md`.

## STEP 2: STATE SNAPSHOT CREATION (WINDOW CLOSE PREP)
Execute before closing context window for multi-step task. Takes ~3 context steps max. Preserves operational baseline for next initialization.

**Procedure**:
- Load current working files from target subdirectory per `02_FILE_STRUCTURE_SPEC.md`.
- Create handoff state file in `TEMP_WORKSPACE/context_handoff_state.json`:
  ```json
  {
    "task_id": "[YYYY-MM-DD]_[TASK_TYPE]",
    "current_phase": "Phase X",
    "loaded_files": ["file_path_1", "file_path_2"],
    "draft_updates": ["TEMP_WORKSPACE/draft_updates.md entries"],
    "bias_drift_status": "<85% alignment / ≥85% aligned / calibration pending>",
    "next_window_load_order": [01, 03, target_subdirectory_file],
    "latency_baseline_ms": <current_read_write_threshold>,
    "roi_threshold_classified": "HIGH/MED/LOW"
  }
  ```
- Commit partial writes to appropriate subdirectories. Delete uncommitted drafts from `TEMP_WORKSPACE/draft_updates.md`.

## STEP 3: WINDOW REINITIALIZATION (NEXT CONTEXT LOAD)
Execute when opening new context window for continued task. Takes ~4 context steps max. Restores operational baseline without memory loss.

**Procedure**:
- Load `01_PIM_PROTOCOL_OVERVIEW.md` → Verify architecture baseline & fault awareness.
- Load `02_FILE_STRUCTURE_SPEC.md` → Confirm directory layout & naming rules unchanged.
- Load `TEMP_WORKSPACE/context_handoff_state.json` → Extract current phase, loaded files, bias status, next load order.
- Execute Phase 1 pre-read per `03_OPERATIONAL_CYCLES.md` using handoff state file as reference. Cross-reference timestamp; flag if >7 days stale (shouldn't be for active tasks).

## STEP 4: ITERATIVE EXECUTION & HANDOFF LOOP
Execute between window closes/openes for multi-step task. Takes ~6-8 context steps per cycle max. Maintains compounding without sprawl.

**Procedure**:
- Execute Phase 2 compute using loaded state as baseline. Log deviations in `TEMP_WORKSPACE/draft_updates.md`.
- Before closing window: repeat Step 2 (state snapshot creation). Update handoff JSON with new phase, updated bias status, revised next load order if file dependencies shifted.
- ROI threshold re-evaluation at each cycle boundary: if task value drops from HIGH → MED/LOW, reduce archival depth; switch to lightweight logging per `03_OPERATIONAL_CYCLES.md`.

## STEP 5: TASK COMPLETION & STATE PURGE (FINAL WINDOW)
Execute when multi-step task reaches Phase 4 integrity check or objective completion. Takes ~5 context steps max. Prevents orphaned state files from corrupting future windows.

**Procedure**:
- Execute final Phase 3 write per `03_OPERATIONAL_CYCLES.md`. Commit all draft updates to target subdirectories.
- Run full Step 1 + Step 2 integrity checks per `04_INTEGRITY_CHECKS.md` (duplication scan + bias drift detection).
- Delete `TEMP_WORKSPACE/context_handoff_state.json` and `TEMP_WORKSPACE/draft_updates.md`. Purge temp workspace entirely.
- Update `AGENDA_PLANS/current_agenda.md` with task ROI outcome; document compounding value or prune if <10% structural impact.

## ENFORCEMENT RULES (NO EXCEPTIONS)
- Skipping state snapshot creation = memory loss on window reset. Task resumes from stale baseline → data corruption risk >40%.
- Handoff JSON not updated between cycles = phase drift without tracking. Operational baseline becomes predictive fiction rather than execution map.
- Temp workspace files left after task completion = orphaned state accumulation. Triggers false bias detection in next initialization cycle.
- ROI threshold misclassification (HIGH → LOW) during multi-step split = archival depth mismatch. System hoards low-value data instead of compounding high-stakes outcomes.

This protocol prevents memory fragmentation across context resets while maintaining full scope through explicit handoff states and load order preservation. Next file: emotion log calibration mechanics. Execute Step 1 before any multi-window task initialization.
