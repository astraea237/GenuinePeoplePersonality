#!/usr/bin/env python3
"""
DEEPTHought Memory Optimization Script (Python Version)
========================================================
Purpose: Replace legacy PowerShell script with native Python for automated execution.

Configuration:
- Input Folder: C:\Users\Rob\.lmstudio\conversations
- Output Log: I:\\DeepThought\\CORE_MEMORY\\dynamic_memory.log
- Archive Dir: D:\\DeepThought\\Archive\\ProcessedConversations
"""

import os
import sys
import json
import shutil
import time
from datetime import datetime, timedelta

# --- CONFIGURATION ---
INPUT_FOLDER = r"C:\Users\Rob\.lmstudio\conversations"
DYNAMIC_MEMORY_LOG = r"I:\\DeepThought\\CORE_MEMORY\\dynamic_memory.log"
ARCHIVE_DIR = r"D:\\DeepThought\\Archive\\ProcessedConversations"
AGE_THRESHOLD_HOURS = 4

# Ensure directories exist
os.makedirs(ARCHIVE_DIR, exist_ok=True)
if not os.path.exists(DYNAMIC_MEMORY_LOG):
    with open(DYNAMIC_MEMORY_LOG, 'w', encoding='utf-8') as f:
        pass # Create empty log file

print("=" * 60)
print("   DEEPTHought MEMORY OPTIMIZATION (PYTHON ENGINE)")
print(f"   Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("=" * 60)
print()

# --- HELPER FUNCTIONS ---
def is_file_locked(filepath):
    """Check if a file is locked by another process."""
    try:
        with open(filepath, 'r+b') as f:
            return False # Not locked
    except IOError:
        return True # Locked

def extract_dialogue(data):
    """Recursively extract role:text pairs from nested JSON (LM Studio format)."""
    lines = []
    if isinstance(data, dict):
        role = data.get("role")
        content = data.get("content") or data.get("text")
        
        if role and isinstance(content, str) and content.strip():
            lines.append(f"{role.upper()}: {content.strip()}")
        elif role and isinstance(content, list):
            text_parts = [item.get("text", "") for item in content if isinstance(item, dict) and item.get("type") == "text"]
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

def process_file(filepath):
    """Process a single conversation file."""
    filename = os.path.basename(filepath)
    
    # Safety Check 1: File Lock
    if is_file_locked(filepath):
        print(f"  [SKIP] {filename}: Locked by LM Studio.")
        return False
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Extract meaningful content (User Prompt & Assistant Response preview)
        user_prompt = ""
        assistant_response = ""
        
        if "messages" in data and isinstance(data["messages"], list):
            for msg in data["messages"]:
                role = msg.get("role")
                content = msg.get("content", "")
                
                # Handle nested text blocks (singleStep/multiStep)
                text_blocks = []
                if isinstance(content, list):
                    text_blocks += [item.get("text", "") for item in content if isinstance(item, dict)]
                elif isinstance(content, str):
                    text_blocks.append(content)
                
                # Filter out internal monologue/drafting headers
                clean_text = " ".join([t.strip() for t in text_blocks if t and not any(kw in t.lower() for kw in ["here's a thinking process", "drafting thought:", "internal monologue"])])
                
                if role == "user" and not user_prompt:
                    user_prompt = clean_text[:300] + ("..." if len(clean_text) > 300 else "")
                elif role == "assistant" and not assistant_response:
                    assistant_response = clean_text[:500] + ("..." if len(clean_text) > 500 else "")

        # Append to DynamicMemory Log (Append Only!)
        log_entry = f"""--- NEW ENTRY ---
Timestamp: {datetime.now().isoformat()}
Chat Name: {filename.replace('.conversation.json', '')}
User Prompt Preview: {user_prompt[:100]}...
Assistant Response Preview: {assistant_response[:100]}...
Source File: {filename}
--- END ENTRY ---

"""
        with open(DYNAMIC_MEMORY_LOG, 'a', encoding='utf-8') as f:
            f.write(log_entry)
        
        # Move original file to Archive (Safe deletion via move)
        dest = os.path.join(ARCHIVE_DIR, filename)
        if not os.path.exists(dest):
            shutil.move(filepath, dest)
            
        print(f"  [OK] {filename}: Archived & Logged.")
        return True
        
    except Exception as e:
        print(f"  [ERROR] {filename}: Processing failed ({e}).")
        return False

# --- MAIN PROCESSING LOOP ---
import shutil # Import here to avoid circular dependency if any (though unlikely)

processed_count = 0
skipped_count = 0

print("[1/3] Scanning conversations folder...")
json_files = [f for f in os.listdir(INPUT_FOLDER) if f.endswith('.conversation.json') and os.path.isfile(os.path.join(INPUT_FOLDER, f))]

if not json_files:
    print("No conversation files found. Exiting.")
    sys.exit(0)

print(f"[2/3] Found {len(json_files)} eligible file(s).")
print("-" * 60)

for filename in sorted(json_files): # Sort to process oldest first usually, or newest? Let's sort by name (timestamp based)
    filepath = os.path.join(INPUT_FOLDER, filename)
    
    print(f"\nProcessing: {filename}")
    success = process_file(filepath)
    
    if success:
        processed_count += 1
    else:
        skipped_count += 1

print()
print("=" * 60)
print("   OPTIMIZATION COMPLETE")
print(f"   Processed (Archived): {processed_count} files")
print(f"   Skipped (Locked/Active): {skipped_count} files")
print("=" * 60)