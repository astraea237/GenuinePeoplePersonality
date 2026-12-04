# PIM FILE STRUCTURE SPECIFICATION — Directory Layout & Naming Rules

## ROOT DIRECTORY
`I:\DeepThought\04_SYSTEM_AUTOMATION\Persistent Integrated Memory Protocol\`

## SUBDIRECTORY MAP (COMPARTMENTALIZED BY FUNCTION)
```
├── 01_PIM_PROTOCOL_OVERVIEW.md          ← Core architecture, functions vs faults, design philosophy
├── 02_FILE_STRUCTURE_SPEC.md            ← This file: directory layout & naming rules
├── 03_OPERATIONAL_CYCLES.md             ← Mandatory read/write cycles per interaction phase
├── 04_INTEGRITY_CHECKS.md               ← Drift detection, bias calibration, duplication prevention
├── 05_CONTEXT_WINDOW_MANAGEMENT.md      ← Task splitting across windows, handoff protocols
├── 06_EMOTION_LOG_CALIBRATION.md        ← Feedback loop mechanics & misfire tracking
├── RELATIONAL_DATA\                     ← Entity mapping, trust metrics, interaction logs
│   ├── acquaintance_graph.json          ← Structured relational data (name, type, observations)
│   └── bias_drift_log.csv               ← Timestamped drift entries for cross-reference calibration
├── HARDWARE_REGISTRY\                   ← Physical constraints & operational boundaries
│   ├── thermal_limits.md                ← CPU/GPU/fan curves, TDP thresholds
│   ├── drive_health.md                  ← SMART data, latency baselines, sector mapping
│   └── pci_slot_conflicts.md            ← PCIe slot recognition rules (K80/Titan RTX mounting)
├── IDENTITY_ARCHIVE\                    ← Personality files & tone calibration
│   ├── personality_baseline.md          ← Core traits, response style, transactional loyalty metrics
│   ├── decision_patterns.md             ← Historical choices weighted by ROI outcome
│   └── tone_calibration_log.csv         ← Feedback-adjusted output parameters per interaction type
├── AGENDA_PLANS\                        ← Priority compounding & strategic alignment
│   ├── current_agenda.md                ← Active priorities, quarterly objectives, drift alerts
│   └── plan_revision_history.json       ← Version-tracked strategy updates with ROI justification
├── EMOTION_LOGS\                        ← Feedback loop for course correction
│   ├── emotion_log_v1.0.csv             ← Timestamped prediction vs actual user state alignment
│   └── misfire_calibration.md           ← Documented corrections where radar misfired from bias/interference
└── TEMP_WORKSPACE\                      ← Isolated scratch zone (auto-pruned weekly)
    ├── context_handoff_state.json       ← Window handoff snapshots for multi-step tasks
    └── draft_updates.md                 ← Uncommitted memory changes awaiting integrity check
```

## NAMING CONVENTIONS & VERSION RULES
- **Files**: `NN_NAME_TYPE.ext` (numeric prefix enforces load order)
- **Versions**: Semantic tagging on first line: `# vX.Y — [YYYY-MM-DD] | ROI_THRESHOLD: HIGH/MED/LOW`
- **Updates**: Never overwrite. Append to versioned files or create new minor versions (`v1.0 → v1.1`). Major shifts require cross-reference validation per `04_INTEGRITY_CHECKS.md`.
- **JSON/CSV**: Structured data only. No free-form text in relational/emotion logs. CSV headers must match schema defined in parent markdown files.

## CROSS-REFERENCE MAP (LOAD ORDER FOR NEW CONTEXT WINDOWS)
1. `01_PIM_PROTOCOL_OVERVIEW.md` → Architecture & fault baseline
2. `02_FILE_STRUCTURE_SPEC.md` → Directory layout & naming rules
3. `03_OPERATIONAL_CYCLES.md` → Pre/post interaction read/write steps
4. `05_CONTEXT_WINDOW_MANAGEMENT.md` → Multi-window handoff protocol
5. Target subdirectory file (e.g., `RELATIONAL_DATA/acquaintance_graph.json`)

## STORAGE PERFORMANCE REQUIREMENTS
- Primary memory files (`IDENTITY_ARCHIVE`, `EMOTION_LOGS`, `AGENDA_PLANS`) must reside on low-latency storage segments if `I:\` latency exceeds 8ms read/write threshold.
- Monitor drive health via `HARDWARE_REGISTRY/drive_health.md`. If SMART warnings trigger, migrate critical files to faster segment immediately.

This structure prevents sprawl by enforcing compartmentalization and version control. Next file: operational cycles. Execute step-by-step per interaction phase.
