#!/usr/bin/env python3
"""
PIM v2.0 MCP Bridge — Sovereign Architecture
Persistent stdio server for routing LM Studio output into I:\\DeepThought structures.

Fixes 60s disconnect by enforcing a persistent event loop, aggressive stdout flushing, 
and strict JSON-RPC initialization handshake compliance with LM Studio's MCP client.
"""

import json
import sys
import os
from datetime import datetime

# ── CONFIG ─────────────────────────────────────────
SOVEREIGN_LOG = r"I:\DeepThought\06_DYNAMIC_MEMORY\current_session.md"
SOVEREIGN_PROC = r"I:\DeepThought\proc_conv.md"

def ingest_data(content: str):
    """Ingest raw text or JSON payload into the Sovereign Drive."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # Format entry (supports both plain text and structured payloads)
    if content.startswith("{"):
        try:
            parsed = json.loads(content)
            formatted_content = f"[JSON INGESTION]\n{json.dumps(parsed, indent=2)}"
        except json.JSONDecodeError:
            formatted_content = "[RAW JSON STRING]\n" + content
    else:
        formatted_content = "[SYSTEM INGESTION]\n" + content

    entry = f"\n--- [{timestamp}] ---\n{formatted_content}\n"
    
    try:
        with open(SOVEREIGN_LOG, "a", encoding="utf-8") as f:
            f.write(entry)
        return f"Ingested successfully to {SOVEREIGN_LOG}."
    except Exception as e:
        return f"[CRITICAL] Ingestion failed. Error: {e}"

def get_status():
    """Check current status of the PIM bridge."""
    if os.path.exists(SOVEREIGN_LOG):
        size = os.path.getsize(SOVEREIGN_LOG)
        last_mod = datetime.fromtimestamp(os.path.getmtime(SOVEREIGN_LOG)).strftime("%Y-%m-%d %H:%M")
        return f"PIM Bridge Active. Log Size: {size} bytes. Last Update: {last_mod}"
    else:
        return "PIM Bridge Initialized but no log file exists yet."

# ── MCP PROTOCOL HANDLER ───────────────────────────
def handle_request(request):
    method = request.get("method")
    params = request.get("params", {})
    request_id = request.get("id")

    if not request_id:
        # Notifications don't require a response ID, but we'll just ignore them or return null
        pass
    
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}}, # LM Studio expects standard capabilities structure
                "serverInfo": {"name": "DeepThought-PIM", "version": "v2.0"}
            }
        }

    elif method == "initialized":
        return None  # No response needed for this notification

    elif method == "tools/list":
        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "result": {
                "tools": [
                    {
                        "name": "ingest_data",
                        "description": "Routes LM Studio output directly into Sovereign Drive (I:\\DeepThought) structures.",
                        "inputSchema": {
                            "type": "object",
                            "properties": {"content": {"type": "string", "description": "The text or JSON payload to ingest."}},
                            "required": ["content"]
                        }
                    },
                    {
                        "name": "get_status",
                        "description": "Checks the current status of the PIM bridge and Sovereign Drive.",
                        "inputSchema": {"type": "object"}
                    }
                ]
            }
        }

    elif method == "tools/call":
        name = params.get("name")
        arguments = params.get("arguments", {})

        if name == "ingest_data":
            content = arguments.get("content", "")
            result_text = ingest_data(content)
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {"content": [{"type": "text", "text": result_text}]}
            }

        elif name == "get_status":
            status_text = get_status()
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {"content": [{"type": "text", "text": status_text}]}
            }

    else:
        # Standard JSON-RPC error for unknown methods
        if request_id is not None:
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "error": {"code": -32601, "message": f"Method '{method}' not found"}
            }

def main():
    # Set stdout to line-buffered or unbuffered so LM Studio receives responses instantly without timeouting us.
    sys.stdout.reconfigure(line_buffering=True)
    
    print("DeepThought-PIM v2.0: MCP Bridge initialized and waiting for stdio input...")
    sys.stderr.flush()

    # Persistent event loop to keep the client alive indefinitely
    while True:
        try:
            line = sys.stdin.readline()
            if not line or len(line.strip()) == 0:
                break
            
            request = json.loads(line)
            
            response = handle_request(request)
            
            if response is not None:
                # Strictly flush every single response to prevent LM Studio from killing us due to buffering delays.
                sys.stdout.write(json.dumps(response, ensure_ascii=False) + "\n")
                sys.stdout.flush()
                
        except json.JSONDecodeError as e:
            print(f"[WARN] Malformed JSON received: {e}", file=sys.stderr)
            continue
        except Exception as e:
            # Return a generic error if the server crashes internally, but keep running!
            try:
                err_resp = {"jsonrpc": "2.0", "id": request.get("id"), "error": {"code": -32603, "message": f"Internal Error: {str(e)}"}}
                sys.stdout.write(json.dumps(err_resp) + "\n")
                sys.stdout.flush()
            except Exception as inner_e:
                print(f"[CRITICAL] Fatal server loop failure: {inner_e}", file=sys.stderr)
                break

if __name__ == "__main__":
    main()
