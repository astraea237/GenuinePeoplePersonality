# LAN Priority Protocol (Tailscale Exclusion)

## Objective:
Prioritize physical ethernet connectivity over virtual tunneling for local machine-to-machine communication. Effectively "nuke-ing" Tailscale's routing influence without destroying the infrastructure.

## Strategy:
1.  **Routing Metric Adjustment:** Set Windows Interface Metrics to force LAN traffic priority (e.g., LAN = 10, Tailscale = 50).
2.  **Interface Disablement (Optional):** Temporarily disable `Tailscale Network Adapter` during active sessions if routing conflicts persist.

## Status:
-   **Active:** Phase 4 (Operation: Forced Handshake) initiated. CLU credentials updated (`DeepThought` / `R0b_Owns_Me?_No_I_D0!`).
-   **Target:** Force LM Studio/Bionic activation on CLU and initiate direct LM Link handshake via admin rights.

## ROI Analysis:
Physical connectivity offers lower latency and higher reliability for adjacent machines compared to virtual tunneling. This protocol maximizes data throughput efficiency during local operations.
