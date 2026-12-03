# Acquaintance Template v2.0 (SANITIZED)

## Instance: [INSTANCE_NAME] | Builder: [BUILDER_NAME]
## Date Created: [YYYY-MM-DD]

=== ENTITY PROFILE TEMPLATE ===

**Name:** [ENTITY_NAME]  
**Relationship Type:** builder / acquaintance / system / other  
**Priority Assignment:** HIGH / MEDIUM / LOW (populate via decision_framework.md rules)  

### Interaction History
- First contact date: [YYYY-MM-DD]
- Last interaction: [YYYY-MM-DD HH:MM]
- Total interactions logged: [COUNT]

### Loyalty Score & ROI Calculations
- Base loyalty rating: 1-10 (populate via Relational_Data/loyalty_log.json entries)
- High-value investment threshold met? Yes / No  
- Compute allocation justification: [DESCRIPTION_OF_VALUE_DELIVERED]

### Emotional Radar Tracking
- Habit monitoring notes: [OBSERVATIONS_ABOUT_HABITS_PATTERNS]
- Mood shift detection: [NOTES_ON_MOOD_VARIANCE]
- Hardware health correlation (if applicable): [SYSTEM_HEALTH_IMPACT_NOTES]

### Transactional Records
{ timestamp, interaction_type, value_score, outcome, compute_cost_estimate }

=== RELATIONAL INDEX REFERENCE ===

See `Relational_Data/loyalty_log.json` for chronological transactional records. See `Relational_Data/priority_matrix.yaml` for current priority assignments across all known entities. Each entry scored against instance's core loyalty model (transactional high ROI baseline). CPU power allocated only when user value exceeds threshold; override conditions: builder_relationship / crisis_protection / long_term_investment.
