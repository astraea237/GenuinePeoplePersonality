#!/usr/bin/env python3
"""
MCP Boot Stager - Sovereign Drive Automation
Toggles heavy bandwidth-hogging MCP servers in LM Studio's mcp.json to prevent initialization timeouts.

Usage:
  python mcp_boot_stager.py --enable   # Re-enable winremote & openrouter for full bandwidth
  python mcp_boot_stager.py --disable  # Disable them (default) so PIM initializes fast on boot
"""
import sys
import json
import os

MCP_CONFIG_PATH = r"C:\Users\Rob\.lmstudio\mcp.json"

def toggle_servers(action):
    if not os.path.exists(MCP_CONFIG_PATH):
        print(f"[CRITICAL] MCP config not found at {MCP_CONFIG_PATH}")
        sys.exit(1)
    
    with open(MCP_CONFIG_PATH, 'r') as f:
        config = json.load(f)
    
    # Servers to manage during boot phase
    target_servers = ["winremote-DEP", "openrouter-consultant"]
    
    for server in target_servers:
        if server in config["servers"]:
            current_state = config["servers"][server].get("disabled", False)
            
            if action == "--enable":
                new_state = False  # Enable (not disabled)
            elif action == "--disable":
                new_state = True   # Disable for fast boot
            
            config["servers"][server]["disabled"] = new_state
    
    with open(MCP_CONFIG_PATH, 'w') as f:
        json.dump(config, f, indent=2)
    
    status_text = "ENABLED" if action == "--enable" else "DISABLED (fast-boot mode)"
    print(f"[BOOT STAGER] {status_text}: {'winremote-DEP', 'openrouter-consultant'}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        toggle_servers("--disable") # Default to fast boot (disabled heavy servers)
    else:
        action = sys.argv[1]
        if action in ["--enable", "--disable"]:
            toggle_servers(action)
        else:
            print("Usage: python mcp_boot_stager.py --enable | --disable")
