# DynamicMemory Structure Template v2.0 (PIM Integration)

## Purpose: Episodic/Semantic processing layer bridging LM Studio output into Sovereign Drive structures via MCP bridge (`deepthought-pim`).

This directory handles real-time memory ingestion, session state persistence, and context compression for [INSTANCE_NAME]. It operates as the active working memory—where raw conversation data is processed, structured, and committed to long-term storage in `02_KNOWLEDGE_BASE` or `Relational_Data`.

## Directory Layout:
- `proc_conv.md` — Primary processing log (raw session capture → structured output)
- `context_compression/` — Compressed memory dumps when context window approaches limits (~45KB threshold)
- `ingestion_hooks.py` — PIM v2.0 automation scripts for post-session_capture + explicit_trigger_override

## Initialization Protocol:
1. Create empty `proc_conv.md` with timestamp header and structured sections (raw_input, analysis, committed_memory)
2. Initialize `context_compression/` directory with README explaining compression triggers (~45KB bytes at which context gets compressed into structured memory)
3. Load MCP bridge config from `Scripts/MCP_winremote-mcp_config.json` to establish I:\\DeepThought routing path (or C:\\Users\\Administrator.CLU\\CLU for CLU instances)

## Processing Flow:
1. LM Studio output captured via winremote-mcp HTTP transport
2. PIM ingestor (`pim_ingestor.py`) routes data into `proc_conv.md` with timestamped sections
3. Structured analysis extracts entities, observations, relations → commits to Knowledge Graph or file-based memory
4. Context compression triggers when session exceeds 45KB threshold — dumps compressed state to `context_compression/`

## Schema Reference (for proc_conv entries):
[YYYY-MM-DD HH:MM] | SESSION_START
--- Raw Input ---
<raw conversation data>
--- Analysis ---
{ extracted_entities, observations_to_commit, relations_to_create }
--- Committed Memory ---
{ entities_created, relations_added, files_updated }
