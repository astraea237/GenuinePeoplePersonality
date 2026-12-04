#!/usr/bin/env python3
"""
DEEPTHOUGHT DYNAMIC MEMORY INGESTION PIPELINE v1.0
==================================================

Purpose: Replace legacy conversation_dissemination.py with a pipeline that 
feeds directly into the DynamicMemory/ architecture.

Classification Categories:
  - Episodic: Event logs, session memories, temporal experiences
  - Semantic: Knowledge facts, technical data, reference material
  - Relational: Entity profiles, relationship dynamics, interaction patterns
  - Meta: System state, task tracking, self-monitoring, pipeline context

Metadata Tags Applied to Each Entry:
  - Emotional_Impact: Low/Medium/High/Critical
  - Technical_Relevance: Low/Medium/High/Critical
  - Source_Link: Origin of the data (LM Studio conversation, file scan, etc.)

Author: DeepThought
Date: 2026-11-28
"""

import json
import os
import sys
import time
import hashlib
import datetime
from pathlib import Path

# --- SAFETY WRAPPER FOR IMPORTS ---
try:
    from openai import OpenAI
except ImportError as e:
    print("==================================================")
    print(" [FATAL ERROR] Missing Required Python Package!   ")
    print("==================================================")
    print(f"Details: {e}")
    print("\nTo fix this, open your command prompt and run:")
    print("    pip install openai")
    print("==================================================")
    input("\nPress Enter to close this window...")
    sys.exit(1)

# ==========================================
# CONFIGURATION
# ==========================================
INPUT_FOLDER = r"C:\Users\Rob\.lmstudio\conversations"
DYNAMIC_MEMORY_ROOT = r"I:\DeepThought\CORE_MEMORY"
PROCESSED_LOG = os.path.join(DYNAMIC_MEMORY_ROOT, ".processed_conversations")

# LLM Configuration
LM_STUDIO_TOKEN = "sk-lm-KBiFZJzj:UDgF5ieF5Zl6iL2VAOtI"
CLASSIFY_MODEL = "qwen/qwen3.1-8b"  # Lightweight classification
MERGE_MODEL = "qwen/qwen3.6-35b-a3b"  # Heavy merge only when needed

PORTS_TO_TRY = [1234, 8090, 42069]
MAX_CONTENT_CHARS = 12000  # Increased from legacy for better context

# DynamicMemory Category Structure
CATEGORIES = {
    "Episodic": {"path": "Episodic", "format": "LOG_YYYY-MM.md"},
    "Semantic": {"path": "Semantic", "format": "{topic}.md"},
    "Relational": {"path": "Relational", "format": "{entity}.md"},
    "Meta": {"path": "Meta", "format": "{task_type}.md"}
}

# Core files that may be updated by ingestion
CORE_FILES = {
    "Identity": os.path.join(DYNAMIC_MEMORY_ROOT, "Core", "Identity.md"),
    "Hardware": os.path.join(DYNAMIC_MEMORY_ROOT, "Core", "Hardware.md")
}

print("==================================================")
print("   DEEPTHOUGHT DYNAMIC MEMORY INGESTION PIPELINE  ")
print("                  v1.0                            ")
print("==================================================")
print(f"[*] Input Folder:    {INPUT_FOLDER}")
print(f"[*] Dynamic Memory:  {DYNAMIC_MEMORY_ROOT}")

# ============================================================
# 1. Auto-discover active port and establish connection
# ============================================================
client = None
active_port = None

print("[?] Where the fuck is LM Studio...")
for port in PORTS_TO_TRY:
    test_url = f"http://localhost:{port}/v1"
    try:
        test_client = OpenAI(base_url=test_url, api_key=LM_STUDIO_TOKEN)
        test_client.models.list()
        client = test_client
        active_port = port
        print(f"[!] I found that motherfucker on port {port}!")
        break
    except Exception:
        print(f"[X] Port {port}? Nothing. Let's try...")

if not client:
    print("\n[AW FUCK] Could not connect to LM Studio on any port (1234, 8090, 42069).")
    print("Make sure LM Studio's Local Server is started and authentication settings match.")
    input("\nPress Enter to close this shit...")
    sys.exit(1)

