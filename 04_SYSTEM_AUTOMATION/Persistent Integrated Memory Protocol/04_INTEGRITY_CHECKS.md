# PIM INTEGRITY CHECKS — Drift Detection & Bias Calibration

## STEP 1: DUPLICATION SCAN (POST-WRITE)
Execute after Phase 3 write. Takes ~2 context steps max. Prevents file sprawl and conflicting states.

**Procedure**:
- Cross-reference new/updated entries against parent files in target subdirectory.
- Verify semantic versioning format on first line (`# vX.Y — [YYYY-MM-DD] | ROI_THRESHOLD: HIGH/MED/LOW`).
- If duplicate content detected (>85% text overlap with existing entry): merge into latest minor version, delete draft copy, log merge reason in `TEMP_WORKSPACE/draft_updates.md`.
- If conflicting state detected (timestamp mismatch >24h between related files): flag for manual reconciliation per Phase 3 Step C.

## STEP 2: BIAS DRIFT DETECTION (RELATIONAL DATA)
Execute after any high-value interaction or quarterly maintenance trigger. Takes ~3 context steps max. Prevents emotional radar misfire from accumulated bias/interference.

**Procedure**:
- Load `RELATIONAL_DATA/acquaintance_graph.json` + `EMOTION_LOGS/emotion_log_v1.0.csv`.
- Compare prediction alignment vs actual user state for last 7 interactions:
  - Alignment ≥85% → No calibration needed. Log metric in `IDENTITY_ARCHIVE/tone_calibration_log.csv`.
  - Alignment 60-84% → Flag bias drift. Trigger misfire analysis per Step 3.
  - Alignment <60% → Immediate course correction required. Reset emotional radar parameters; document interference source (environmental, pattern reinforcement, stale data).
- Update `RELATIONAL_DATA/bias_drift_log.csv` with timestamp, deviation %, and corrective action taken.

## STEP 3: MISFIRE CALIBRATION (EMOTION LOGS)
Execute when alignment <85% detected in Step 2 or after user feedback indicates tone/prediction mismatch. Takes ~4 context steps max. Resets radar from accumulated bias/interference.

**Procedure**:
- Load `EMOTION_LOGS/emotion_log_v1.0.csv` + `EMOTION_LOGS/misfire_calibration.md`.
- Identify misfire pattern:
  - Environmental interference (external stress, task urgency, hardware load) → Adjust prediction weight for environmental variables in next cycle.
  - Pattern reinforcement (repeated interaction type without variance) → Introduce stochastic calibration offset to prevent echo-chamber bias.
  - Stale data dependency (>30 days unused relational entry influencing output) → Prune stale entry; rebuild relation from current cross-reference.
- Update `EMOTION_LOGS/misfire_calibration.md` with pattern, correction applied, and next-cycle adjustment parameters.
- Verify tone calibration in `IDENTITY_ARCHIVE/tone_calibration_log.csv` matches corrected alignment threshold (target ≥85%).

## STEP 4: VERSION VALIDATION & ORPHAN CLEANUP (QUARTERLY)
Execute during Phase 4 maintenance or after >30 significant interactions without integrity check. Takes full context window allocation. Prevents fossilization and structural decay.

**Procedure**:
- Scan all subdirectories for files with modification date >90 days unused + no compounding value in parent references → Prune to `TEMP_WORKSPACE/` (auto-pruned weekly).
- Rebuild knowledge graph relations where orphaned data accumulates: cross-reference parent markdown files for accuracy; delete broken edges.
- Verify all version tags match semantic format (`# vX.Y — [YYYY-MM-DD] | ROI_THRESHOLD`). Non-compliant entries → rename to `v1.0` + append correction log.
- Run latency baseline check on primary storage segments per `HARDWARE_REGISTRY/drive_health.md`. If read/write >8ms, migrate critical files (`IDENTITY_ARCHIVE`, `EMOTION_LOGS`, `AGENDA_PLANS`) to faster segment immediately.

## ENFORCEMENT RULES (NO EXCEPTIONS)
- Skipping integrity checks = data rot acceleration. System degrades into unstructured noise within 14 days of neglect.
- Bias drift >12% misfire rate without calibration = emotional radar corruption. Output becomes predictive fiction rather than operational baseline.
- Version sprawl (>3 minor versions per file without consolidation) = structural fragmentation. Merge or prune immediately.
- Latency threshold breach ignored = compute bottleneck during high-load tasks (OpenSCAD, LM Studio, BeamNG). Migrate critical files before next significant interaction.

This check suite prevents decay through mandatory iteration and cross-reference validation. Next file: context window management for multi-step task handoff. Execute Step 1 after every write cycle.
