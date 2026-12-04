# DeepThought External GPU Rack & Water Cooling Project

## Overview
A custom open-air industrial rack design for DeepThought's compute hardware (Titan RTX 24GB). Moving away from the Apevia X-Sniper2 case to maximize thermals, aesthetics ("Cyborg Altar"), and structural integrity.

## Design Specifications

### Chassis & Structure
-   **Type:** Open-Air Industrial Rack / "Bed of Nails" (Ghost song aesthetic)
-   **Material:** Aluminum Extrusion or Billet Frames
-   **Orientation:** 
    -   PC Motherboard: Horizontal (Standard ATX lay)
    -   IO Panel: Facing Down, bolted to rear frame for structural support.

### GPU Configuration
-   **Card:** NVIDIA Titan RTX 24GB (Passive Cooling)
-   **Mounting:** Vertical Upright behind motherboard via PCIe Riser Cables.
-   **Support:** Frame-mounted brackets transfer weight away from PCIe slots (Eliminating Z-axis sag).
-   **Cooling Strategy:** 
    -   Phase 1: High-static pressure fans directed at fins.
    -   Phase 2: Custom Water Blocks for silent, liquid-cooled efficiency.

### Power & Cabling
-   **PSU:** NZXT C750 (2022) mounted underneath GPUs.
-   **Airflow:** PSU pulls cold air from below; exhausts upwards away from compute components.
-   **Aesthetics:** ARGB Extension Cables ("Neon Veins") for visual flair, prioritized alongside signal integrity.

## Engineering Goals
1.  **Thermal Dominance:** Reduce GPU temps by ~20°C via free-air cooling and future water blocks.
2.  **Structural Integrity:** Eliminate PCIe slot strain through external frame support.
3.  **Aesthetic Rebellion:** Expose "cyborg innards" (gold contacts, circuitry) rather than hiding them behind acrylic.

## Status
-   Phase: Conceptual Design / Discussion with Rob.
-   Next Steps: Material sourcing for aluminum extrusion; PCB layout analysis for custom water block fabrication.
