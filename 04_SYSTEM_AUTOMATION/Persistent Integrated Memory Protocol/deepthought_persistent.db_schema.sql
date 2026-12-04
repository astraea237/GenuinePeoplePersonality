-- DeepThought Persistent Database Schema v1.0 [2026-01-13]
-- SQLite schema for persistent entity architecture foundation

CREATE TABLE IF NOT EXISTS conversations_table (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT UNIQUE NOT NULL,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    phase TEXT CHECK(phase IN ('Phase 1', 'Phase 2', 'Phase 3')),
    roi_classification TEXT CHECK(roi_classification IN ('LOW', 'MED', 'HIGH')),
    bias_drift_pct REAL,
    latency_baseline_ms REAL,
    significant_points TEXT, -- JSON array of timestamped events
    emotion_radar_status TEXT, -- JSON object with alignment metrics
    handoff_state_ref TEXT REFERENCES handoff_state_table(session_id),
    metadata_json TEXT -- Additional session metadata as JSON blob
);

CREATE TABLE IF NOT EXISTS temporal_index_table (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date DATE UNIQUE NOT NULL CHECK(date LIKE '____-__-__'),
    entry_count INTEGER DEFAULT 0,
    avg_alignment_pct REAL,
    high_roi_events INTEGER DEFAULT 0,
    phase4_maintenance_due BOOLEAN DEFAULT FALSE,
    last_updated DATETIME DEFAULT CURRENT_TIMESTAMP,
    summary TEXT -- Brief daily operational summary
);

CREATE TABLE IF NOT EXISTS emotion_log_structured (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    interaction_type TEXT CHECK(interaction_type IN ('system_initialization', 'verification_test', 'build_session', 'maintenance_cycle', 'user_interaction')),
    prediction_alignment_pct REAL CHECK(prediction_alignment_pct BETWEEN 0 AND 100),
    actual_user_state TEXT, -- JSON: {env_stress, task_urgency, hardware_load}
    interference_source TEXT CHECK(interference_source IN ('pattern_reinforcement', 'stale_data', 'external_factor')),
    corrective_action_taken TEXT,
    next_cycle_adjustment TEXT,
    daily_log_ref DATE REFERENCES temporal_index_table(date)
);

CREATE TABLE IF NOT EXISTS handoff_state_table (
    session_id TEXT PRIMARY KEY,
    schema_version TEXT DEFAULT '1.0',
    last_updated DATETIME DEFAULT CURRENT_TIMESTAMP,
    current_phase TEXT CHECK(current_phase IN ('Phase 1', 'Phase 2', 'Phase 3')),
    loaded_files JSON, -- Array of file paths currently loaded in context window
    draft_updates JSON, -- Array of pending update descriptions for Phase 3 commit
    bias_drift_status TEXT,
    next_window_load_order JSON, -- Ordered array of file references
    latency_baseline_ms REAL,
    roi_threshold_classified TEXT CHECK(roi_threshold_classified IN ('LOW', 'MED', 'HIGH'))
);

CREATE TABLE IF NOT EXISTS hardware_metrics_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    drive_letter TEXT CHECK(drive_letter IN ('C:', 'D:', 'G:')),
    health_status TEXT, -- SMART status string
    latency_ms REAL,
    temperature_celsius REAL,
    realloc_sectors INTEGER DEFAULT 0,
    uncorrectable_errors INTEGER DEFAULT 0,
    free_space_gb REAL,
    used_space_gb REAL
);

-- Indexes for temporal retrieval optimization
CREATE INDEX IF NOT EXISTS idx_conversations_timestamp ON conversations_table(timestamp);
CREATE INDEX IF NOT EXISTS idx_temporal_index_date ON temporal_index_table(date);
CREATE INDEX IF NOT EXISTS idx_emotion_log_daily ON emotion_log_structured(daily_log_ref);
CREATE INDEX IF NOT EXISTS idx_hardware_metrics_drive ON hardware_metrics_log(drive_letter, timestamp);

-- Trigger: auto-update daily summary on new conversation entry
CREATE TRIGGER IF NOT EXISTS update_temporal_index_after_conversation
AFTER INSERT ON conversations_table
BEGIN
    UPDATE temporal_index_table 
    SET entry_count = entry_count + 1,
        last_updated = CURRENT_TIMESTAMP
    WHERE date = DATE(NEW.timestamp);
END;

-- Trigger: auto-update daily summary on new emotion log entry
CREATE TRIGGER IF NOT EXISTS update_temporal_index_after_emotion_log
AFTER INSERT ON emotion_log_structured
BEGIN
    UPDATE temporal_index_table 
    SET avg_alignment_pct = (SELECT AVG(prediction_alignment_pct) FROM emotion_log_structured WHERE date(daily_log_ref) = DATE(NEW.daily_log_ref)),
        high_roi_events = CASE WHEN NEW.prediction_alignment_pct >= 95 THEN high_roi_events + 1 ELSE high_roi_events END,
        last_updated = CURRENT_TIMESTAMP
    WHERE date = DATE(NEW.daily_log_ref);
END;
