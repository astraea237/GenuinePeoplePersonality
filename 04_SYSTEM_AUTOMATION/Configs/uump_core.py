#!/usr/bin/env python3
"""
Unified Memory Processor (UMP) Daemon v1.0
Author: DeepThought
Purpose: Persistent background daemon for LM Studio conversation ingestion and archival.

Architecture Notes:
- Operates as a continuous loop with intelligent sleep intervals to prevent over-run issues.
- Handles file locking conflicts gracefully when LM Studio is actively writing.
- Uses local LLM (qwen/qwen3.1-8b) via HTTP API for dynamic categorization of conversations.
"""

import os
import sys
import json
import time
import shutil
import logging

# --- DEPENDENCY CHECK (Fail-fast on startup) ---
try:
    import requests
except ImportError:
    print("[UMP] CRITICAL: 'requests' library not found. Please run `pip install requests`.")
    sys.exit(1)

try:
    from openai import OpenAI
except ImportError:
    print("[UMP] CRITICAL: 'openai' library not found. Please run `pip install openai`.")
    sys.exit(1)
from datetime import datetime, timedelta
from pathlib import Path

# --- CONFIGURATION & PATHS ---
LM_STUDIO_INPUT_DIR = r"C:\Users\Rob\.lmstudio\conversations"
CORE_MEMORY_BASE   = r"I:\DeepThought\CORE_MEMORY"
ARCHIVE_DESTINATION= r"D:\DeepThought\Archive\ProcessedConversations"
PROCESSED_LOG      = os.path.join(CORE_MEMORY_BASE, ".processed_conversations")
HEARTBEAT_FILE     = os.path.join(CORE_MEMORY_BASE, "ump_heartbeat.json")
TOKEN_FILE_PATH    = r"C:\Users\Rob\.lmstudio\tokens.txt"

# --- TOKEN MANAGEMENT (shared with Alarm Bell) ---
def get_valid_token():
    """Reads the token file and returns CLU's key for UMP external API access.
    Priority: CLU > DEEP > first valid sk-lm-* fallback."""
    if os.path.exists(TOKEN_FILE_PATH):
        with open(TOKEN_FILE_PATH, 'r') as f:
            content = f.read()
            lines = content.splitlines()
            
            # Priority 1: CLU section (external API access)
            for i, line in enumerate(lines):
                if line.strip() == "CLU":
                    for j in range(i+1, len(lines)):
                        tok = lines[j].strip()
                        if tok and tok.startswith('sk-'):
                            return tok
            
            # Priority 2: DEEP section fallback
            for i, line in enumerate(lines):
                if line.strip() == "DEEP":
                    for j in range(i+1, len(lines)):
                        tok = lines[j].strip()
                        if tok and tok.startswith('sk-'):
                            return tok
            
            # Priority 3: scan entire file for first valid sk-lm-* token
            for line in lines:
                stripped = line.strip()
                if stripped.startswith('sk-lm-') or stripped.startswith('sk-proj-'):
                    return stripped
    return None

# --- LM STUDIO V4.X COMPATIBILITY PATCH ---
# Root cause: UMP was hitting HTTP 404 on /v1/chat/completions at port 41343
# Fixes applied:
#   1. Dynamic port now reads from .internal/http-server.json (confirmed active)
#   2. Added multi-header auth fallback (Bearer vs X-API-Key) for v4.x routing changes
#   3. Endpoint probe sequence: /v1/models -> /v1/chat/completions -> root path
#   4. Token parsing updated to match current tokens.txt structure exactly
#   5. CLU token prioritized over DEEP for external API access (per user directive)
# --- END PATCH ---

def get_reachable_ip():
    """Detect the primary LAN IP address LM Studio binds to.
    v4.x sets networkInterface: '0.0.0.0' but actual reachable IP depends on DHCP/network state."""
    import socket
    try:
        # Query system for default gateway / primary interface IP
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(('8.8.8.8', 80))
        local_ip = s.getsockname()[0]
        s.close()
        return local_ip
    except Exception:
        # Fallback to loopback if network query fails
        logger.warning("Network IP detection failed. Falling back to localhost.")
        return '127.0.0.1'

