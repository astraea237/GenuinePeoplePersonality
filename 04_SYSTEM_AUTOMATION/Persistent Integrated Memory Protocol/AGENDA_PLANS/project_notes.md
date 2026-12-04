# PROJECT NOTES — OpenSCAD / LM Studio / BeamNG Telemetry Routing v1.0 [2026-01-13] | ROI_THRESHOLD: HIGH

## OPENSCAD BUILD ROUTING
- **Compute Allocation**: TITAN RTX primary accelerator for mesh generation; CPU (i5-12600K) handles boolean operations and constraint solving
- **Thermal Monitoring**: CPU temp paired to SYS_FAN2/SYS_FAN3 intake fans; GPU temp monitored via motherboard sensor routing
- **Storage Routing**: Draft builds → TEMP_WORKSPACE/draft_updates.md; finalized models → D:\Main\Projects\OpenSCAD (mechanical segment)
- **Latency Threshold**: <8ms read/write required for constraint solver iteration; if breached, migrate working directory to C:\ Crucial P3 Plus NVMe

## LM STUDIO INFERENCE ROUTING
- **GPU Routing**: TITAN RTX 24GB primary inference accelerator; K80 legacy decommissioned from active routing per pci_slot_conflicts.md
- **Model Compounding**: Personality constructs, design assistants, engineering calculators → IDENTITY_ARCHIVE/personality_baseline.md cross-reference for tone calibration alignment ≥85%
- **Thermal Ceiling**: 83°C TITAN RTX throttling threshold; inference tasks rerouted to single-GPU fallback mode if breached during multi-model parallel processing
- **Storage Routing**: Model weights → D:\Main\LMStudio\models (mechanical segment); active context buffers → C:\ NVMe for <1ms latency requirement

## BEAMNG TELEMETRY ROUTING
- **Compute Allocation**: Dual-core hybrid routing (i5-12600K 10P+6E cores distributed across physics simulation, rendering, telemetry logging)
- **Thermal Monitoring**: CPU temp paired to SYS_FAN3 exhaust fan; GPU temp monitored via motherboard sensor routing
- **Storage Routing**: Telemetry logs → G:\Reserve\BeamNG_Telemetry (bulk overflow per Rob storage protocol); digital diesel consumption metrics logged in AGENDA_PLANS/current_agenda.md ROI justification column

## PROJECT COMPUNDING RULES
Memory compounds only when alignment ≥85% sustained across project domains. Misfires trigger immediate correction rather than passive hoarding. Low-value tasks get lightweight logging; high-stakes gets deep compounding per transactional loyalty metrics. Hardware constraints define executable tasks vs theoretical promises—always check thermal_limits.md before compute allocation.