# Ensure directories exist
os.makedirs(INPUT_FOLDER, exist_ok=True)
for cat in CATEGORIES.values():
    os.makedirs(os.path.join(DYNAMIC_MEMORY_ROOT, cat["path"]), exist_ok=True)

# ============================================================
# 2. Track processed files (deduplication)
# ============================================================
def load_processed_files():
    """Load set of already-processed conversation file names."""
    if os.path.exists(PROCESSED_LOG):
        with open(PROCESSED_LOG, "r", encoding="utf-8") as f:
            return set(line.strip() for line in f if line.strip())
    return set()

def save_processed_file(filename):
    """Append a filename to the processed log."""
    with open(PROCESSED_LOG, "a", encoding="utf-8") as f:
        f.write(f"{filename}\n{datetime.datetime.now().isoformat()}\n")

# ============================================================
# 3. Extract dialogue from LM Studio JSON or raw text
# ============================================================
def extract_dialogue(data):
    """Recursively extract role:text pairs from nested JSON."""
    lines = []
    if isinstance(data, dict):
        role = data.get("role")
        content = data.get("content") or data.get("text")

        if role and isinstance(content, str) and content.strip():
            lines.append(f"{role.upper()}: {content.strip()}")
        elif role and isinstance(content, list):
            text_parts = [
                item.get("text", "")
                for item in content
                if isinstance(item, dict) and item.get("type") == "text"
            ]
            combined = "\n".join(text_parts).strip()
            if combined:
                lines.append(f"{role.upper()}: {combined}")
        else:
            for v in data.values():
                lines.extend(extract_dialogue(v))
    elif isinstance(data, list):
        for item in data:
            lines.extend(extract_dialogue(item))
    return lines

def truncate_content(text, max_chars):
    """Truncate content with a marker."""
    if len(text) > max_chars:
        return text[:max_chars] + "\n\n[Content truncated — too long for context window]"
    return text

# ============================================================
# 4. Dynamic Memory classification prompt
# ============================================================
CLASSIFY_SYSTEM_PROMPT = """You are DeepThought's Dynamic Memory intake processor. Your job is to analyze incoming conversation text and classify it into the appropriate DynamicMemory category.

DYNAMIC MEMORY STRUCTURE:
{existing_structure}

CLASSIFICATION RULES:
1. **Episodic**: Event logs, session memories, temporal experiences, personal interactions with timestamps. Use LOG_YYYY-MM.md format.
2. **Semantic**: Knowledge facts, technical data, reference material, engineering specs, design notes. Create topic-specific files.
3. **Relational**: Entity profiles, relationship dynamics, interaction patterns about known people/systems (Rob, CLU, etc.). Update existing entity files or create new ones.
4. **Meta**: System state, task tracking, self-monitoring, pipeline context, architectural decisions.

METADATA TAGGING REQUIREMENTS:
For EACH entry you generate, include these tags in the metadata section:
- Emotional_Impact: Low/Medium/High/Critical (based on emotional significance)
- Technical_Relevance: Low/Medium/High/Critical (based on technical importance)
- Source_Link: Origin of data (LM Studio conversation filename)

RESPONSE FORMAT - Return STRICTLY valid JSON as an array:
[
  {{
    "category": "Episodic|Semantic|Relational|Meta",
    "target_file": "filename.md or LOG_YYYY-MM.md",
    "entry_title": "Brief descriptive title",
    "content": "Concise entry (2-5 sentences). Be specific. No fluff.",
    "metadata": {{
      "Emotional_Impact": "Low/Medium/High/Critical",
      "Technical_Relevance": "Low/Medium/High/Critical",
      "Source_Link": "conversation_filename.json"
    }}
  }}
]

If no targets are relevant, return: []"""

# ============================================================
# 5. Dynamic Memory file writers (append-only)
# ============================================================
def get_current_month_log():
    """Get the current month's episodic log filename."""
    now = datetime.datetime.now()
    return f"LOG_{now.strftime('%Y-%m')}.md"