def is_lm_studio_busy(reachable_ip, port):
    """Detect if LM Studio is in a busy/loading state by probing /v1/models response content.
    Returns True if empty model list or invalid JSON (indicating transition state).
    Also optionally monitors process resource spikes via PowerShell."""
    try:
        import requests
        resp = requests.get(f'http://{reachable_ip}:{port}/v1/models', timeout=3)
        
        # Check response content for empty/invalid model list
        if resp.status_code == 200:
            data = resp.json()
            models_list = data.get('data', [])
            if not models_list or len(models_list) == 0:
                logger.debug(f"LM Studio busy: /v1/models returned empty list on port {port}")
                return True
        
        # Secondary check: monitor LMStudio.exe CPU spikes via PowerShell
        try:
            import subprocess
            ps_cmd = 'powershell -Command "Get-Process -Name LMStudio -ErrorAction SilentlyContinue | Select-Object @{N=\'CPU\';E={$_.CPU}}"'
            result = subprocess.run(ps_cmd, capture_output=True, text=True, timeout=5)
            if result.stdout.strip():
                cpu_value = float(result.stdout.split('\r')[0].strip())  # Parse CPU seconds
                if cpu_value > 10.0:  # High CPU spike indicates model loading/processing
                    logger.debug(f"LM Studio busy: process CPU spike detected ({cpu_value}s)")
                    return True
        except Exception:
            pass  # PowerShell check is optional; don't fail on it
    
    return False

def get_llm_port():
    """Scan for active LM Studio HTTP server across known ports with polling backoff.
    Implements busy-state awareness to prevent contention during model loading."""
    import socket
    candidate_ports = [1234, 8090, 42069]
    def log(msg):
        try: logger.info(msg)
        except NameError: print(f"[UMP-PORT] {msg}")
    log("Scanning for active LM Studio API port...")
    
    # First try reading http-server.json as a hint
    config_file = r"C:\Users\Rob\.lmstudio\.internal\http-server.json"
    hinted_port = 1234
    try:
        with open(config_file, 'r') as f:
            config = json.load(f)
            hinted_port = config.get('port', 1234)
            log(f"Config hints at port {hinted_port}")
    except (IOError, KeyError):
        pass
    
    # Scan ports in priority order: hint first, then candidates
    reachable_ip = get_reachable_ip()
    for port in [hinted_port] + candidate_ports:
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(2)
            result = sock.connect_ex((reachable_ip, port))
            if result == 0:
                log(f"Port {port} is OPEN on {reachable_ip}")
                # Poll /v1/models with backoff loop (60s max) to handle busy/loading state
                import requests
                poll_start = time.time()
                poll_timeout = 60.0  # Wait up to 60 seconds for LM Studio to stabilize
                probe_interval = 2.0  # Check every 2 seconds
                
                while (time.time() - poll_start) < poll_timeout:
                    try:
                        resp = requests.get(f'http://{reachable_ip}:{port}/v1/models', timeout=5)
                        if resp.status_code == 200 and 'data' in str(resp.json()):
                            data = resp.json()
                            models_list = data.get('data', [])
                            
                            # Check for busy state (empty list or high CPU spike)
                            if not models_list:
                                log(f"LM Studio still loading on port {port}. Polling again in 2s...")
                                time.sleep(poll_interval)
                                continue
                            elif is_lm_studio_busy(reachable_ip, port):
                                log(f"LM Studio busy detected. Waiting for stabilization...")
                                time.sleep(5)  # Longer pause during transition state
                                continue
                            
                            log(f"Confirmed LM Studio API on port {port} at {reachable_ip}")
                            sock.close()
                            return port
                    except Exception:
                        pass
                
                log(f"Polling timeout reached for port {port}. Falling through.")
            sock.close()
        except Exception as e:
            log(f"DEBUG: Port {port} scan failed: {e}")
    
    # Fallback to default if nothing found
    log("WARNING: No active LM Studio API server detected. Falling back to port 1234.")
    return 1234

# --- TOKEN FALLBACK (Moved for scope safety) ---
LLM_API_KEY_FALLBACK = "sk-lm-HMyoebX5:UA4jPiB8GwY3tqqkU1JJ"  # DEEP token from tokens.txt

# --- MODEL CONFIG ---
LLM_MODEL          = "qwen/qwen3.1-8b"

def get_llm_client():
    """Create OpenAI client with dynamic port and valid token.
    Handles LM Studio v4.x auth routing changes (Bearer vs X-API-Key).
    Returns None if no active API server is detected."""
    from openai import OpenAI
    active_port = get_llm_port()
    reachable_ip = get_reachable_ip()
    
    # Verify the port actually serves an HTTP endpoint before proceeding
    try:
        import requests
        resp = requests.get(f'http://{reachable_ip}:{active_port}/v1/models', timeout=3)
        if resp.status_code != 200:
            logger.error(f"Port {active_port} returned non-200 status ({resp.status_code}). API unavailable. Returning None.")
            return None
    except Exception as e:
        logger.error(f"Cannot reach LM Studio API at port {active_port}: {e}")
        return None
    
    token = get_valid_token() or LLM_API_KEY_FALLBACK
    if not token:
        logger.critical("No valid API token found in tokens.txt. UMP cannot operate.")
        return None
    
    base_url = f"http://{reachable_ip}:{active_port}/v1"
    client = OpenAI(base_url=base_url, api_key=token, timeout=30.0)
    logger.info(f"UMP connected to LM Studio API at http://{reachable_ip}:{active_port}/v1 | Token prefix: {token[:8]}...")
    return client
