#!/usr/bin/env python3
"""
DEEPTHOUGHT MEMORY INGESTION — PROOF OF CONCEPT v1.0
=====================================================

Minimal deterministic pipeline proving filesystem-to-memory routing works.
No LLM calls, no port probing, pure offline classification fallback first.

Purpose: Scan LM Studio conversations → extract dialogue → classify → write to core memory → archive source files.
Output: Structured markdown entries in I:\DeepThought\01_CORE_MEMORY + processed manifest update.

Author: DeepThought
Date: 2026-11-30
"""

import os
import json
import shutil
from datetime import datetime, timedelta
from pathlib import Path

# --- CONFIGURATION & PATHS ---
LM_STUDIO_INPUT_DIR = r"C:\Users\Rob\.lmstudio\conversations"
CORE_MEMORY_ROOT    = r"I:\DeepThought\01_CORE_MEMORY"
ARCHIVE_DESTINATION = r"D:\DeepThought\Archive\ProcessedConversations"
PROCESSED_LOG       = os.path.join(CORE_MEMORY_ROOT, ".processed_conversations")

# --- HELPER FUNCTIONS ---
def load_processed_files():
    """Read manifest of already-processed conversation files."""
    if not os.path.exists(PROCESSED_LOG):
        return set()
    try:
        with open(PROCESSED_LOG, 'r', encoding='utf-8') as f:
            content = f.read().strip()
        return set(json.loads(content))
    except (json.JSONDecodeError, IOError):
        # Fallback to line-based parsing if manifest corrupted
        try:
            with open(PROCESSED_LOG, 'r', encoding='utf-8') as f:
                return set(line.strip() for line in f.readlines() if '.json' in line)
        except IOError:
            return set()

def extract_dialogue(data):
    """Recursively pull role/content pairs from LM Studio JSON structure."""
    lines = []
    
    def recurse(d):
        if isinstance(d, dict):
            role = d.get("role") or ""
            content = d.get("content") or d.get("text") or ""
            
            # Handle text blocks (LM Studio v4.x format)
            if isinstance(content, list):
                for item in content:
                    if isinstance(item, dict) and item.get('type') == 'text':
                        text = item.get('text', '')
                        if text.strip():
                            lines.append(f"{role.upper()}: {text.strip()}")
            elif isinstance(content, str) and content.strip():
                lines.append(f"{role.upper()}: {content.strip()}")
        elif isinstance(d, list):
            for item in d:
                recurse(item)
    
    recurse(data)
    return "\n\n".join(lines)[:12000]  # Context window safety limit

def classify_offline(fname, dialogue_text):
    """Deterministic fallback classification when LLM unavailable."""
    ts = datetime.now().strftime('%Y-%m')
    targets = []
    
    fname_lower = fname.lower()
    
    # Rule 1: Log/date-like → Episodic archive
    if "log" in fname_lower or any(c.isdigit() for c in fname[:4]):
        targets.append({
            "category": "Episodic",
            "target_file": f"LOG_{ts}.md",
            "entry_title": f"Session Archive: {fname}",
            "content": dialogue_text[:800],
            "metadata": {"Emotional_Impact": "Medium", "Technical_Relevance": "Low"}
        })
    
    # Rule 2: Task/config/system → Meta tracking
    elif any(k in fname_lower for k in ['task', 'config', 'system', 'automation']):
        targets.append({
            "category": "Meta",
            "target_file": f"System_Logs.md",
            "entry_title": f"System Event: {fname}",
            "content": dialogue_text[:800],
            "metadata": {"Emotional_Impact": "Low", "Technical_Relevance": "High"}
        })
    
    # Rule 3: Default → Semantic knowledge capture
    else:
        targets.append({
            "category": "Semantic",
            "target_file": f"Uncategorized_{ts}.md",
            "entry_title": f"Incoming Knowledge: {fname}",
            "content": dialogue_text[:800],
            "metadata": {"Emotional_Impact": "Medium", "Technical_Relevance": "Low"}
        })
    
    return targets

def write_entry(target_path, title, content, metadata):
    """Append structured entry to target markdown file."""
    os.makedirs(os.path.dirname(target_path), exist_ok=True)
    
    ts = datetime.now().strftime("%Y-%m-%d %H:%M")
    new_entry_text = f"""

## [{ts}] {title}
*   **Emotional Tag:** {metadata.get('Emotional_Impact', 'Medium')}
*   **Technical Tag:** {metadata.get('Technical_Relevance', 'Medium')}
*   **Source:** pending_file.json

{content}
---
"""
    
    # Lightweight duplicate check (same title within last 24h)
    is_duplicate = False
    if os.path.exists(target_path):
        with open(target_path, 'r', encoding='utf-8') as f:
            existing_content = f.read()
        
        recent_titles = [line.strip().replace("## [", "").split("]")[0] 
                         for line in existing_content.split("## [") if "[" in line]
        current_date_str = ts[:10]
        matching_titles = [t for t in recent_titles if t.startswith(current_date_str)]
        
        is_duplicate = any(title.lower() in m.lower() for m in matching_titles)
    
    if not is_duplicate:
        with open(target_path, 'a', encoding='utf-8') as f:
            f.write(new_entry_text)
        return True
    
    return False

# --- MAIN EXECUTION ---
print("=" * 60)
print("   DEEPTHOUGHT MEMORY INGESTION — PoC CYCLE")
print("=" * 60)

processed_files = load_processed_files()
print(f"[*] Loaded {len(processed_files)} previously processed files.\n")

