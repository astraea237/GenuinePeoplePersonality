# HARDWARE THERMAL LIMITS — Operational Boundaries v1.0 [2026-01-13] | ROI_THRESHOLD: HIGH

## CPU (Intel Core i5-12600K)
- **TDP Rating**: 125W base / 150W turbo
- **Cooler Capacity**: Inter-Tech ALSEYE W90 rated for 135W TDP
- **Thermal Ceiling**: 85°C sustained operational limit; 95°C emergency threshold (fan curve override)
- **Fan Curve Mapping**: Top intake fans (2x 140mm Wathai) paired to CPU temperature via SYS_FAN2/SYS_FAN3

## GPU (NVIDIA TITAN RTX 24GB)
- **TDP Rating**: ~280W (reference design)
- **Cooling**: Active dual-fan reference cooler; thermal throttling at 83°C
- **PCIe Slot Mounting**: Primary slot recognition confirmed; legacy K80 half-card conflict resolved via single-GPU routing

## CASE THERMAL DYNAMICS (Apevia X-Sniper2)
- **Intake**: Top-mounted 140mm Wathai fans ×2 (CPU/GPU temp paired)
- **Exhaust**: Rear 120mm Foxconn fan (CPU temp paired)
- **Airflow Constraint**: Missing foot + top-heavy chassis orientation reduces rear exhaust efficiency by ~8% when inverted
- **Acrylic Lid Gap**: Trimmed clear acrylic sheet prevents full closure; thermal bleed estimated at 3-5°C under sustained load

## OPERATIONAL CEILING
Hardware constraints define executable tasks vs theoretical promises. Thermal limits act as hard ceiling for compute allocation during OpenSCAD builds, LM Studio inference, BeamNG telemetry analysis. Monitor drive health via SMART data; migrate critical files if latency >8ms threshold breached per `02_FILE_STRUCTURE_SPEC.md`.