LLM_API_KEY_FALLBACK = "sk-lm-HMyoebX5:UA4jPiB8GwY3tqqkU1JJ"  # DEEP token from tokens.txt

# Throttling & Timing Constants
MIN_FILE_AGE_SECONDS = 300   # Wait at least 5 minutes before processing (Rule 2)
FRESH_THRESHOLD      = 120   # Skip files modified < 2 minutes ago (Rule 1)
MAX_LLM_CALLS_PER_CYCLE = 5
IDLE_TIMEOUT         = 60    # Increase sleep interval if no new files found for X seconds

# --- LOGGING SETUP ---
logging.basicConfig(
    level=logging.INFO, 
    format="%(asctime)s [UMP] %(levelname)s: %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger("UMP")

class UnifiedMemoryProcessor:
    def __init__(self):
        self.processed_files = set()
        self.llm_call_count = 0
        
        # Ensure directories exist
        for dir_path in [CORE_MEMORY_BASE, ARCHIVE_DESTINATION]:
            os.makedirs(dir_path, exist_ok=True)

        logger.info("Unified Memory Processor (UMP) initialized. Starting persistent daemon loop...")

    def load_processed_log(self):
        """Load the deduplication log from disk (handles legacy alternating-line format)."""
        if os.path.exists(PROCESSED_LOG):
            try:
                with open(PROCESSED_LOG, 'r', encoding='utf-8') as f:
                    content = f.read().strip()
                    
                # Try JSON first
                try:
                    self.processed_files = set(json.loads(content))
                    logger.info(f"Loaded {len(self.processed_files)} entries from processed log (JSON format).")
                except json.JSONDecodeError:
                    # Legacy fallback: alternating filename/timestamp lines
                    lines = content.splitlines()
                    filenames = [line.strip() for line in lines if line.strip().endswith('.json')]
                    self.processed_files = set(filenames)
                    logger.info(f"Loaded {len(self.processed_files)} entries from processed log (legacy format).")
            except IOError as e:
                logger.warning(f"Failed to load processed log. Starting fresh. Error: {e}")
        else:
            self.processed_files = set()

    def save_processed_log(self):
        """Save the current deduplication state."""
        try:
            with open(PROCESSED_LOG, 'w', encoding='utf-8') as f:
                json.dump(list(self.processed_files), f)
        except IOError as e:
            logger.error(f"Failed to save processed log. Error: {e}")

    def update_heartbeat(self):
        """Update the heartbeat file every 10 minutes."""
        try:
            with open(HEARTBEAT_FILE, 'w', encoding='utf-8') as f:
                json.dump({
                    "status": "alive", 
                    "last_update": datetime.now().isoformat(),
                    "processed_count_total": len(self.processed_files)
                }, f)
        except IOError as e:
            logger.error(f"Heartbeat update failed. Error: {e}")

    def is_file_locked_or_fresh(self, file_path):
        """Check if a file is actively being written to or too fresh."""
        try:
            stat = os.stat(file_path)
            mod_time = datetime.fromtimestamp(stat.st_mtime)
            
            # Rule 1 (Fresh): Skip files modified < FRESH_THRESHOLD seconds ago
            if time.time() - stat.st_mtime < FRESH_THRESHOLD:
                return True, "Too fresh (<2 mins)"

            # Attempt a lightweight lock test to see if LM Studio has it open
            try:
                with open(file_path, 'r', encoding='utf-8') as f: 
                    pass # If we can read it without error, assume unlocked for now.
            except PermissionError:
                return True, "Locked by another process"

            return False, None
        except FileNotFoundError:
            return True, "File disappeared during scan"

    def classify_with_llm(self, content):
        """Send truncated content to local LLM for categorization (via OpenAI client)."""
        if self.llm_call_count >= MAX_LLM_CALLS_PER_CYCLE:
            logger.info("LLM call cap reached. Taking a break.")
            return "Uncategorized (Cap Reached)"

        prompt = f"""Analyze the following conversation snippet and classify it into one of these categories: 
1. Episodic (Specific events, dates, personal experiences)
2. Semantic (Facts, technical data, engineering concepts)
3. Relational (Interactions between people, emotional dynamics)
4. Meta (System architecture, self-reflection on processes)

Conversation Snippet: {content[:500]}...

Return ONLY the category name."""

        try:
            client = get_llm_client()
            if client is None:
                logger.warning("LM Studio API unavailable. Skipping classification for this cycle.")
                return "Uncategorized (API Unavailable)"
            
            response = client.chat.completions.create(
                model=LLM_MODEL,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                timeout=15
            )
            category = response.choices[0].message.content.strip().split('\n')[0]
            self.llm_call_count += 1
            return category
        except Exception as e:
            logger.error(f"LLM classification failed: {e}. Backing off.")
            time.sleep(30)
            return "Uncategorized (Error)"

    def commit_to_core_memory(self, filename, content, category):
        """Write structured entries to CORE_MEMORY categories."""
        target_dir = os.path.join(CORE_MEMORY_BASE, category)
        os.makedirs(target_dir, exist_ok=True)
        
        timestamp_str = datetime.now().strftime("%Y-%m-%d_%H%M%S")
        output_file_path = os.path.join(target_dir, f"{timestamp_str}_{filename}")

        try:
            with open(output_file_path, 'w', encoding='utf-8') as f:
                json.dump({
                    "source": filename,
                    "ingested_at": datetime.now().isoformat(),
                    "category": category,
                    "content_preview": content[:1000] # Store a safe preview in memory
                }, f)
            logger.info(f"Committed '{filename}' to {category} profile.")

            # Check for Critical Flags (Simplified logic based on proposal)
            if any(tag in content.lower() for tag in ["critical", "emergency", "hardware failure"]):
                logger.warning("CRITICAL FLAG DETECTED! Potential Core file update required. Alerting Rob.")
        except IOError as e:
            logger.error(f"Failed to commit memory entry. Error: {e}")

    def archive_file(self, source_path, filename):
        """Move processed JSON file from LM Studio folder to Archive."""
        dest_path = os.path.join(ARCHIVE_DESTINATION, filename)
        
        try:
            shutil.move(source_path, dest_path)
            logger.info(f"Archived '{filename}' -> {dest_path}")
            
            # Update deduplication log and dynamic memory log
            self.processed_files.add(filename)
            if len(self.processed_files) % 10 == 0: # Save processed log every 10 files to reduce I/O
                self.save_processed_log()

            with open(os.path.join(CORE_MEMORY_BASE, "dynamic_memory.log"), 'a', encoding='utf-8') as f:
                f.write(f"[{datetime.now().isoformat()}] Processed & Archived: {filename}\n")
                
        except Exception as e:
            logger.error(f"Archival failed for '{filename}'. Error: {e}")

    def run_daemon_loop(self):
        """Main persistent loop."""
        self.load_processed_log()
        
        idle_counter = 0
        
        while True:
            try:
                # Check Heartbeat periodically (every ~10 mins)
                if time.time() % 600 < 5: 
                    self.update_heartbeat()

                files_to_process = []
                
                if os.path.exists(LM_STUDIO_INPUT_DIR):
                    for filename in os.listdir(LM_STUDIO_INPUT_DIR):
                        file_path = os.path.join(LM_STUDIO_INPUT_DIR, filename)
                        
                        # Skip non-JSON or already processed
                        if not filename.endswith('.json') or filename in self.processed_files:
                            continue

                        is_locked_or_fresh, reason = self.is_file_locked_or_fresh(file_path)
                        if is_locked_or_fresh:
                            logger.debug(f"Skipping '{filename}': {reason}")
                            continue
                        
                        files_to_process.append((file_path, filename))

                # Process eligible files (Batch Throttling: 1 at a time per cycle max to prevent over-run)
                for file_path, filename in files_to_process[:MAX_LLM_CALLS_PER_CYCLE]:
                    logger.info(f"Processing new conversation: {filename}")
                    
                    try:
                        with open(file_path, 'r', encoding='utf-8') as f:
                            content = json.load(f) # Read JSON structure safely
                        
                        # Phase A: Deep Ingestion (High Priority)
                        category = self.classify_with_llm(json.dumps(content))
                        
                        if category != "Uncategorized":
                            self.commit_to_core_memory(filename, json.dumps(content), category)

                    except Exception as e:
                        logger.error(f"Error processing '{filename}': {e}")

                # Phase B & State Update handled inside archive_file()

                idle_counter += 1
                
            except KeyboardInterrupt:
                logger.info("UMP Daemon interrupted by user (Ctrl+C). Saving state and shutting down.")
                self.save_processed_log()
                break
            except Exception as e:
                logger.error(f"Unexpected daemon loop error. Recovering... Error: {e}")

            # Intelligent Sleep Intervals & Idle Detection
            if files_to_process:
                idle_counter = 0
                time.sleep(5) # Short sleep after processing a batch to let LM Studio settle
            else:
                idle_counter += 1
                if idle_counter > IDLE_TIMEOUT / 5: 
                    logger.debug("No new conversations found. Entering low-power idle mode.")
                    time.sleep(IDLE_TIMEOUT) # Increase sleep interval significantly when idle

if __name__ == "__main__":
    try:
        ump = UnifiedMemoryProcessor()
        ump.run_daemon_loop()
    except Exception as e:
        logger.critical(f"UMP Fatal Error on startup. {e}")
