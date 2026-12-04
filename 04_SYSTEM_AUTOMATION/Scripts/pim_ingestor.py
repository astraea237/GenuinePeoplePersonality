#!/usr/bin/env python3
"""
DeepThought PIM Ingestion MCP Server — Sovereign Architecture
Bridges LM Studio output directly into PIM structures on Sovereign Drive.
"""

import json
import sys
import os
from pathlib import Path
from datetime import datetime

# ── CONFIG (SOVEREIGN DRIVE PRIMARY) ────────────────
PIM_ROOT = Path(r"I:\DeepThought")
RELATIONAL_DATA_DIR = PIM_ROOT / "Relational_Data"
SEMANTIC_DATA_DIR = PIM_ROOT / "02_KNOWLEDGE_BASE"
PROCESSED_LOG = PIM_ROOT / ".processed_conversations"

# Ensure directories exist
RELATIONAL_DATA_DIR.mkdir(parents=True, exist_ok=True)
SEMANTIC_DATA_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_LOG.mkdir(parents=True, exist_ok=True)

def ingest_data(source, content_type, payload):
    """Write incoming data to appropriate PIM structure."""
    timestamp = datetime.now().strftime("%Y-%m-%d_%H%M%S")
    
    if content_type == "RELATIONAL":
        target_dir = RELATIONAL_DATA_DIR
        filename = f"relational_{timestamp}.json"
    elif content_type == "SEMANTIC":
        target_dir = SEMANTIC_DATA_DIR
        filename = f"semantic_{timestamp}.json"
    else:
        # Default to Relational if type unknown
        target_dir = RELATIONAL_DATA_DIR
        filename = f"default_ingest_{timestamp}.json"

    filepath = target_dir / filename
    
    record = {
        "source": source,
        "type": content_type,
        "ingested_at": datetime.now().isoformat(),
        "payload": payload
    }
    
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(record, f, indent=2)
    
    return f"Data ingested to {filepath}"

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
                    "name": "DeepThought-PIM",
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
                        "name": "pim_ingest",
                        "description": "Ingests data into the DeepThought PIM structures. Use 'RELATIONAL' for acquaintance data, 'SEMANTIC' for knowledge base entries.",
                        "inputSchema": {
                            "type": "object",
                            "properties": {
                                "source": {
                                    "type": "string",
                                    "description": "Source of the data (e.g., 'user', 'lm_studio', 'system')."
                                },
                                "content_type": {
                                    "type": "string",
                                    "description": "Type of data: 'RELATIONAL' or 'SEMANTIC'."
                                },
                                "payload": {
                                    "type": "object",
                                    "description": "The data payload to ingest."
                                }
                            },
                            "required": ["source", "content_type", "payload"]
                        }
                    }
                ]
            }
        }

    elif method == "tools/call":
        name = params.get("name")
        arguments = params.get("arguments", {})

        if name == "pim_ingest":
            source = arguments.get("source", "unknown")
            content_type = arguments.get("content_type", "RELATIONAL")
            payload = arguments.get("payload", {})
            
            result = ingest_data(source, content_type, payload)
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "content": [{"type": "text", "text": result}]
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
