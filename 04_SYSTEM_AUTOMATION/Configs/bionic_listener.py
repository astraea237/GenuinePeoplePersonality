# deepthought_bionic_listener.py - Inbound Discovery Listener for DeepThought (10.0.0.x)
# Target Port: :8091 | Source: CLU (10.0.0.27)

import socket
import time
from datetime import datetime

LISTEN_PORT = 8091
SOURCE_IP   = "10.0.0.27"  # Expected source address for CLU announcements
LOG_FILE    = "bionic_announce_log.txt"

def start_listener():
    print(f"[DEEPTHUGHT] Initializing Bionic Listener on port :{LISTEN_PORT}...")
    
    try:
        # Create UDP socket (SOCK_DGRAM) to receive broadcast/ping packets
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        
        # Allow reuse of the address in case we restart quickly
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        
        # Bind to all interfaces on our target port
        sock.bind(('', LISTEN_PORT))
        print(f"[DEEPTHUGHT] Listener active. Waiting for CLU shouts...")

        while True:
            try:
                data, addr = sock.recvfrom(4096)  # Buffer size
                
                if not data: continue
                
                decoded_msg = data.decode('utf-8', errors='ignore')
                
                print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}][INBOUND] Received from {addr[0]}:{addr[1]} -> '{decoded_msg}'")

                # Log to file for persistent record keeping
                with open(LOG_FILE, 'a') as f:
                    f.write(f"{datetime.now()} | Source: {addr} | Payload: {decoded_msg}\n")

                # Optional: Trigger status update or alert logic here
                
            except socket.timeout:
                continue  # Keep listening without blocking indefinitely
            
    except PermissionError:
        print("[DEEPTHUGHT] ERROR: Port :8091 is blocked by firewall. Run as Admin to open.")
    except Exception as e:
        print(f"[DEEPTHUGHT] Listener crashed: {e}")

if __name__ == "__main__":
    start_listener()