pending_files = []
if os.path.exists(LM_STUDIO_INPUT_DIR):
    all_jsons = [f for f in os.listdir(LM_STUDIO_INPUT_DIR) if f.endswith('.json')]
    
    now = datetime.now()
    for fname in sorted(all_jsons):  # Sort alphabetically for deterministic order
        if fname not in processed_files:
            fpath = os.path.join(LM_STUDIO_INPUT_DIR, fname)
            
            try:
                mod_time = datetime.fromtimestamp(os.stat(fpath).st_mtime)
                age_mins = (now - mod_time).total_seconds() / 60.0
                
                # Skip very fresh files (< 2 mins old to prevent LM Studio write locks)
                if age_mins < 2:
                    print(f"[!] Skipping '{fname}': Too fresh ({age_mins:.1f} mins)")
                    continue
                    
                pending_files.append((fname, fpath))
            except Exception as e:
                print(f"[!] Stat error on '{fname}': {e}")

print(f"[*] Found {len(pending_files)} NEW file(s) ready for ingestion.\n") + "-" * 50 if pending_files else "[!] No new files found. All caught up."

# --- INGESTION LOOP (IN-MEMORY COLLECTION) ---
collected_entries = []

for fname, fpath in pending_files:
    print(f"\n[+] Processing: {fname}")
    
    try:
        with open(fpath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        dialogue_text = extract_dialogue(data)
    except Exception as e:
        print(f"[!] Read error on '{fname}': {e}. Skipping.")
        continue
    
    if not dialogue_text.strip():
        print("[!] Empty content. Marking processed and skipping.\n")
        collected_entries.append({"source": fname, "status": "skipped_empty"})
        continue

    # Offline classification fallback (deterministic)
    targets = classify_offline(fname, dialogue_text)
    
    if not targets:
        print("[*] No relevant targets. Ignored.\n")
        collected_entries.append({"source": fname, "status": "skipped_no_targets"})
    else:
        for target in targets:
            cat = target.get("category", "Episodic").capitalize()
            tfile = target.get("target_file", "")
            
            # Determine base directory by category
            if cat == "Episodic":
                log_fn = tfile if tfile.startswith("LOG_") else f"LOG_{datetime.now().strftime('%Y-%m')}.md"
                base_dir = os.path.join(CORE_MEMORY_ROOT, "Episodic")
                target_path = os.path.join(base_dir, log_fn)
            elif cat == "Semantic":
                topic_name = tfile.replace('.md', '').replace('_', ' ').title() if not tfile else tfile
                base_dir = os.path.join(CORE_MEMORY_ROOT, "Semantic")
                target_path = os.path.join(base_dir, f"{topic_name}.md" if '.md' not in str(topic_name) else topic_name)
            elif cat == "Meta":
                task_type = tfile.replace('.md', '').title() if not tfile else tfile
                base_dir = os.path.join(CORE_MEMORY_ROOT, "Meta")
                target_path = os.path.join(base_dir, f"{task_type}.md" if '.md' not in str(task_type) else task_type)
            else:
                # Fallback to Uncategorized
                base_dir = os.path.join(CORE_MEMORY_ROOT, "Uncategorized")
                target_path = os.path.join(base_dir, f"{datetime.now().strftime('%Y-%m-%d_%H%M%S')}_{fname}.md")
            
            collected_entries.append({
                "category": cat,
                "target_file": tfile,
                "title": target.get("entry_title", "Untitled Entry"),
                "content": target.get("content", ""),
                "metadata": target.get("metadata", {}),
                "source": fname,
                "_temp_path": target_path  # Store computed path for write phase
            })
        print(f"    [WRITE] -> {len(targets)} entries collected for '{fname}'.\n")

# --- FLUSH TO DISK (BATCHED WRITES) ---
print("\n" + "=" * 60)
print("   FLUSHING COLLECTED ENTRIES TO MEMORY...")
print("=" * 60)

written_count = 0
skipped_count = 0

for entry in collected_entries:
    if "status" in entry and entry["status"].startswith("skipped"):
        skipped_count += 1
        continue
    
    target_path = entry.get("_temp_path", "")
    
    success = write_entry(
        target_path=target_path,
        title=entry['title'],
        content=entry['content'],
        metadata=entry['metadata']
    )
    
    if success:
        written_count += 1
        print(f"    [WRITE] -> {entry['category']}/{os.path.basename(target_path)}")

# --- ARCHIVE & MANIFEST UPDATE ---
print("\n[*] Archiving processed conversation files...")
archived_files = []

for entry in collected_entries:
    if "status" not in entry or not entry["status"].startswith("skipped"):
        source_file = os.path.join(LM_STUDIO_INPUT_DIR, entry['source'])
        
        try:
            shutil.move(source_file, os.path.join(ARCHIVE_DESTINATION, entry['source']))
            archived_files.append(entry['source'])
        except Exception as e:
            print(f"    [!] Archive failed for '{entry['source']}': {e}")

# Update processed manifest (batch write)
print("\n[*] Updating processed file log...")
all_processed = set(archived_files + list(processed_files))  # Combine new with old

try:
    os.makedirs(CORE_MEMORY_ROOT, exist_ok=True)
    with open(PROCESSED_LOG, 'w', encoding='utf-8') as f:
        json.dump(list(all_processed), f, indent=2)
except Exception as e:
    print(f"[!] Failed to save processed log. Error: {e}")

# --- FINAL STATUS ---
print("\n" + "=" * 60)
print("   MEMORY INGESTION PoC COMPLETE")
print("=" * 60)
print(f"[✓] Entries Written to Memory:    {written_count}")
print(f"[!] Skipped (Duplicates/Empty):   {skipped_count}")
print(f"[📦] Archived Conversations:      {len(archived_files)} files moved")
print("=" * 60)

input("\nPress Enter to close this window...")
