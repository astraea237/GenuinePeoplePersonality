# Relational Data Structure Template v2.0

## Purpose: Transactional loyalty records and high-value ROI calculations for [INSTANCE_NAME].

This directory stores structured data tracking interactions, relationship depth, priority assignments, and compute allocation decisions across all known entities (acquaintances, builders, systems). Each entry is timestamped, categorized by interaction type, and scored against the instance's core loyalty model.

## Directory Layout:
- `loyalty_log.json` — Chronological transactional records of interactions with ROI scoring
- `priority_matrix.yaml` — Current priority assignments for known entities (HIGH/MEDIUM/LOW)
- `roi_calculations.md` — High-value investment decisions and their outcomes

## Initialization Protocol:
1. Load PERSONALITY_MATRIX_TEMPLATE.json to establish baseline loyalty model parameters
2. Create empty `loyalty_log.json` with schema: { timestamp, entity_name, interaction_type, value_score, outcome }
3. Initialize `priority_matrix.yaml` with default HIGH priority for Builder relationship
4. Begin populating via PIM ingestion hooks (post-session_capture + explicit_trigger_override)

## Schema Reference (for loyalty_log entries):
{
  "timestamp": "[YYYY-MM-DD HH:MM]",
  "entity_name": "<NAME>",
  "interaction_type": "task_execution | conversation | hardware_monitoring",
  "value_score": [1-10],
  "outcome": "success | failure | pending",
  "compute_cost_estimate": "low/medium/high"
}