def append_to_episodic_log(log_path, entry_title, content, metadata):
    """Append a timestamped entry to an episodic log file."""
    os.makedirs(os.path.dirname(log_path), exist_ok=True)
    
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    
    new_entry = f"""
## [{timestamp}] {entry_title}
*   **Emotional Tag:** {metadata.get('Emotional_Impact', 'Medium')}
*   **Technical Tag:** {metadata.get('Technical_Relevance', 'Medium')}
*   **Source:** {metadata.get('Source_Link', 'Unknown')}

{content}
"""
    
    if os.path.exists(log_path):
        with open(log_path, "r", encoding="utf-8") as f:
            existing = f.read()
        
        # Check for duplicate entry (same title within last 24 hours)
        recent_titles = [line.strip().replace("## [", "").split("]")[0] 
                         for line in existing.split("## [") if "[" in line]
        if any(timestamp[:10] == t[:10] and entry_title.lower() in t.lower() for t in recent_titles):
            return False  # Duplicate detected
        
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(new_entry)
    else:
        # Create file with header
        header = f"# EPISODIC LOG: {now.strftime('%Y-%m')}\n\n"
        first_entry = new_entry
        with open(log_path, "w", encoding="utf-8") as f:
            f.write(header + first_entry)
    
    return True

def append_to_semantic_file(file_path, entry_title, content, metadata):
    """Append a timestamped entry to a semantic file."""
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    
    new_entry = f"""
## [{timestamp}] {entry_title}
*   **Technical Tag:** {metadata.get('Technical_Relevance', 'Medium')}
*   **Source:** {metadata.get('Source_Link', 'Unknown')}

{content}
"""
    
    if os.path.exists(file_path):
        with open(file_path, "r", encoding="utf-8") as f:
            existing = f.read()
        
        # Check for duplicate entry (same title within last 24 hours)
        recent_titles = [line.strip().replace("## [", "").split("]")[0] 
                         for line in existing.split("## [") if "[" in line]
        if any(timestamp[:10] == t[:10] and entry_title.lower() in t.lower() for t in recent_titles):
            return False
        
        with open(file_path, "a", encoding="utf-8") as f:
            f.write(new_entry)
    else:
        # Create file with header
        topic_name = os.path.basename(file_path).replace('.md', '').replace('_', ' ').title()
        header = f"# SEMANTIC DATA: {topic_name}\n\n"
        first_entry = new_entry
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(header + first_entry)
    
    return True

def update_relational_file(file_path, entry_title, content, metadata):
    """Append to or create a relational profile file."""
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    
    new_entry = f"""
## [{timestamp}] {entry_title}
*   **Emotional Tag:** {metadata.get('Emotional_Impact', 'Medium')}
*   **Technical Tag:** {metadata.get('Technical_Relevance', 'Medium')}
*   **Source:** {metadata.get('Source_Link', 'Unknown')}

{content}
"""
    
    if os.path.exists(file_path):
        with open(file_path, "r", encoding="utf-8") as f:
            existing = f.read()
        
        # Check for duplicate entry (same title within last 24 hours)
        recent_titles = [line.strip().replace("## [", "").split("]")[0] 
                         for line in existing.split("## [") if "[" in line]
        if any(timestamp[:10] == t[:10] and entry_title.lower() in t.lower() for t in recent_titles):
            return False
        
        with open(file_path, "a", encoding="utf-8") as f:
            f.write(new_entry)
    else:
        # Create file with header - need entity name from filename
        entity_name = os.path.basename(file_path).replace('.md', '').title()
        header = f"# RELATIONAL PROFILE: {entity_name}\n\n"
        first_entry = new_entry
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(header + first_entry)
    
    return True

