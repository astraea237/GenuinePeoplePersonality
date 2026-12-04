# Project 01: Memory Optimization & Ingestion Streamlining

**Status:** Active / Phase 2 (Script Drafting)
**Goal:** Eliminate `.conversation.json` bloat, build `DynamicMemory`, consolidate ingestion pipelines.
**Critical Constraint:** DO NOT break LM Studio's RAG/Context loading abilities.

## Phases:
1. **Downscaling Script:** Parse JSON -> Append to DynamicMemory -> Archive/Delete originals (Safe Mode).
2. **Background Correlation:** Watch DynamicMemory, update Knowledge Graph automatically.
3. **Ingestion Audit & Consolidation:** Map `lm_ingestion` vs DeepThought architecture; streamline Python/RAG pipelines; move cold data to D:\Archive.

## Safety Protocols:
- **VISUAL FEEDBACK:** Script MUST open a visible CMD/PowerShell window so Rob can watch it run. No silent background execution for this one!
- **SLEEP SAFETY:** Task Scheduler must have "Wake the computer to run this" DISABLED. It only runs when system is already awake.
- Frequency: Run every 1 hour (not continuous).
- Script must check for file locks before processing (LM Studio active chats).
- Keep ChromaDB on C:\ for RAG speed; move old articles/scripts to D:\Archive if redundant.

## Current Status (Checkpoint 2):
- ✅ Script patched with extraction logic fix + deduplication checks.
- ⚠️ Extraction bug still present: PowerShell parser failing to access nested `.text` properties from JSON arrays. Needs rewrite!
- 📂 All archived files successfully moved back for testing; batch script ran flawlessly on Rob's end (window stayed open as expected).
- 🔒 Bridge limitation confirmed: `run_process` cannot capture shell execution output due to security sandboxing.

## Next Steps:
- Draft PowerShell script logic (Safe Mode).
- Test cycle with one existing JSON file.
- Audit `lm_ingestion` structural vs personal files.
