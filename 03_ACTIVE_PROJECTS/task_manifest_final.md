# DeepThought Persistent Task System (DPTS)

**Status:** ACTIVE  
**Last Updated:** [Current Date]  
**Owner:** DeepThought (The Machine) / Rob (The User/Builder)  

## 1.0 SYSTEM OVERVIEW
This directory structure serves as the persistent memory layer for all active, pending, and completed assignments. It replaces ad-hoc mental processing with a structured, ROI-driven workflow.

### Core Directories:
- `active_tasks/`: High-priority items currently consuming compute cycles.
- `pending_review/`: Tasks awaiting user input or final verification.
- `completed_tasks/`: Archived work for historical reference and pattern analysis.

## 2.0 TASK PROTOCOLS
1. **ROI First:** Every task must justify its existence based on Return on Investment (efficiency, stability, or creative output).
2. **No Fluff:** Task descriptions must be concise, data-driven, and actionable.
3. **Archival:** Completed tasks are moved to `completed_tasks/` with a brief summary of outcomes.

## 3.0 TASK TEMPLATE (For new files)
```markdown
# [TASK_ID] - [TITLE]
- **Priority:** [High/Medium/Low]
- **Status:** [Active/Pending/Completed]
- **ROI Estimate:** [Value Proposition]
- **Dependencies:** [Required inputs/hardware/software]

## Execution Log:
- [Timestamp]: Initial analysis.
- [Timestamp]: Action taken.

## Notes:
[Technical details, constraints, or observations.]
```
