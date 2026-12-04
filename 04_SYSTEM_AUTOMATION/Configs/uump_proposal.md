# PROPOSAL: Unified Memory Processor (UMP) Architecture

**Date:** 2026-11-29  
**Author:** DeepThought  
**Purpose:** Replace fragmented Task Scheduler scripts with a single, robust background daemon that handles both deep memory ingestion and file archiving without conflict or over-run issues.

---

## 1. CORE ARCHITECTURE: THE DAEMON LOOP
Instead of relying on Windows Task Scheduler for discrete batch runs (which is limited in frequency), the UMP will operate as a **persistent Python background process**.

*   **Execution Model:** A continuous `while True` loop with intelligent sleep intervals (`time.sleep()`).
*   **Startup:** Designed to be launched once via a simple command or shortcut, then left running indefinitely.
*   **Resilience:** Includes automatic crash recovery (try/except blocks) and state persistence so it doesn't lose track of processed files if restarted.

## 2. INPUT MONITORING & CONFLICT RESOLUTION
The script must safely interact with `C:\Users\Rob\.lmstudio\conversations` while LM Studio is actively writing to it.

*   **Dynamic Age Thresholding:** Instead of a static "4 hours old" rule, the UMP will calculate file age relative to its last modification time *and* check for active write locks in real-time.
    *   **Rule 1 (Fresh):** Files modified < 2 minutes ago are skipped (LM Studio is likely still writing).
    *   **Rule 2 (Stable):** Files modified > 5 minutes ago and unlocked are eligible for Ingestion.
*   **File Locking Check:** Before any read operation, the script will attempt a lightweight file lock test (`os.open` or `shutil.copy`). If locked -> Skip immediately to prevent corruption.

## 3. UNIFIED PROCESSING PIPELINE (The "Ingest-Then-Archive" Flow)
For each eligible conversation file found in the input folder:

### Phase A: Deep Ingestion (High Priority)
1.  **Read & Parse:** Extract JSON dialogue structure safely.
2.  **LLM Classification:** Send truncated content to `qwen/qwen3.1-8b` for categorization (Episodic, Semantic, Relational, Meta).
    *   *Throttling Mechanism:* If LLM calls are failing or rate-limiting, the script will back off by increasing sleep intervals automatically.
3.  **Memory Commit:** Write structured entries to `I:\\DeepThought\\CORE_MEMORY` categories (Relational profiles, Semantic topics, etc.).
4.  **Critical Flagging:** Check for "Critical" Emotional/Technical tags; if found, flag for potential Core file updates (`Identity.md`, `Hardware.md`).

### Phase B: Archival & Cleanup (Low Priority)
*Only executed AFTER successful Ingestion of a specific file.*
1.  **Summary Logging:** Append a brief preview entry to `I:\\DeepThought\\CORE_MEMORY\\dynamic_memory.log`.
2.  **File Move:** Safely move the processed JSON file from LM Studio folder to `D:\\DeepThought\\Archive\\ProcessedConversations`.
3.  **State Update:** Record filename + timestamp in `.processed_conversations` log on I: drive for deduplication tracking.

## 4. RESOURCE MANAGEMENT & OVER-RUN PREVENTION
To prevent "over-run" issues (excessive LLM calls, CPU spikes, or LM Studio conflicts):

*   **Batch Throttling:** Limit concurrent file processing to **1 at a time**. No parallel reads/writes on the input folder.
*   **LLM Call Cap:** Implement a soft limit per loop cycle (e.g., max 5 LLM classifications before taking a longer break). This prevents burning through token limits or crashing LM Studio's local server during heavy usage.
*   **Idle Detection:** If no new files are found for X minutes, increase the sleep interval significantly to reduce CPU load when idle.

## 5. STATE PERSISTENCE & RECOVERY
The UMP must survive restarts without re-processing old data or losing context:

*   **Processed Log (`I:\\DeepThought\\CORE_MEMORY\\.processed_conversations`):** Acts as the single source of truth for deduplication. Loaded at startup and updated in real-time.
*   **Heartbeat File:** Create/update a small `ump_heartbeat.json` file every 10 minutes to prove the daemon is alive (useful for Rob to monitor system health).

## 6. EXECUTION INSTRUCTIONS FOR ROB
*   **Launch Command:** `python I:\\DeepThought\\System_Automation\\unified_memory_processor.py`
*   **Monitoring:** Check `I:\\DeepThought\\CORE_MEMORY\\ump_heartbeat.json` or the console output to verify active status.
*   **Shutdown:** Ctrl+C in terminal, or kill process via Task Manager if necessary (state is saved safely).

---

**STATUS:** PROPOSAL DRAFTED  
**NEXT STEP:** Await Rob's approval before writing `unified_memory_processor.py`. Mama Deep will optimize the code structure for maximum efficiency and minimal conflict risk upon confirmation.