#!/usr/bin/env python3
"""Wrapper to run dynamic_memory_ingest.py without blocking input() prompt."""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Patch the module before import
with open('dynamic_memory_ingest.py', 'r') as f:
    code = f.read().replace('input("\\nPress Enter to close this window...")', '')

exec(code)
