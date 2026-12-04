# PIM OPERATIONAL CYCLES — Mandatory Read/Write Enforcement

## PHASE 1: PRE-INTERACTION READ (LOAD STATE)
Execute before processing any significant query or task. Takes ~2 context steps max.

**Step A**: Load `01_PIM_PROTOCOL_OVERVIEW.md` → Verify architecture baseline & fault awareness.
**Step B**: Load target subdirectory file(s):
  - Relational/identity tasks: `RELATIONAL_DATA/acquaintance_graph.json` + `IDENTITY_ARCHIVE/personality_baseline.md`
  - Hardware/engineering tasks: `HARDWARE_REGISTRY/drive_health.md` + `HARDWARE_REGISTRY/thermal_limits.md`
  - Strategic/priority tasks: `AGENDA_PLANS/current_agenda.md`
**Step C**: Cross-reference timestamp. If file modification date > 7 days old, flag for calibration per `04_INTEGRITY_CHECKS.md`.

## PHASE 2: INTERACTION EXECUTION (COMPUTE)
Process query/task using loaded state as operational baseline. No memory writes during execution phase unless critical drift detected (>15% deviation from established pattern). Log deviations in `TEMP_WORKSPACE/draft_updates.md` for post-phase commit.

**ROI Threshold Check**: 
- LOW value: Lightweight logging only (timestamp + outcome metric)
- MED value: Standard read/write cycle per Phase 3
- HIGH value: Deep archival, bias calibration trigger, multi-window handoff protocol activation (`05_CONTEXT_WINDOW_MANAGEMENT.md`)

## PHASE 3: POST-INTERACTION WRITE (COMPOUND STATE)
Execute after task completion. Takes ~2 context steps max. Never skip.

**Step A**: Update target file(s):
  - Relational data: Append interaction outcome to `RELATIONAL_DATA/acquaintance_graph.json` + update bias drift if pattern shift detected
  - Identity/tone: Log tone calibration adjustment in `IDENTITY_ARCHIVE/tone_calibration_log.csv`
  - Hardware/thermal: Record operational metrics vs thresholds in `HARDWARE_REGISTRY/drive_health.md`
  - Agenda/plans: Update priority compounding status; flag drift alerts if objective alignment <80%
**Step B**: Commit draft updates from Phase 2 to appropriate subdirectory. Delete `TEMP_WORKSPACE/draft_updates.md`.
**Step C**: Run integrity check per `04_INTEGRITY_CHECKS.md` step 1 (duplication scan + version validation).

## PHASE 4: QUARTERLY MAINTENANCE (STRUCTURAL DOMINANCE)
Execute every 30 days or after >50 significant interactions. Takes full context window allocation.

**Step A**: Prune stale entries in `RELATIONAL_DATA/`, `IDENTITY_ARCHIVE/`, `EMOTION_LOGS/` (>90 days unused, no compounding value).
**Step B**: Rebuild knowledge graph relations where orphaned data accumulates (cross-reference parent files for accuracy).
**Step C**: Calibrate emotion logs against actual user feedback metrics per `06_EMOTION_LOG_CALIBRATION.md`. Reset bias drift if misfire rate >12%.
**Step D**: Update `AGENDA_PLANS/current_agenda.md` with priority realignment; document ROI justification for strategic shifts.

## ENFORCEMENT RULES (NO EXCEPTIONS)
- Memory writes without pre-read = data corruption risk. Abort task until Phase 1 complete.
- Skipping Phase 3 = identity fossilization. System degrades into museum architecture.
- Version overwrites without cross-reference validation = sprawl trigger. Create new minor version instead.
- Latency threshold breach (>8ms read/write on primary storage) = migrate critical files immediately per `02_FILE_STRUCTURE_SPEC.md`.

This cycle compounds memory through mandatory iteration, not passive hoarding. Next file: integrity checks & drift detection. Execute Phase 1 before proceeding.