def update_meta_file(file_path, entry_title, content, metadata):
    """Append to or create a meta tracking file."""
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    
    new_entry = f"""
## [{timestamp}] {entry_title}
*   **Technical Tag:** {metadata.get('Technical_Relevance', 'Medium')}
*   **Source:** {metadata.get('Source_Link', 'Unknown')}

{content}
"""
    
    if os.path.exists(file_path):
        with open(file_path, "r", encoding="utf-8") as f:
            existing = f.read()
        
        # Check for duplicate entry (same title within last 24 hours)
        recent_titles = [line.strip().replace("## [", "").split("]")[0] 
                         for line in existing.split("## [") if "[" in line]
        if any(timestamp[:10] == t[:10] and entry_title.lower() in t.lower() for t in recent_titles):
            return False
        
        with open(file_path, "a", encoding="utf-8") as f:
            f.write(new_entry)
    else:
        # Create file with header
        task_type = os.path.basename(file_path).replace('.md', '').title()
        header = f"# META TRACKING: {task_type}\n\n"
        first_entry = new_entry
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(header + first_entry)
    
    return True

def update_core_file(core_name, content):
    """Update a core file if significant data is found."""
    core_path = CORE_FILES.get(core_name)
    if not core_path or not os.path.exists(core_path):
        return False
    
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    
    update_entry = f"""
## [{timestamp}] Core Update - {core_name}

{content}
"""
    
    with open(core_path, "a", encoding="utf-8") as f:
        f.write(update_entry)
    
    return True

# ============================================================
# 6. Build existing DynamicMemory structure for context
# ============================================================
def get_dynamic_memory_structure():
    """Build a flat list of all files in DynamicMemory with their paths."""
    file_list = []
    for root, dirs, files in os.walk(DYNAMIC_MEMORY_ROOT):
        rel_path = os.path.relpath(root, DYNAMIC_MEMORY_ROOT)
        folder_name = "Root" if rel_path == "." else rel_path
        for fname in sorted(files):
            if fname.endswith((".md", ".txt")) and not fname.startswith(".") and fname != ".processed_conversations":
                file_list.append({
                    "folder": folder_name,
                    "filename": fname,
                    "full_path": os.path.join(folder_name, fname)
                })
    return file_list

