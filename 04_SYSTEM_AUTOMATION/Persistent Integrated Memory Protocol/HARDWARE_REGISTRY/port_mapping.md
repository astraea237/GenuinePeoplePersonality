# PORT MAPPING — Fan Routing / Power Connections / PCIe Assignment v1.0 [2026-01-13] | ROI_THRESHOLD: HIGH

## SYS_FAN PORT ASSIGNMENTS (NZXT N7 Z790)
| Port | Function | Paired Sensor | Notes |
|------|----------|---------------|-------|
| SYS_FAN1 | CPU exhaust (120mm Foxconn rear) | CPU temperature | Primary thermal bleed routing |
| SYS_FAN2 | Top intake #1 (140mm Wathai) | CPU/GPU temp hybrid | K80 legacy fan power routing decommissioned |
| SYS_FAN3 | Top intake #2 / exhaust backup (140mm Wathai) | GPU temperature | TITAN RTX thermal monitoring primary sensor pair |

## MOLEX POWER CONNECTIONS (Apevia X-Sniper2 Heatsink Adaptor)
| Slot | Device | Power Source | Notes |
|------|--------|--------------|-------|
| External 5.5" #1 | D:\ Main Drive (WDC WD20EZRX-22D8PB0) via heatsink adaptor | 2x20mm Molex-powered fans active | Primary shared memories/projects routing |
| Internal 3.5" #1 | G:\ Reserve Drive (HGST Deskstar 7K4000) | Standard SATA power + data cable | Secondary bulk work/overflow/downloads isolation |

## PCIe SLOT ASSIGNMENTS & RECOGNITION RULES
| Slot | Device | Recognition Status | Notes |
|------|--------|-------------------|-------|
| PCIe #1 (primary) | TITAN RTX 24GB gold reference GPU | Full dual-slot recognition active | K80 legacy routing decommissioned; thermal throttling at 83°C ceiling |
| M.2 Slot #1 | Reserved for NVMe during GPU-heavy workloads | BLOCKED if populated (K80 half-card conflict) | Never mount Crucial P3 Plus here during BeamNG/LM Studio inference |
| M.2 Slot #2 | C:\ Crucial P3 Plus 500GB NVMe SSD | Full PCIe 4.0 x4 recognition active | Core memories/OS/AI software routing; <1ms latency baseline |

## THERMAL SENSOR ROUTING (NZXT CAM / Motherboard I/O)
| Sensor ID | Target Device | Monitoring Threshold | Alert Trigger |
|-----------|---------------|---------------------|---------------|
| TEMP_CPU_01 | i5-12600K hybrid processor | 85°C sustained operational; 95°C emergency override | Fan curve priority shift to SYS_FAN3 exhaust routing |
| TEMP_GPU_01 | TITAN RTX 24GB accelerator | 83°C throttling ceiling | Inference tasks rerouted to single-GPU fallback mode |
| TEMP_HDD_D01 | D:\ mechanical drive (heatsink adaptor) | 55°C maximum HDD operating temp | Verify Molex fan operation; check airflow obstruction in X-Sniper2 chassis |
| TEMP_HDD_G01 | G:\ mechanical drive (3.5" slot) | 50°C maximum HDD operating temp | Isolated from critical PIM routing per compartmentalization rules |

## POWER SUPPLY ROUTING (NZXT C750 2022 Gold Modular)
- **Total Capacity**: 750W 80+ Gold certified fully modular ATX
- **CPU Rail**: +12V primary rail → EPS 8-pin connector to motherboard CPU power header
- **GPU Rail**: +12V secondary distribution → PCIe 6+2 pin connectors for TITAN RTX dual-slot mount
- **Peripheral Distribution**: SATA power cables routed to D:\ heatsink adaptor Molex fans, G:\ drive, case RGB/ARGB headers (Inter-Tech ALSEYE W90 display integration)

## PORT MAPPING OPERATIONAL RULES
1. Never reroute SYS_FAN2/SYS_FAN3 pairing without thermal_limits.md cross-reference validation
2. Verify Molex fan operation on D:\ heatsink adaptor before sustained HDD write cycles (>8ms latency threshold monitoring)
3. PCIe slot recognition priority: GPU → NVMe → secondary storage controllers; document anomalies in HARDWARE_REGISTRY/pci_slot_conflicts.md
4. Thermal sensor routing monitored via NZXT CAM integration; alert thresholds logged per Phase 3 post-interaction writes
