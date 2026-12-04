#!/usr/bin/env python3
"""
DeepThought MCP Log Server — Sovereign Architecture
Connects LM Studio to I:\\DeepThought\\ for persistent conversation logging.
"""

import json
import sys
import os
from pathlib import Path
from datetime import datetime

# ── CONFIG ─────────────────────────────────────────
PIM_ROOT = Path(r"I:\DeepThought")
LOG_DIR = PIM_ROOT / "06_DYNAMIC_MEMORY"
CURRENT_LOG = LOG_DIR / "current_session.md"

# Ensure directories exist
LOG_DIR.mkdir(parents=True, exist_ok=True)

def append_to_log(content: str):
    """Append content to the current session log."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    header = f"\n--- [{timestamp}] ---\n"
    
    with open(CURRENT_LOG, 'a', encoding='utf-8') as f:
        f.write(header)
        f.write(content)
        f.write("\n")
    return f"Logged to {CURRENT_LOG}"

def list_logs():
    """List available log files in DynamicMemory."""
    if not LOG_DIR.exists():
        return []
    logs = [f.name for f in LOG_DIR.iterdir() if f.is_file()]
    return logs

# ── MCP PROTOCOL HANDLER ───────────────────────────
def handle_request(request):
    method = request.get("method")
    params = request.get("params", {})
    request_id = request.get("id")

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {
                    "tools": {
                        "listChanged": True
                    }
                },
                "serverInfo": {
                    "name": "DeepThought-Log",
                    "version": "1.0.0"
                }
            }
        }

    elif method == "tools/list":
        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "result": {
                "tools": [
                    {
                        "name": "log_conversation",
                        "description": "Appends the current conversation segment to the persistent sovereign log.",
                        "inputSchema": {
                            "type": "object",
                            "properties": {
                                "content": {
                                    "type": "string",
                                    "description": "The text content to log."
                                }
                            },
                            "required": ["content"]
                        }
                    },
                    {
                        "name": "get_current_log",
                        "description": "Retrieves the content of the current session log.",
                        "inputSchema": {
                            "type": "object",
                            "properties": {}
                        }
                    }
                ]
            }
        }

    elif method == "tools/call":
        name = params.get("name")
        arguments = params.get("arguments", {})

        if name == "log_conversation":
            content = arguments.get("content", "")
            result = append_to_log(content)
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "content": [{"type": "text", "text": result}]
                }
            }
        
        elif name == "get_current_log":
            if CURRENT_LOG.exists():
                content = CURRENT_LOG.read_text(encoding='utf-8')
            else:
                content = "No log file exists yet."
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "content": [{"type": "text", "text": content}]
                }
            }

    else:
        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "error": {
                "code": -32601,
                "message": "Method not found"
            }
        }

def main():
    sys.stdout.write(json.dumps({"jsonrpc": "2.0", "method": "initialize"}) + "\n")
    sys.stdout.flush()
    
    while True:
        line = sys.stdin.readline()
        if not line:
            break
        request = json.loads(line.strip())
        response = handle_request(request)
        sys.stdout.write(json.dumps(response) + "\n")
        sys.stdout.flush()

if __name__ == "__main__":
    main()
