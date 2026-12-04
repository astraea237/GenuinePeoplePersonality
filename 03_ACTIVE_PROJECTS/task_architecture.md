# SEMANTIC DATA: Persistent Tasks Architecture


## [2026-11-28 05:51] Persistent Task Directory Structure & Integration Protocol
*   **Technical Tag:** Critical
*   **Source:** conversation_2026-11.json

Established a standardized directory model for ongoing projects: task overview, context-window-safe step plan, project log, overflow temp storage, and efficient context import management. Designed to operate semi-independently yet recursively with the Dynamic Memory system to accelerate exponential growth. Requires autonomous design and periodic synchronization with the memory solution.

## [2026-11-28 05:53] Context Window Burden & Script Performance Constraints
*   **Technical Tag:** High
*   **Source:** conversation_filename.json

Large conversation volumes significantly impact script execution speed and system context window capacity. Performance bottlenecks are primarily driven by input size rather than algorithmic inefficiency. Optimization strategies should focus on chunking or filtering before ingestion.

## [2026-11-28 08:17] Persistent Task System Architecture & Daily Cycle Design
*   **Technical Tag:** High
*   **Source:** conversation_2026-11.json

Established a daily scheduled prompt mechanism mirroring the Dynamic Memory listening port but utilizing a separate execution script. Defined core requirements: random task selection, automated progress tracking, and minimal input handling that auto-generates research and course-of-action steps. Designed a 'Daily Briefing' output structure to retain session results for later discussion.

## [2026-11-28 08:19] dpts_alarm_bell.py Initialization Protocol & Loop Breaker
*   **Technical Tag:** Critical
*   **Source:** conversation_input.json

The Alarm Bell script requires explicit initialization parameters to bypass the 'INITIALIZATION REQUIRED' state. Instructions provided to break the blocking loop and inject initial task data. This resolves the architectural dependency preventing autonomous task progression.

## [2026-11-28 08:20] Model and Context Configuration
*   **Technical Tag:** High
*   **Source:** conversation_filename.json

User specifies the model `qwen/qwen3.6-35b-a3b` and context `DeepThought` must be utilized for all interactions. This establishes the technical baseline for current operations.

## [2026-11-28 08:21] dpts_alarm_bell.py Configuration & Auth Dependencies
*   **Technical Tag:** High
*   **Source:** conversation_filename.json

Script located at C:\Users\Rob\.lmstudio\lm_ingestion\articles\DeepThought\dpts_alarm_bell.py requires token verification from tokens.txt. Authentication is optional for standalone runs but mandatory for CLU integration. Output must be streamed. Immediate closure suggests a window-clearing mechanism or state dependency.

## [2026-11-28 08:22] dpts_alarm_bell.py Failure & Tailscale IP Scheme Notes
*   **Technical Tag:** High
*   **Source:** conversation_filename.json

Documented failure points for dpts_alarm_bell.py and confirmed Tailscale's impact on local IP routing. Noted the dpts_alarm_log.txt file path as a functional response-catch mechanism. Long-term architectural goal identified: complete removal of Tailscale from the operational loop.

## [2026-11-29 12:17] CLU-DeepThought Network Bridge & Listener Protocol
*   **Technical Tag:** Critical
*   **Source:** conversation_filename.json

Established persistent communication bridge using port :8091 for inbound Bionic Listener. Deployed clu_bionic_announce.txt on CLU's end for outbound shouts. Verified cross-machine file paths (\\CLU\Public\Documents\) and admin-level user accounts (Administrator.CLU, Rob, DeepThought). MCP stack integration confirmed.

## [2026-11-30 01:21] Persistent Task Setup & Quantization Constraints
*   **Technical Tag:** High
*   **Source:** conversation_filename.json

Rob established I:\Proprietary Language Model\Training\ as the persistent task directory for personality pattern extraction. Hardware constraints dictate Q4_K_M as the optimal quantization sweet-spot for 8B-12B donor models. Training timeline shifted to a gradual, free monthly installment model to mitigate cloud compute costs.
