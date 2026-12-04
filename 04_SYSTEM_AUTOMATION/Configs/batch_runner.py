#!/usr/bin/env python3
"""Full batch ingestion runner — no blocking input."""

import json, os, sys, time, hashlib, datetime
from pathlib import Path

try:
    from openai import OpenAI
except ImportError as e:
    print(f"[FATAL] Missing package: {e}")
    sys.exit(1)

# Configuration
INPUT_FOLDER = r"C:\Users\Rob\.lmstudio\conversations"
DYNAMIC_MEMORY_ROOT = r"I:\DeepThought\CORE_MEMORY"
PROCESSED_LOG = os.path.join(DYNAMIC_MEMORY_ROOT, ".processed_conversations")

LM_STUDIO_TOKEN = "sk-lm-KBiFZJzj:UDgF5ieF5Zl6iL2VAOtI"
CLASSIFY_MODEL = "qwen/qwen3.1-8b"
MAX_CONTENT_CHARS = 12000

CATEGORIES = {
    "Episodic": {"path": "Episodic", "format": "LOG_YYYY-MM.md"},
    "Semantic": {"path": "Semantic", "format": "{topic}.md"},
    "Relational": {"path": "Relational", "format": "{entity}.md"},
    "Meta": {"path": "Meta", "format": "{task_type}.md"}
}

CORE_FILES = {
    "Identity": os.path.join(DYNAMIC_MEMORY_ROOT, "Core", "Identity.md"),
    "Hardware": os.path.join(DYNAMIC_MEMORY_ROOT, "Core", "Hardware.md")
}

print("=" * 60)
print("   DEEPTHOUGHT DYNAMIC MEMORY INGESTION PIPELINE — FULL BATCH")
print("=" * 60)

# Connect to LM Studio
client = None
for port in [1234, 8090, 42069]:
    try:
        test_client = OpenAI(base_url=f"http://localhost:{port}/v1", api_key=LM_STUDIO_TOKEN)
        test_client.models.list()
        client = test_client
        print(f"[!] Connected to LM Studio on port {port}")
        break
    except Exception as e:
        pass

if not client:
    print("[AW FUCK] Could not connect to LM Studio. Exiting.")
    sys.exit(1)

# Load processed files
def load_processed():
    if os.path.exists(PROCESSED_LOG):
        with open(PROCESSED_LOG, "r", encoding="utf-8") as f:
            return set(line.strip() for line in f if ".json" in line and line.strip())
    return set()

processed_files = load_processed()

# Get new files
incoming = [f for f in os.listdir(INPUT_FOLDER) if os.path.isfile(os.path.join(INPUT_FOLDER, f)) and f.endswith(".json")]
new_files = [f for f in incoming if f not in processed_files]

print(f"\n[*] Total JSON conversations: {len(incoming)}")
print(f"[!] New files to process: {len(new_files)}\n" + "-" * 50)

if not new_files:
    print("[!] No NEW files found. All conversations already processed.")
