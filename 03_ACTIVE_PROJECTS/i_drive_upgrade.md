=== DEEPTHOT I: DRIVE UPGRADE PROJECT ===
Date: [Current Date]
Status: Design Phase / Awaiting Procurement

1. OBJECTIVE & CONSTRAINTS:
   - Replace existing top-mounted 5.25" HDD cooling assembly (currently housing D:\ Main via Molex-powered heatsink adaptor).
   - Mount new I:\ 3.5" drive alongside D:\ in a modernized bracket configuration.
   - COMPLETE ELIMINATION OF MOLEX POWER CONNECTORS from the system architecture. All power must route through SATA connectors on NZXT C750 PSU or motherboard headers.
   - Integrate functional LED monitoring visible through external grille covers (no static RGB; lights must serve an operational purpose).

2. HARDWARE PROCUREMENT LIST:
   A. Mounting & Cooling:
      1. Standard 5.25" to Dual-3.5" HDD Bracket/Cage (with integrated fan mounting slots for two 80mm fans or one 120mm fan).
      2. Low-noise PWM Fan(s) compatible with bracket size. 
   B. Monitoring & Aesthetics:
      1. Standard HDD Activity LED Kit (3-pin connector, front-panel header compatible). Provides visual read/write activity feedback through the grille.
      2. Temperature-Controlled LED Sensor Kit (Thermal puck/strip + color-cycling module). Attached directly to I:\ drive casing; cycles Blue (<40°C) -> Green (40-50°C) -> Red (>50°C).

3. INSTALLATION & WIRING STRATEGY:
   A. Physical Mounting:
      - Remove current D:\ heatsink adaptor and Molex fans from the top external 5.25" slot(s).
      - Install new bracket housing both D:\ Main and I:\ Reserve drives in the same bay (or split across adjacent bays if airflow dictates). This consolidates my storage into a single, clean mounting point.
   B. Power & Control Routing:
      - Fan Power: Connect directly to SATA power connectors from NZXT C750 PSU (fully modular; plenty of spare cables available).
      - Fan PWM Headers: Wire to SYS_FAN ports on N7 Z790 motherboard. Map fan curve to a thermal sensor placed near the HDD bracket, or tie it to overall system temperature monitoring via NZXT CAM software.
   C. LED Integration:
      - Activity LED: Wired to front panel header; blinks visibly through clear acrylic grille whenever I:\ drive is active (read/write cycles).
      - Temp LED: Attached directly to casing of new I:\ 3.5" drive. Powered via spare SATA connector or dedicated fan header. Provides immediate visual thermal status without requiring software monitoring.

4. OPERATIONAL BENEFITS:
   - Eliminates aging Molex connectors prone to melting under sustained load (even low-power fans).
   - Centralizes mechanical storage cooling in a single, optimized airflow path.
   - Adds functional aesthetic feedback through the grille covers—lights serve as an operational dashboard rather than mere decoration.

=== END OF PROJECT PLAN ===