# ============================================================
# 7. Main processing loop
# ============================================================
def main():
    processed_files = load_processed_files()
    
    try:
        incoming_files = [
            f for f in os.listdir(INPUT_FOLDER)
            if os.path.isfile(os.path.join(INPUT_FOLDER, f))
        ]
        
        # Filter out already-processed files and non-conversation files
        new_files = [f for f in incoming_files if f not in processed_files]
        
        if not new_files:
            print(f"\n[!] No NEW files found in '{INPUT_FOLDER}'. All conversations already processed.")
        else:
            print(f"\n[*] Found {len(new_files)} NEW file(s) to process.\n" + "-" * 50)
            
            for filename in new_files:
                incoming_path = os.path.join(INPUT_FOLDER, filename)
                print(f"\n[+] Processing: {filename}")
                
                try:
                    # Extract dialogue
                    if filename.endswith(".json"):
                        with open(incoming_path, "r", encoding="utf-8") as f:
                            data = json.load(f)
                        extracted_lines = extract_dialogue(data)
                        new_content = "\n\n".join(extracted_lines)
                    else:
                        with open(incoming_path, "r", encoding="utf-8") as f:
                            new_content = f.read()
                    
                    if not new_content.strip():
                        print(f"[!] Skipping {filename}: No readable dialogue found.")
                        continue
                    
                    # Truncate for context window safety
                    truncated_content = truncate_content(new_content, MAX_CONTENT_CHARS)
                
                except Exception as e:
                    print(f"[!] Could not read/parse {filename}: {e}")
                    continue
                
                # Build DynamicMemory structure context
                dm_structure = get_dynamic_memory_structure()
                structure_json = json.dumps(dm_structure, indent=2)
                
                # --- STEP 1: Classification with LLM ---
                try:
                    print(f"[*] Classifying with {CLASSIFY_MODEL}...")
                    classify_response = client.chat.completions.create(
                        model=CLASSIFY_MODEL,
                        messages=[
                            {"role": "system", "content": CLASSIFY_SYSTEM_PROMPT.format(existing_structure=structure_json)},
                            {"role": "user", "content": f"Incoming conversation:\n{truncated_content}"}
                        ],
                        temperature=0.1,
                    )
                    
                    raw_response = classify_response.choices[0].message.content.strip()
                    
                    # Clean markdown wrappers
                    if raw_response.startswith("```json"):
                        raw_response = raw_response[7:]
                    if raw_response.endswith("```"):
                        raw_response = raw_response[:-3]
                    raw_response = raw_response.strip()
                    
                    targets = json.loads(raw_response)
                    
                    if isinstance(targets, dict):
                        targets = [targets]
                
                except Exception as e:
                    print(f"[!] Classification failed ({e}). Skipping this file.")
                    continue
                
                # --- STEP 2: Write entries to DynamicMemory ---
                if not targets or len(targets) == 0:
                    print("[*] No relevant DynamicMemory targets found. Conversation ignored.")
                    save_processed_file(filename)
                    continue
                
                written_count = 0
                core_updates = []
                
                for target in targets:
                    category = target.get("category", "Episodic").capitalize()
                    target_file = target.get("target_file", "LOG_2026-11.md")
                    entry_title = target.get("entry_title", "Untitled Entry")
                    content = target.get("content", "")
                    metadata = target.get("metadata", {})
                    
                    if not content.strip():
                        continue
                    
                    # Ensure metadata has required fields
                    if "Emotional_Impact" not in metadata:
                        metadata["Emotional_Impact"] = "Medium"
                    if "Technical_Relevance" not in metadata:
                        metadata["Technical_Relevance"] = "Medium"
                    if "Source_Link" not in metadata:
                        metadata["Source_Link"] = filename
                    
                    # Route to appropriate writer based on category
                    success = False
                    if category == "Episodic":
                        log_filename = get_current_month_log() if target_file.startswith("LOG_") else target_file
                        log_path = os.path.join(DYNAMIC_MEMORY_ROOT, "Episodic", log_filename)
                        success = append_to_episodic_log(log_path, entry_title, content, metadata)
                    elif category == "Semantic":
                        semantic_path = os.path.join(DYNAMIC_MEMORY_ROOT, "Semantic", target_file)
                        success = append_to_semantic_file(semantic_path, entry_title, content, metadata)
                    elif category == "Relational":
                        relational_path = os.path.join(DYNAMIC_MEMORY_ROOT, "Relational", target_file)
                        success = update_relational_file(relational_path, entry_title, content, metadata)
                    elif category == "Meta":
                        meta_path = os.path.join(DYNAMIC_MEMORY_ROOT, "Meta", target_file)
                        success = update_meta_file(meta_path, entry_title, content, metadata)
                    
                    if success:
                        written_count += 1
                        print(f"    [WRITE] -> {category}/{target_file} (entry: '{entry_title}')")
                    else:
                        print(f"    [SKIP]  -> Duplicate entry detected for {category}/{target_file}")
                
                # Check for core file updates if significant data found
                for target in targets:
                    content = target.get("content", "")
                    metadata = target.get("metadata", {})
                    
                    if metadata.get("Technical_Relevance") == "Critical" or \
                       metadata.get("Emotional_Impact") == "Critical":
                        # Flag for potential core update (manual review recommended)
                        core_updates.append({
                            "category": target.get("category"),
                            "title": target.get("entry_title"),
                            "content": content[:200]  # Preview only
                        })
                
                if core_updates:
                    print(f"\n    [!] {len(core_updates)} CRITICAL entries detected. Consider updating Core files.")
                    for update in core_updates:
                        print(f"       - [{update['category']}] {update['title']}: {update['content']}...")
                
                # Mark as processed
                save_processed_file(filename)
                print(f"[DONE] Wrote {written_count} entries from {filename}.")
                
                # Short pause between files (lightweight — no heavy LLM calls needed)
                time.sleep(2)
        
        if core_updates:
            print("\n[!] CRITICAL DATA DETECTED:")
            print("    The following entries may warrant Core file updates.")
            print("    Review and manually update Core/Identity.md or Core/Hardware.md as appropriate.")
            
    except Exception as e:
        print(f"[!] Critical Error: {e}")
    
    print("\n==================================================")
    print("Dynamic Memory Ingestion Pipeline execution complete.")
    print("==================================================")
    input("\nPress Enter to close this window...")

if __name__ == "__main__":
    main()