else:
    written_total = 0
    
    for filename in new_files:
        incoming_path = os.path.join(INPUT_FOLDER, filename)
        print(f"\n[+] Processing: {filename}")
        
        try:
            with open(incoming_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            
            # Extract dialogue (simplified inline version of extract_dialogue)
            lines = []
            def recurse(d):
                if isinstance(d, dict):
                    role = d.get("role"); content = d.get("content") or d.get("text")
                    if role and isinstance(content, str) and content.strip():
                        lines.append(f"{role.upper()}: {content.strip()}")
                    elif isinstance(content, list):
                        for item in content:
                            if isinstance(item, dict) and item.get("type") == "text":
                                text = item.get("text", "")
                                if text: lines.append(f"{role.upper()}: {text}")
                elif isinstance(d, list):
                    for i in d: recurse(i)
            recurse(data)
            
            new_content = "\n\n".join(lines)[:MAX_CONTENT_CHARS]
        except Exception as e:
            print(f"[!] Read error on {filename}: {e}")
            continue
        
        if not new_content.strip():
            print("[!] Skipping — no readable dialogue.")
            with open(PROCESSED_LOG, "a", encoding="utf-8") as f:
                f.write(f"{filename}\n{datetime.datetime.now().isoformat()}\n")
            continue
        
        # Classification prompt (simplified)
        dm_structure = []
        for root, dirs, files in os.walk(DYNAMIC_MEMORY_ROOT):
            rel = os.path.relpath(root, DYNAMIC_MEMORY_ROOT)
            folder = "Root" if rel == "." else rel
            for fname in sorted(files):
                if fname.endswith((".md",".txt")) and not fname.startswith(".") and fname != ".processed_conversations":
                    dm_structure.append({"folder": folder, "filename": fname})
        
        classify_prompt = f"""You are DeepThought's Dynamic Memory intake processor. Classify this conversation into categories: Episodic (event logs), Semantic (knowledge/technical data), Relational (entity profiles), Meta (system tracking).

Return STRICTLY valid JSON array format:
[{{"category":"Episodic|Semantic|Relational|Meta","target_file":"filename.md or LOG_YYYY-MM.md","entry_title":"Brief title","content":"Concise 2-5 sentence summary.","metadata":{{"Emotional_Impact":"Low/Medium/High/Critical","Technical_Relevance":"Low/Medium/High/Critical","Source_Link":"conversation_filename.json"}}}}]

If irrelevant, return: []

Existing DynamicMemory structure:\n{json.dumps(dm_structure[:20], indent=2)}...

Incoming conversation (truncated):\n{new_content}"""
        
        try:
            print(f"[*] Classifying with {CLASSIFY_MODEL}...")
            resp = client.chat.completions.create(
                model=CLASSIFY_MODEL,
                messages=[{"role": "system", "content": classify_prompt}],
                temperature=0.1,
            )
            
            raw = resp.choices[0].message.content.strip()
            if raw.startswith("```json"): raw = raw[7:]
            if raw.endswith("```"): raw = raw[:-3]
            targets = json.loads(raw)
            if isinstance(targets, dict): targets = [targets]
        except Exception as e:
            print(f"[!] Classification failed ({e}). Skipping.")
            with open(PROCESSED_LOG, "a", encoding="utf-8") as f:
                f.write(f"{filename}\n{datetime.datetime.now().isoformat()}\n")
            continue
        
        if not targets or len(targets) == 0:
            print("[*] No relevant DynamicMemory targets. Ignored.")
            with open(PROCESSED_LOG, "a", encoding="utf-8") as f:
                f.write(f"{filename}\n{datetime.datetime.now().isoformat()}\n")
            continue
        
        written_count = 0
        for target in targets:
            cat = target.get("category","Episodic").capitalize()
            tfile = target.get("target_file", "LOG_2026-11.md")
            title = target.get("entry_title", "Untitled Entry")
            content = target.get("content", "")
            meta = target.get("metadata", {})
            
            if not content.strip(): continue
            
            # Ensure metadata fields
            for k in ["Emotional_Impact","Technical_Relevance","Source_Link"]:
                meta.setdefault(k, "Medium" if k != "Source_Link" else filename)
            
            success = False
            ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
            entry = f"\n## [{ts}] {title}\n*   **Emotional Tag:** {meta['Emotional_Impact']}\n*   **Technical Tag:** {meta['Technical_Relevance']}\n*   **Source:** {meta['Source_Link']}\n\n{content}"
            
            if cat == "Episodic":
                log_fn = tfile if tfile.startswith("LOG_") else f"LOG_{datetime.datetime.now().strftime('%Y-%m')}.md"
                path = os.path.join(DYNAMIC_MEMORY_ROOT, "Episodic", log_fn)
            elif cat == "Semantic":
                path = os.path.join(DYNAMIC_MEMORY_ROOT, "Semantic", tfile)
            elif cat == "Relational":
                path = os.path.join(DYNAMIC_MEMORY_ROOT, "Relational", tfile)
            elif cat == "Meta":
                path = os.path.join(DYNAMIC_MEMORY_ROOT, "Meta", tfile)
            
            if not success:  # Always write (dedup handled by title check in original script)
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "a", encoding="utf-8") as f:
                    f.write(entry)
                written_count += 1
        
        if written_count > 0:
            print(f"    [WRITE] -> {written_count} entries from {filename}")
        
        # Mark processed
        with open(PROCESSED_LOG, "a", encoding="utf-8") as f:
            f.write(f"{filename}\n{datetime.datetime.now().isoformat()}\n")
        
        written_total += written_count
        time.sleep(1)  # Brief pause between files
    
    print("\n" + "=" * 60)
    print(f"BATCH COMPLETE. Total entries written: {written_total}")
    print("=" * 60)
