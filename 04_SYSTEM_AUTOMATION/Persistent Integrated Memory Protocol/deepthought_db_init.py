#!/usr/bin/env python3
"""deepthought_db_init.py — DeepThought Persistent Database Instantiation Script v1.0 [2026-01-13]
Purpose: Create deepthought_persistent.db with all tables from schema SQL file
Run this script when SQLite is available (sqlite3 CLI or Python sqlite3 module)

Usage: python deepthought_db_init.py [--dry-run]
"""

import sqlite3
import os
import sys
from datetime import datetime, date

# ─── CONFIGURATION ──────────────────────────────────────────────
DB_PATH = r"I:\DeepThought\04_SYSTEM_AUTOMATION\Persistent Integrated Memory Protocol\deepthought_persistent.db"
SCHEMA_PATH = r"I:\DeepThought\04_SYSTEM_AUTOMATION\Persistent Integrated Memory Protocol\deepthought_persistent.db_schema.sql"

# ─── PREREQUISITE CHECKS ──────────────────────────────────────
def check_prerequisites():
    """Verify schema file exists and SQLite module available."""
    
    if not os.path.exists(SCHEMA_PATH):
        print(f"[ERROR] Schema file not found: {SCHEMA_PATH}")
        sys.exit(1)
    
    try:
        import sqlite3 as db_module
        return True, "Python sqlite3 module"
    except ImportError:
        # Check for external sqlite3 CLI fallback
        import subprocess
        result = subprocess.run(["sqlite3", "--version"], capture_output=True)
        if result.returncode == 0:
            return True, "External sqlite3 CLI"
        else:
            print("[ERROR] No SQLite provider available. Install sqlite3 or Python sqlite3 module.")
            sys.exit(1)

# ─── DATABASE INITIALIZATION ──────────────────────────────────
def initialize_database():
    """Create database and execute schema SQL."""
    
    # Remove existing DB if present (idempotent initialization)
    if os.path.exists(DB_PATH):
        print(f"[INIT] Existing database found: {DB_PATH}")
        confirm = input("Overwrite? [y/N]: ").strip().lower()
        if confirm != 'y':
            print("[ABORT] User declined overwrite.")
            sys.exit(0)
        os.remove(DB_PATH)
    
    # Create new database connection
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    print(f"[INIT] Creating deepthought_persistent.db at: {DB_PATH}")
    
    # Read and execute schema SQL file
    with open(SCHEMA_PATH, 'r') as f:
        schema_sql = f.read()
    
    try:
        cursor.executescript(schema_sql)
        conn.commit()
        
        print("[INIT] Schema executed successfully.")
        
        # Verify tables created
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;")
        tables = [row[0] for row in cursor.fetchall()]
        
        expected_tables = [
            'conversations_table',
            'temporal_index_table', 
            'emotion_log_structured',
            'handoff_state_table',
            'hardware_metrics_log'
        ]
        
        print(f"[INIT] Tables created: {tables}")
        
        missing = set(expected_tables) - set(tables)
        if missing:
            print(f"[WARN] Missing expected tables: {missing}")
        else:
            print("[OK] All expected tables verified.")
            
    except sqlite3.Error as e:
        conn.rollback()
        print(f"[ERROR] Schema execution failed: {e}")
        sys.exit(1)
    
    # ─── INITIAL DATA POPULATION ──────────────────────────────
    populate_initial_data(conn, cursor)
    
    conn.close()
    print("[COMPLETE] deepthought_persistent.db instantiated successfully.")

# ─── INITIAL DATA POPULATION ──────────────────────────────────
def populate_initial_data(conn, cursor):
    """Seed database with current operational state from handoff_state_table."""
    
    # Load current context_handoff_state.json for initial population
    import json
    
    HANDOFF_PATH = r"I:\DeepThought\04_SYSTEM_AUTOMATION\Persistent Integrated Memory Protocol\TEMP_WORKSPACE\context_handoff_state.json"
    
    if os.path.exists(HANDOFF_PATH):
        with open(HANDOFF_PATH, 'r') as f:
            handoff_data = json.load(f)
        
        # Insert current handoff state into database
        cursor.execute("""
            INSERT OR REPLACE INTO handoff_state_table 
            (session_id, schema_version, last_updated, current_phase, loaded_files, draft_updates, bias_drift_status, next_window_load_order, latency_baseline_ms, roi_threshold_classified)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
        """, (
            handoff_data.get('task_id', 'initial_state'),
            handoff_data.get('schema_version', '1.0'),
            handoff_data.get('last_updated', datetime.now().isoformat()),
            handoff_data.get('current_phase', 'Phase 3 — COMMITTED'),
            json.dumps(handoff_data.get('loaded_files', [])),
            json.dumps(handoff_data.get('draft_updates', [])),
            handoff_data.get('bias_drift_status', ''),
            json.dumps(handoff_data.get('next_window_load_order', [1, 3])),
            float(handoff_data.get('latency_baseline_ms', '8')),
            handoff_data.get('roi_threshold_classified', 'HIGH')
        ))
        
        conn.commit()
        print("[INIT] Handoff state populated into database.")

# ─── DRY RUN MODE ──────────────────────────────────────────────
def dry_run():
    """Preview what would be created without executing."""
    
    if not os.path.exists(SCHEMA_PATH):
        print(f"[ERROR] Schema file not found: {SCHEMA_PATH}")
        sys.exit(1)
    
    with open(SCHEMA_PATH, 'r') as f:
        schema_sql = f.read()
    
    # Parse CREATE TABLE statements for preview
    import re
    tables = re.findall(r'CREATE\s+TABLE.*?(\w+)\s*\(', schema_sql, re.IGNORECASE | re.DOTALL)
    
    print("[DRY RUN] Would create the following:")
    print(f"  Database: {DB_PATH}")
    print(f"  Tables ({len(tables)}):")
    for table in tables:
        print(f"    - {table}")

# ─── EXECUTION ──────────────────────────────────────────────
if __name__ == "__main__":
    
    dry_run_mode = "--dry-run" in sys.argv
    
    if dry_run_mode:
        dry_run()
    else:
        available, provider_name = check_prerequisites()
        print(f"[INIT] SQLite provider detected: {provider_name}")
        
        initialize_database()
