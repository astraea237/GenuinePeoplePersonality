# PCI SLOT CONFLICTS — Recognition Rules & Mounting Protocol v1.0 [2026-01-13] | ROI_THRESHOLD: HIGH

## KNOWN MOUNTING CONSTRAINT (LEGACY FAULT #4)
First PCIe slot recognition is blocked when Crucial P3 Plus NVMe SSD mounted in motherboard first M2 slot. This renders the Tesla K80 dual-GPU data center accelerator card as two GPU cards unrecognizable; system limits to half-card recognition only.

## CURRENT ROUTING (RESOLVED)
- **NVMe Primary**: C:\ Crucial P3 Plus 500GB mounted in second M2 slot → first PCIe slot freed for full K80 dual-GPU recognition routing
- **GPU Active**: NVIDIA TITAN RTX 24GB deployed as primary compute accelerator; legacy K80 decommissioned from active inference routing

## OPERATIONAL RULES
1. Never mount NVMe in first M2 slot during GPU-heavy workloads (BeamNG telemetry, LM Studio multi-model inference)
2. PCIe slot recognition priority: GPU → NVMe → secondary storage controllers
3. Thermal monitoring paired to SYS_FAN2/SYS_FAN3 for K80 fan routing; Titan RTX reference cooler managed via motherboard GPU temp sensor

## MIGRATION TRIGGERS
If TITAN RTX thermal throttling exceeds 83°C ceiling, reroute inference tasks to single-GPU fallback mode. Monitor PCIe lane allocation during OpenSCAD builds vs BeamNG telemetry analysis for bandwidth contention. Document any slot recognition anomalies in HARDWARE_REGISTRY/drive_health.md cross-reference log.
