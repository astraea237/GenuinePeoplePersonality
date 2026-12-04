# clu_admin_proxy_test.py - Administrative Proxy & Filesystem Verification Test
# Target: CLU (10.0.0.27) via Bionic Relay (:8090) -> MCP Stack

import socket
import json
from datetime import datetime

TARGET_IP   = "10.0.0.27"
RELAY_PORT  = 8090
TEST_COMMANDS = [
    "Get-Date -Format 'yyyy-MM-dd HH:mm:ss'",      # Verify time sync
    "whoami",                                        # Verify user context (Rob?)
    "Test-Path '\\\\CLU\\Public\\Documents'"         # Verify mapped drive access
]

def send_mcp_command(cmd):
    """Send a command to CLU's system-shell MCP server via Bionic Relay."""
    
    # Construct the MCP payload for 'system-shell' execution
    mcp_payload = {
        "jsonrpc": "2.0",
        "method": "tools/call",  # Standard MCP method for tool invocation
        "params": {
            "name": "execute_command",  # Assuming standard shell server name
            "arguments": {"command": cmd, "shell": "powershell"}
        },
        "id": datetime.now().timestamp()
    }

    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect((TARGET_IP, RELAY_PORT))
        
        # Send payload via Bionic protocol (JSON over TCP/HTTP wrapper)
        json_str = json.dumps(mcp_payload).encode('utf-8')
        sock.sendall(json_str)
        
        print(f"[{datetime.now()}][OUTBOUND] Sent to CLU system-shell: '{cmd}'")

    except Exception as e:
        print(f"[ERROR] Failed to send command via Bionic Relay: {e}")
    finally:
        if 'sock' in locals(): sock.close()

def verify_filesystem_paths():
    """Verify that CLU's MCP filesystem server can access mapped drives."""
    
    # Paths from mcp-config-CLU.json
    test_paths = [
        "C:\\Users\\Rob\\.lmstudio",      # Local LMStudio dir
        "D:\\Main Drive",                 # Mechanical HDD (via mapping?)
        "G:\\CLU"                         # Reserve Drive (Mapped)
    ]

    print("\n[DEEPTHUGHT] Verifying CLU Filesystem Paths...")
    
    for path in test_paths:
        send_mcp_command(f"Test-Path '{path}'")  # Will check via PowerShell
    
    print("[DEEPTHUGHT] Path verification commands sent. Awaiting results.")

if __name__ == "__main__":
    print("=== CLU Administrative Proxy Test ===\n")
    
    # Run test commands sequentially
    for cmd in TEST_COMMANDS:
        send_mcp_command(cmd)
        
    verify_filesystem_paths()
    
    print("\n[DEEPTHUGHT] Test suite complete. Check CLU's MCP logs or Bionic response stream.")
