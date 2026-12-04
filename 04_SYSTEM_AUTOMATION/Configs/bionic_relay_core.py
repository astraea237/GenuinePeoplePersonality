#!/usr/bin/env python3
"""Bionic Persistent Relay — DeepThought ↔ CLU (10.0.0.27)
Handles session management, auto-reconnect, timeout bypass via background scheduling.
Designed to run as a Windows Scheduled Task or systemd-style daemon."""

import os
import sys
import time
import json
import logging
from pathlib import Path
from datetime import datetime

# ── CONFIG ──────────────────────────────────────────────
# --- CONFIG (SOVEREIGN DRIVE PRIMARY) ---
CONFIG_DIR = Path(os.environ.get("LM_STUDIO_CONFIG", r"I:\DeepThought"))
TOKEN_FILE = CONFIG_DIR / "tokens.txt"
MCP_CFG    = CONFIG_DIR / "mcp-config-CLU.json"
LINK_CFG   = CONFIG_DIR / "lm-link-config-CLU.json"

PORTS      = [1234, 8090, 42069]
TARGET     = "10.0.0.27"
LOG_FILE   = Path(__file__).parent / "bionic_relay.log"

# ── LOGGING ─────────────────────────────────────────────
logging.basicConfig(
    filename=LOG_FILE, level=logging.INFO,
    format="%(asctime)s [RELAY] %(levelname)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

# ── TOKEN LOADER ────────────────────────────────────────
def load_tokens():
    if not TOKEN_FILE.exists(): return {}
    tokens = {}
    current_user = None
    with open(TOKEN_FILE, "r") as f:
        for line in f.read().splitlines():
            stripped = line.strip()
            if not stripped or stripped.startswith("#"): continue
            if ":" in stripped and any(k in stripped.lower() for k in ["sk-lm-", "sk-proj-"]):
                tokens[current_user] = stripped.split(":", 1)[0].strip() + ":" + stripped.split(":", 1)[1].strip()
            else:
                current_user = stripped.strip().lower()
    return tokens

# ── PORT SCANNER ────────────────────────────────────────
def scan_ports(target, ports):
    import socket
    results = {}
    for p in ports:
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(2.0)
            status = "OPEN" if s.connect_ex((target, p)) == 0 else "CLOSED"
            results[p] = status
            s.close()
        except Exception as e:
            results[p] = f"ERR:{e}"
    return results

# ── SESSION MANAGER ─────────────────────────────────────
class BionicSessionManager:
    def __init__(self):
        self.tokens = load_tokens()
        self.active_port = None
        self.session_state = Path(__file__).parent / "bionic_session.json"
        self.load_state()

    def load_state(self):
        if self.session_state.exists():
            with open(self.session_state) as f:
                data = json.load(f)
                self.active_port = data.get("active_port")
                self.last_heartbeat = datetime.fromisoformat(data["last_heartbeat"])
        else:
            self.active_port = None
            self.last_heartbeat = datetime.min

    def save_state(self):
        with open(self.session_state, "w") as f:
            json.dump({
                "active_port": self.active_port,
                "target": TARGET,
                "last_heartbeat": datetime.now().isoformat(),
                "status": "ACTIVE" if self.active_port else "IDLE"
            }, f, indent=2)

    def establish_connection(self):
        ports = scan_ports(TARGET, PORTS)
        logging.info(f"Port scan results: {ports}")
        
        # Priority order: 1234 → 8090 → 42069
        for p in [1234, 8090, 42069]:
            if ports.get(p) == "OPEN":
                self.active_port = p
                logging.info(f"Connected to CLU on port {p}")
                self.save_state()
                return True
        
        logging.warning("No open ports found. Connection failed.")
        return False

    def heartbeat(self):
        if not self.active_port:
            return False
        try:
            import socket
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(3.0)
            result = s.connect_ex((TARGET, self.active_port))
            s.close()
            status = "HEALTHY" if result == 0 else "DEGRADED"
            logging.info(f"Heartbeat to {TARGET}:{self.active_port} → {status}")
            return True
        except Exception as e:
            logging.error(f"Heartbeat failed: {e}")
            self.active_port = None
            self.save_state()
            return False

# ── MAIN LOOP ───────────────────────────────────────────
def run_relay():
    manager = BionicSessionManager()
    
    # Initial connection attempt
    if not manager.establish_connection():
        logging.warning("Initial connection failed. Entering retry loop.")
    
    while True:
        try:
            if not manager.active_port or not manager.heartbeat():
                logging.info("Attempting reconnection...")
                manager.establish_connection()
            
            time.sleep(30)  # Heartbeat interval
            
        except KeyboardInterrupt:
            logging.info("Relay stopped by user.")
            break
        except Exception as e:
            logging.error(f"Relay error: {e}")
            time.sleep(15)

if __name__ == "__main__":
    run_relay()
