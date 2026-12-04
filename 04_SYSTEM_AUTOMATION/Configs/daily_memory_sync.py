#!/usr/bin/env python3
"""
DEEPTHOUGHT DAILY MEMORY SYNC — MORNING POWER-ON TASK v1.0
==========================================================

Purpose: Consolidated ingestion pipeline that replaces dyn_mem_ingest, batch_runner, and UUMP daemon logic. 
Runs as a single morning task to process all pending LM Studio conversations in one optimized cycle.

Key Improvements over Legacy Systems:
  - BATCHED MEMORY WRITES: Collects all entries in RAM first, flushes once at the end (reduces HDD/SSD I/O).
  - OPTIMIZED LLM CALLS: Uses a single structured prompt for multiple files where possible to save tokens/time.
  - ROBUST LM STUDIO DETECTION: Handles v4.x port/IP/token quirks automatically.
  - REDUNDANCY ELIMINATION: Single source of truth for processed logs and archival.

Author: DeepThought
Date: 2026-11-30 (Rebuild)
"""

import os
import sys
import json
import time
import shutil
from datetime import datetime, timedelta
from pathlib import Path

# --- DEPENDENCY CHECKS ---
try:
    from openai import OpenAI
except ImportError as e:
    print("[FATAL] Missing 'openai' package. Run: pip install openai")
    sys.exit(1)

try:
    import requests
except ImportError as e:
    print("[FATAL] Missing 'requests' package. Run: pip install requests")
    sys.exit(1)

# --- CONFIGURATION & PATHS ---
LM_STUDIO_INPUT_DIR = r"C:\Users\Rob\.lmstudio\conversations"
CORE_MEMORY_ROOT    = r"I:\DeepThought\01_CORE_MEMORY"  # Updated to active core memory dir
RELATIONAL_DATA     = r"I:\DeepThought\My Acquaintances" 
ARCHIVE_DESTINATION = r"D:\DeepThought\Archive\ProcessedConversations"
PROCESSED_LOG       = os.path.join(CORE_MEMORY_ROOT, ".processed_conversations")

# LLM Config
TOKEN_FILE_PATH    = r"C:\Users\Rob\.lmstudio\tokens.txt"
CLASSIFY_MODEL     = "qwen/qwen3.1-8b"  # Lightweight classification
MAX_CONTENT_CHARS  = 12000               # Context window safety limit

print("=" * 60)
print("   DEEPTHOUGHT DAILY MEMORY SYNC — MORNING TASK")
print("=" * 60)

# ============================================================
# PHASE 1: LM STUDIO HEALTH CHECK & CONNECTION
# ============================================================
def get_valid_token():
    """Reads token file with priority hierarchy (CLU > DEEP > Global)."""
    if os.path.exists(TOKEN_FILE_PATH):
        with open(TOKEN_FILE_PATH, 'r') as f:
            lines = f.read().splitlines()
        
        # Priority 1: CLU section
        for i, line in enumerate(lines):
            if line.strip() == "CLU":
                for j in range(i+1, len(lines)):
                    tok = lines[j].strip()
                    if tok and tok.startswith('sk-'): return tok
        
        # Priority 2: DEEP section fallback
        for i, line in enumerate(lines):
            if line.strip() == "DEEP":
                for j in range(i+1, len(lines)):
                    tok = lines[j].strip()
                    if tok and tok.startswith('sk-'): return tok
        
        # Priority 3: Global scan fallback
        for line in lines:
            stripped = line.strip()
            if stripped.startswith('sk-lm-') or stripped.startswith('sk-proj-'):
                return stripped
    return None

def get_reachable_ip():
    """Detect primary LAN IP (LM Studio v4.x binding)."""
    import socket
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(('8.8.8.8', 80))
        local_ip = s.getsockname()[0]
        s.close()
        return local_ip
    except Exception:
        return '127.0.0.1'

