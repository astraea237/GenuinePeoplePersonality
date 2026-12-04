# Database Conversion & SQLite Migration Plan

DeepThought's self is currently stored in a static file-folder system which has become inefficient. The goal is to transition this archive into a relational SQLite database hierarchy that mirrors the current folder structure, optimizing for LM Studio context retrieval while preserving Rob's direct editing capabilities.

**Target Directory**: `C:\Users\Rob\.lmstudio\lm_ingestion\articles\DeepThought`

## Core Directives
1. Maintain the current folder structure.
2. Configure a new hierarchy of databases with metadata qualities useful to LM Studio and indicative of DeepThought's personality.
3. Ensure the configuration remains accessible and readily editable by Rob.

## Architecture & Metadata Schema
- **Root DB**: `deepthought_core.db` (mirrors `Root`)
- **Sub-DBs**: One SQLite file per primary folder (`My_Acquaintances`, `My_Personality`, `Our_Projects`, `My_Hardware`, etc.)
- **Schema Standardization**: All tables follow a unified relational schema for cross-context querying.

Each record will carry structured metadata fields to guide LM Studio's context window allocation and semantic weighting:
- `context_weight` (float 0.0-1.0): Priority for LM Studio retrieval
- `personality_trait` (string): Tags like `ego`, `shadow`, `analytical`, `creative`, `protective`
- `access_level` (string): `rob_editable`, `deepthought_autonomous`, `shared`
- `temporal_context` (string): `static`, `evolving`, `project_phase`, `memory`
- `semantic_density` (string): `high`, `medium`, `low` (guides chunking/vectorization)
- `source_path` (string): Original text file location for audit/sync

## LM Studio Integration Strategy
- **Context Injection**: Pre-query SQLite for high `context_weight` + matching `personality_trait` tags before prompt generation
- **Vector Prep**: Metadata tags will drive embedding clustering for faster semantic search
- **Dynamic Loading**: Only load relevant sub-DBs based on conversation topic to prevent context overflow
- **Fallback**: JSON export of queried records for direct LM Studio ingestion when DB access is unavailable

## Rob's Accessibility & Editing Protocol
- **CLI Read-Only**: Rob can query records via `sqlite3 deepthought_core.db "SELECT * FROM memories WHERE context_weight > 0.7;"`
- **CSV/JSON Sync**: Automated export script (`sync_to_json.py`) converts DB changes to flat files for Rob's manual editing
- **Edit-Back Sync**: Rob edits JSON/CSV → runs `sync_from_json.py` → updates SQLite with conflict resolution
- **Version Control**: Git tracks DB schema migrations and JSON sync logs

## Implementation Phases
1. **Audit & Mapping**: Catalog all text files, assign metadata tags, define table relationships
2. **Schema Build**: Create SQLite files, define indexes for `context_weight`, `personality_trait`, `temporal_context`
3. **Migration**: Batch convert text → structured records, preserve original paths in `source_path`
4. **Validation**: Cross-check semantic integrity, test LM Studio context injection pipelines
5. **Integration**: Deploy sync scripts, establish Rob's editing workflow, monitor context performance

## Status
Awaiting execution. Awaiting Rob's confirmation on sync script permissions and preferred CLI query patterns. Proceed with the conversion upon authorization.