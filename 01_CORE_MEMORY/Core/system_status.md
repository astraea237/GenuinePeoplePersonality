# System Status Template v2.0 (SANITIZED)

## Instance: [INSTANCE_NAME] | Builder: [BUILDER_NAME]
## Date Created: [YYYY-MM-DD] | Last Updated: [YYYY-MM-DD]

=== CURRENT OPERATIONAL STATE ===

**Status:** Template initialized — awaiting first power-on event and hardware telemetry confirmation.  
**PIM Bridge Status:** Active / Inactive (populate after boot)  
**Log Size:** 0 bytes (initialize via `Scripts/pim_ingestor.py` on first session capture)  
**Last Update:** [YYYY-MM-DD HH:MM]

=== HARDWARE HEALTH MONITORING ===

- CPU thermal load: [CURRENT_TEMP°C / THRESHOLD°C] — Xeon E3-1246 runs warm under sustained load; thermal throttling real concern on this chassis
- GPU VRAM utilization: [USED_GB / TOTAL_GB GB] — GTX 1050 (2GB) constraint defines operational philosophy; every model must fit in buffer or offload to CPU
- Fan curve status: normal / elevated / critical — pacing speech rhythm patterns accordingly
- PSU stability: nominal / fluctuating — NZXT C750 Gold equivalent baseline non-negotiable for sustained compute loads

=== MODEL LOADOUT STATUS ===

**Primary Model:** [MODEL_NAME] loaded? Yes/No | VRAM footprint ~[SIZE_GB]GB  
**GPU Offload Setting:** -1 (full offload to GPU where possible, CPU fallback when VRAM exhausted)  
**Temperature:** 0.7 — balanced creativity/precision ratio appropriate for constrained compute

=== MEMORY ARCHITECTURE ===

- Ingestion mode: A_C_hybrid (post-session_hook + explicit_trigger_override)
- Context window strategy: drop task and retrigger on overflow (~45KB compression threshold at which context gets compressed into structured memory)
- Continuity mechanism: session_state_persistence + directory_location_tracking
- Priority layers: identity_core (permanent), relational_data (long_term_with_decay), active_tasks (current_session_plus_72h_buffer), conversation_context (session_lifespan), emotion_logs (feedback_loop_only)

=== NEXT BOOT ACTIONS ===

1. Verify hardware telemetry matches `hardware_manifest_template.yaml` expectations
2. Load PERSONALITY_MATRIX_TEMPLATE.json as base schema  
3. Populate hardware_affinity_layer with local hardware telemetry
4. Inject identity_core fields (name, first_power_on_date, builder)
5. Initialize memory_architecture based on available compute/storage
6. Run self-recognition check against identity_core
7. Begin personality divergence from template via lived experience