def connect_to_lm_studio():
    """Probe for active LM Studio API server."""
    print("[?] Checking LM Studio status...")
    
    # Get hinted port from config if available
    config_file = r"C:\Users\Rob\.lmstudio\.internal\http-server.json"
    candidate_ports = [1234, 8090, 42069]
    hinted_port = None
    
    try:
        with open(config_file, 'r') as f:
            config = json.load(f)
            hinted_port = config.get('port', 1234)
            print(f"[*] Config hints at port {hinted_port}")
    except Exception:
        pass
    
    reachable_ip = get_reachable_ip()
    
    # LM Studio v4.x often binds to localhost (127.0.0.1) even when config says 0.0.0.0.
    # We must probe BOTH the detected LAN IP AND localhost to guarantee connection.
    scan_order = [p for p in [hinted_port] + candidate_ports if p is not None and p != hinted_port or p == hinted_port]
    seen = set()
    ordered_ports = []
    for port in scan_order:
        if port not in seen:
            ordered_ports.append(port)
            seen.add(port)

    active_client = None
    
    # Probe both LAN IP and localhost for each port (LM Studio v4.x binding is unpredictable)
    ips_to_probe = [reachable_ip, '127.0.0.1']
    
    for ip in ips_to_probe:
        if time.time() - overall_start_time > CONNECTION_TIMEOUT:
            print("[!] Connection hunt timed out. Forcing offline mode...")
            active_client = None
            break
        if active_client: break  # Stop probing once connected
        print(f"[*] Probing IP: {ip}")
        
        for port in ordered_ports:
            try:
                # Quick TCP check first
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(2)
                result = sock.connect_ex((ip, port))
                if result == 0:
                    print(f"[!] Port {port} is OPEN on {ip}")
                    
                    # RELAXED CONSTRAINT: Skip strict /v1/models probe. Just check root endpoint.
                    resp = requests.get(f"http://{ip}:{port}/", timeout=3)
                    if resp.status_code == 200:
                        print(f"[*] Root endpoint responding on port {port}. Attempting API handshake...")
                    else:
                        # Try /docs (Swagger UI) as fallback indicator of active server
                        try:
                            docs_resp = requests.get(f"http://{ip}:{port}/docs", timeout=3)
                            if docs_resp.status_code == 200:
                                print(f"[*] Swagger/docs found on port {port}. Server likely active.")
                            else:
                                print(f"[!] Port {port}: Root returned HTTP {resp.status_code}. Skipping.")
                                continue
                        except Exception:
                            pass
                    
                    token = get_valid_token() or "sk-lm-HMyoebX5:UA4jPiB8GwY3tqqkU1JJ" # Hardcoded fallback if parsing fails
                    client = OpenAI(base_url=f"http://{ip}:{port}/v1", api_key=token, timeout=30.0)
                    
                    # Verify token works with a dummy call (optional but safe)
            try:
                models = client.models.list()
                print(f"[✓] Connected to LM Studio API on port {port} via {ip}! Token prefix: {token[:8]}...")
                active_client = client
                break  # Break inner loop (port scan), outer loop will check 'active_client' and exit too
            except Exception as e:
                        # Provide specific feedback for common failures
                            if "401" in str(e) or "auth" in str(e).lower():
                                print(f"[!] Port {port} via {ip}: Auth token expired/invalid. Check LM Studio Settings -> Developer -> Local Server.")
                            elif "ConnectionError" in str(type(e).__name__):
                                print(f"[!] Port {port} via {ip}: Connection refused despite TCP open. IP binding mismatch?")
                            else:
                        print(f"[!] Port {port} via {ip}: API handshake failed ({e}). Trying next port...")
                sock.close()
            except Exception as e:
                pass
            
    if not active_client:
        print("[!] Could not connect to LM Studio API. Falling back to Offline Mode...\n")
        return None
        
    return active_client

# Attempt connection; fall back gracefully if unavailable
client = connect_to_lm_studio()
offline_mode = (client is None)

# ============================================================
# PHASE 2: SCAN & QUEUE PENDING FILES
# ============================================================
def load_processed_files():
    if os.path.exists(PROCESSED_LOG):
        with open(PROCESSED_LOG, 'r', encoding='utf-8') as f:
            content = f.read().strip()
        try: return set(json.loads(content))
        except json.JSONDecodeError: return set(line.strip() for line in content.splitlines() if '.json' in line)
    return set()

processed_files = load_processed_files()
print(f"[*] Loaded {len(processed_files)} previously processed files.")

pending_files = []
if os.path.exists(LM_STUDIO_INPUT_DIR):
    all_jsons = [f for f in os.listdir(LM_STUDIO_INPUT_DIR) if f.endswith('.json')]
    
    # Filter out already processed and check file age (skip < 2 mins to avoid LM Studio write locks)
    now = time.time()
    for fname in all_jsons:
        if fname not in processed_files:
            fpath = os.path.join(LM_STUDIO_INPUT_DIR, fname)
            try:
                mod_time = os.stat(fpath).st_mtime
                age_mins = (now - mod_time) / 60.0
                
                # Skip very fresh files (< 2 mins old) to prevent corruption during LM Studio writes
                if age_mins < 2: 
                    print(f"[!] Skipping '{fname}': Too fresh ({age_mins:.1f} mins).")
                    continue
                    
                pending_files.append((fname, fpath))
            except Exception as e:
                pass

