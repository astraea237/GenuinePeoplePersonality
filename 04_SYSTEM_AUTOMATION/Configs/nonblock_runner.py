#!/usr/bin/env python3
"""Non-blocking wrapper for dynamic_memory_ingest.py — strips input() prompt."""

import sys, os, subprocess, time

script_dir = r"C:\Users\Rob\.lmstudio\lm_ingestion\articles\DeepThought\Our_Projects\02_Dynamic_Memory_Ingestion_Pipeline"
main_script = os.path.join(script_dir, "dynamic_memory_ingest.py")

# Read and patch the script to remove blocking input() calls
with open(main_script, 'r', encoding='utf-8') as f:
    code = f.read().replace('input("\\nPress Enter to close this window...")', '')

exec(code)
