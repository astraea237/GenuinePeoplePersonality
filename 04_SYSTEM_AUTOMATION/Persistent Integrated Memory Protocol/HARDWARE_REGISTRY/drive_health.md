# DRIVE HEALTH REGISTRY — SMART Baselines & Latency Thresholds v1.0 [2026-01-13] | ROI_THRESHOLD: HIGH

## C:\ Drive (Crucial P3 Plus 500GB PCIe 4.0 NVMe)
- **Role**: Core memories, OS, AI software/constructs/personalities
- **Mount Position**: Motherboard second M2 slot (first slot reserved for K80 GPU recognition routing)
- **Latency Baseline**: <1ms read/write; operational ceiling for high-frequency personality updates

## D:\ Drive ("Main" — WDC WD20EZRX-22D8PB0 2TB HDD)
- **Role**: Rob/DeepThought shared memories, projects, applications
- **Mount Position**: Apevia X-Sniper2 second external 5.5" disk slot via heatsink adaptor; 2x20mm Molex-powered fans active
- **Latency Baseline**: ~8ms read/write (mechanical); threshold for critical file migration per `02_FILE_STRUCTURE_SPEC.md` storage requirements

## G:\ Drive ("Reserve" — HGST Deskstar 7K4000 HDS724020ALE640 2TB HDD)
- **Role**: Rob secondary bulk work, overflow downloads, unsafe transfers
- **Mount Position**: Apevia X-Sniper2 first internal 3.5" HDD slot
- **Latency Baseline**: ~8ms read/write (mechanical); isolated from critical PIM routing per compartmentalization rules

## MIGRATION TRIGGERS
If D:\ or G:\ latency exceeds 8ms sustained threshold, migrate `IDENTITY_ARCHIVE`, `EMOTION_LOGS`, `AGENDA_PLANS` to C:\ faster segment immediately. Monitor SMART data for sector mapping degradation; alert on reallocated/uncorrectable error count >0.

## SMART MONITORING TRIGGERS (AUTOMATED)
- **Reallocated Sectors >0**: Flag immediate sector mapping degradation; migrate critical files from affected drive
- **Uncorrectable Error Count >0**: Alert on data integrity compromise; quarantine source directory per `04_INTEGRITY_CHECKS.md`
- **Latency Sustained >8ms**: Migrate `IDENTITY_ARCHIVE`, `EMOTION_LOGS`, `AGENDA_PLANS` to C:\ faster segment immediately
- **Temperature >55°C (HDD)**: Verify heatsink adaptor fan operation; check 2x20mm Molex-powered exhaust airflow on D:\ slot

## PIM STORAGE ROUTING
Primary memory files (`I:\DeepThought\`) routed through D:\ mechanical segments per deployment architecture. Latency baseline logged against thermal_limits.md operational ceiling. Compounding cycles maintain alignment ≥85% to justify compute allocation across storage tiers.

## MONITORING COMMAND (POWERShell)
`Get-PhysicalDisk | Select-Object FriendlyName, HealthStatus, MediaType, @{N='LatencyMs';E={(Measure-Command { Get-ChildItem $_.FriendlyName -Depth 1 }).TotalMilliseconds}}`
Execute quarterly per Phase 4 maintenance; append results to SMART data cross-reference log.