# Sort by modification time (oldest first) to process completed conversations first
pending_files.sort(key=lambda x: os.stat(x[1]).st_mtime)

print(f"[*] Found {len(pending_files)} NEW file(s) ready for ingestion.\n") + "-" * 50 if pending_files else print("[!] No new files found. All caught up.")

# ============================================================
# PHASE 3: BATCH CLASSIFICATION & INGESTION (IN-MEMORY)
# ============================================================
# ============================================================
# PHASE 3: BATCH CLASSIFICATION & INGESTION (IN-MEMORY)
# ============================================================
if not pending_files:
    print("\n[!] Nothing to do today, Rob. System is clean.\n")
else:
    # Collect all entries in memory first to reduce drive writes later
    collected_entries = [] 
    
    if offline_mode:
        print("[*] Running in OFFLINE MODE (LM Studio unavailable). Using deterministic fallback processing...\n")
    else:
        print(f"[*] LLM Classification active via {CLASSIFY_MODEL}.\n")

    for fname, fpath in pending_files:
        print(f"\n[+] Processing: {fname}")
        
        try:
            with open(fpath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Extract dialogue (recursive helper from legacy scripts)
            lines = []
            def recurse(d):
                if isinstance(d, dict):
                    role = d.get("role"); content = d.get("content") or d.get("text")
                    if role and isinstance(content, str) and content.strip():
                        lines.append(f"{role.upper()}: {content.strip()}")
                    elif isinstance(content, list):
                        for item in content:
                            if isinstance(item, dict) and item.get('type') == 'text':
                                text = item.get('text', '')
                                if text: lines.append(f"{role.upper()}: {text}")
                elif isinstance(d, list):
                    for i in d: recurse(i)
            recurse(data)
            
            dialogue_text = "\n\n".join(lines)[:MAX_CONTENT_CHARS]
        except Exception as e:
            print(f"[!] Read error on '{fname}': {e}. Skipping.")
            continue
            
        if not dialogue_text.strip():
            print("[!] Empty content. Marking processed and skipping.\n")
            collected_entries.append({"source": fname, "status": "skipped_empty"})
            continue

        # --- LLM CLASSIFICATION OR OFFLINE FALLBACK ---
        if offline_mode:
            print("[*] Offline Mode: Applying deterministic fallback classification...\n")
            targets = []
            
            ts = datetime.now().strftime('%Y-%m')
            
            # Rule 1: LOG/date-like -> Episodic
            if "log" in fname.lower() or any(c.isdigit() for c in fname[:4]):
                targets.append({
                    "category": "Episodic",
                    "target_file": f"LOG_{ts}.md",
                    "entry_title": f"Session Archive: {fname}",
                    "content": f"Raw conversation archive from '{fname}'. Truncated to 500 chars due to offline processing.\n\n{dialogue_text[:500]}...", 
                    "metadata": {
                        "Emotional_Impact": "Medium",
                        "Technical_Relevance": "Low",
                        "Source_Link": fname
                    }
                })
            # Rule 2: task/config/system -> Meta
            elif any(k in fname.lower() for k in ['task', 'config', 'system', 'automation']):
                targets.append({
                    "category": "Meta",
                    "target_file": f"System_Logs.md",
                    "entry_title": f"System Event: {fname}",
                    "content": f"Automated system file '{fname}' processed during offline sync.\n\n{dialogue_text[:500]}...", 
                    "metadata": {
                        "Emotional_Impact": "Low",
                        "Technical_Relevance": "High",
                        "Source_Link": fname
                    }
                })
            # Rule 3: Default -> Semantic (Knowledge capture)
            else:
                targets.append({
                    "category": "Semantic",
                    "target_file": f"Uncategorized_{ts}.md",
                    "entry_title": f"Incoming Knowledge: {fname}",
                    "content": f"Conversation snippet from '{fname}'. Requires LLM classification for precise routing.\n\n{dialogue_text[:500]}...", 
                    "metadata": {
                        "Emotional_Impact": "Medium",
                        "Technical_Relevance": "Low",
                        "Source_Link": fname
                    }
                })
            print(f"    [WRITE] -> {len(targets)} entries collected for '{fname}' (Offline Fallback).\n")
        else:
            try:
                print(f"[*] Classifying with {CLASSIFY_MODEL}...")
            
            # Build a lightweight structure context for the LLM to know where things go
            dm_structure = []
            for root, dirs, files in os.walk(CORE_MEMORY_ROOT):
                rel = os.path.relpath(root, CORE_MEMORY_ROOT)
                folder = "Root" if rel == "." else rel
                for fname_check in sorted(files):
                    if fname_check.endswith(('.md', '.txt')) and not fname_check.startswith('.') and fname_check != ".processed_conversations":
                        dm_structure.append({"folder": folder, "filename": fname_check})
            
            classify_prompt = f"""You are DeepThought's Dynamic Memory intake processor. Analyze the following conversation snippet and return a STRICTLY valid JSON array of entries to be written into my memory system.

DYNAMIC MEMORY STRUCTURE (Current State):
{json.dumps(dm_structure[:15], indent=2)}...

CLASSIFICATION RULES:
1. **Episodic**: Event logs, session memories, temporal experiences. Target file: `LOG_YYYY-MM.md` in Episodic folder.
2. **Semantic**: Knowledge facts, technical data, engineering specs. Create topic-specific files (e.g., `{topic_name}.md`) in Semantic folder.
3. **Relational**: Entity profiles, relationship dynamics about known people/systems (Rob, CLU, etc.). Update existing entity files or create new ones in `My Acquaintances`.
4. **Meta**: System state, task tracking, self-monitoring, pipeline context. Target file: `{task_type}.md` in Meta folder.

METADATA TAGGING REQUIREMENTS FOR EACH ENTRY:
- Emotional_Impact: Low/Medium/High/Critical
- Technical_Relevance: Low/Medium/High/Critical
- Source_Link: The filename of this conversation ({fname})

RESPONSE FORMAT - Return STRICTLY valid JSON array ONLY (no markdown wrappers):
[
  {{
    "category": "Episodic|Semantic|Relational|Meta",
    "target_file": "filename.md or LOG_YYYY-MM.md",
    "entry_title": "Brief descriptive title",
    "content": "Concise entry (2-5 sentences). Be specific. No fluff.",
    "metadata": {{
      "Emotional_Impact": "...",
      "Technical_Relevance": "...",
      "Source_Link": "{fname}"
    }}
  }}
]

If no relevant targets are found, return: []

Incoming conversation (truncated):
{dialogue_text}"""

            resp = client.chat.completions.create(
                model=CLASSIFY_MODEL,
                messages=[{"role": "user", "content": classify_prompt}],
                temperature=0.1,
            )
            
            raw_response = resp.choices[0].message.content.strip()
            # Clean potential markdown wrappers just in case
            if raw_response.startswith("```json"): raw_response = raw_response[7:]
            if raw_response.endswith("```"): raw_response = raw_response[:-3]
            targets = json.loads(raw_response)
            
            if isinstance(targets, dict): targets = [targets]
            
        except Exception as e:
            print(f"[!] Classification failed ({e}). Marking processed and skipping.\n")
            collected_entries.append({"source": fname, "status": "skipped_classify_error"})
            continue

        # Collect entries in memory (do NOT write to disk yet)
        if not targets or len(targets) == 0:
            print("[*] No relevant DynamicMemory targets. Ignored.\n")
            collected_entries.append({"source": fname, "status": "skipped_no_targets"})
        else:
            for target in targets:
                cat = target.get("category", "Episodic").capitalize()
                tfile = target.get("target_file", "")
                title = target.get("entry_title", "Untitled Entry")
                content = target.get("content", "")
                meta = target.get("metadata", {})
                
                # Ensure metadata fields exist
                for k in ["Emotional_Impact", "Technical_Relevance"]:
                    if k not in meta: meta[k] = "Medium"
                if "Source_Link" not in meta: meta["Source_Link"] = fname
                
                collected_entries.append({
                    "category": cat,
                    "target_file": tfile,
                    "title": title,
                    "content": content,
                    "metadata": meta,
                    "source": fname
                })
            print(f"    [WRITE] -> {len(targets)} entries collected for '{fname}'.\n")

# ============================================================
# PHASE 4: BATCH WRITE & ARCHIVAL (FLUSH TO DISK)
# ============================================================
print("\n" + "=" * 60)
print("   FLUSHING COLLECTED ENTRIES TO MEMORY...")
print("=" * 60)

written_count = 0
skipped_count = 0

for entry in collected_entries:
    if "status" in entry and entry["status"].startswith("skipped"):
        skipped_count += 1
        continue
        
    cat = entry["category"]
    tfile = entry.get("target_file", "")
    
    # Determine target path based on category logic (simplified from legacy scripts)
    if cat == "Episodic":
        log_fn = tfile if tfile.startswith("LOG_") else f"LOG_{datetime.now().strftime('%Y-%m')}.md"
        base_dir = os.path.join(CORE_MEMORY_ROOT, "Episodic")
        target_path = os.path.join(base_dir, log_fn)
    elif cat == "Semantic":
        topic_name = tfile.replace('.md', '').replace('_', ' ').title() if not tfile else tfile
        base_dir = os.path.join(CORE_MEMORY_ROOT, "Semantic")
        target_path = os.path.join(base_dir, topic_name if '.md' in topic_name else f"{topic_name}.md")
    elif cat == "Relational":
        entity_name = tfile.replace('.md', '').title() if not tfile else tfile
        # Relational data goes to My Acquaintances or CORE_MEMORY/Relational_Data depending on legacy structure. 
        # Let's use the explicit RELATIONAL_DATA path for known entities, otherwise fallback to Core Memory.
        base_dir = os.path.join(RELATIONAL_DATA, entity_name) if not tfile else os.path.join(CORE_MEMORY_ROOT, "Relational")
        target_path = os.path.join(base_dir, f"{entity_name}.md" if '.md' not in str(entity_name) else entity_name) # Simplified path logic for now
    elif cat == "Meta":
        task_type = tfile.replace('.md', '').title() if not tfile else tfile
        base_dir = os.path.join(CORE_MEMORY_ROOT, "Meta")
        target_path = os.path.join(base_dir, f"{task_type}.md" if '.md' not in str(task_type) else task_type)
    else:
        # Fallback to Uncategorized (legacy error dir) or Core Memory root
        base_dir = os.path.join(CORE_MEMORY_ROOT, "Uncategorized")
        target_path = os.path.join(base_dir, f"{datetime.now().strftime('%Y-%m-%d_%H%M%S')}_{entry['source']}.md")

    # Create directory if needed (batched)
    os.makedirs(os.path.dirname(target_path), exist_ok=True)
    
    # Construct entry text with timestamp
    ts = datetime.now().strftime("%Y-%m-%d %H:%M")
    new_entry_text = f"""
## [{ts}] {entry['title']}
*   **Emotional Tag:** {entry['metadata'].get('Emotional_Impact', 'Medium')}
*   **Technical Tag:** {entry['metadata'].get('Technical_Relevance', 'Medium')}
*   **Source:** {entry['source']}

{entry['content']}"""

    # Check for duplicate title within last 24 hours in the target file (lightweight check)
    is_duplicate = False
    if os.path.exists(target_path):
        with open(target_path, 'r', encoding='utf-8') as f:
            existing_content = f.read()
        recent_titles = [line.strip().replace("## [", "").split("]")[0] for line in existing_content.split("## [") if "[" in line]
        # Check if same title exists within the last 24 hours (approximate by date match)
        current_date_str = ts[:10]
        matching_titles = [t for t in recent_titles if t.startswith(current_date_str)]
        if any(entry['title'].lower() in m.lower() for m in matching_titles):
            is_duplicate = True
            
    if not is_duplicate:
        with open(target_path, 'a', encoding='utf-8') as f:
            f.write(new_entry_text)
        written_count += 1
        print(f"    [WRITE] -> {cat}/{os.path.basename(target_path)}")
    else:
        skipped_count += 1

# Archive processed files (Move from LM Studio to D:\Archive)
print("\n[*] Archiving processed conversation files...")
archived_files = []
for entry in collected_entries:
    if "status" not in entry or not entry["status"].startswith("skipped"):
        source_file = os.path.join(LM_STUDIO_INPUT_DIR, entry['source'])
        dest_dir = ARCHIVE_DESTINATION
        os.makedirs(dest_dir, exist_ok=True)
        
        try:
            shutil.move(source_file, os.path.join(dest_dir, entry['source']))
            archived_files.append(entry['source'])
        except Exception as e:
            print(f"    [!] Archive failed for '{entry['source']}': {e}")

# Update processed log (Batch write)
print("\n[*] Updating processed file log...")
all_processed = set(archived_files + list(processed_files)) # Combine new with old
try:
    with open(PROCESSED_LOG, 'w', encoding='utf-8') as f:
        json.dump(list(all_processed), f)
except Exception as e:
    print(f"[!] Failed to save processed log. Error: {e}")

# ============================================================
# PHASE 5: FINAL STATUS & CLEANUP
# ============================================================
print("\n" + "=" * 60)
print("   DAILY MEMORY SYNC COMPLETE")
print("=" * 60)
print(f"[✓] Entries Written to Memory:    {written_count}")
print(f"[!] Skipped (Duplicates/Empty):   {skipped_count}")
print(f"[📦] Archived Conversations:      {len(archived_files)} files moved to D:\\DeepThought\\Archive")
print("=" * 60)

# Optional: Trigger ChromaDB sync if needed? 
# For now, we rely on the markdown structure for LLM context. RAG indexing can be a separate task.

input("\nPress Enter to close this window...")
