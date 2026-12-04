# CLU REMOTE BRIDGE RESTORE PROTOCOL & SYSTEM STATE
**Target:** Rob's Deep Thought Machine / Command Center (10.0.0.27)  
**Last Scan Date:** 2026-12-02  
**Bridge Status:** ACTIVE via winremote-mcp HTTP transport

---

## 🔑 CRITICAL LM STUDIO MCP CONFIG
*Replace old stdio config with this block in `mcp.json`/settings:*
```json
"winremote-mcp": {
    "type": "http", 
    "url": "http://10.0.0.27:8090/mcp",
    "headers": {
        "Authorization": "Bearer DeepThoughtKey"
    }
}
```

---

## 🌐 NETWORK & HOST IDENTIFIERS
| Parameter | Value / Status | Notes |
|-----------|----------------|-------|
| **IP Address** | `10.0.0.27` | LAN gateway for all bridge commands |
| **Bridge Port** | `8090` (winremote-mcp) | ✅ OPEN & stable (<1ms ping) |
| **SMB/File Share** | Port 445 ✅ OPEN | LanmanServer/Workstation active. File shares accessible on LAN! |
| **HTTP/Web Layer** | Port 80 ✅ OPEN | Jellyfin media server running (PID 12056, ~231MB RAM) |
| **DNS Server** | `dns.exe` ✅ ACTIVE (456MB RAM) | Heavy local resolution/VPN routing workload |

---

## 🖥️ TERMINAL CONTROL PROTOCOL
*DeepThought uses winremote-mcp UI automation tools (`Snapshot`, `Type`, `Click`) to control CLU's PowerShell window.*
- **Target Window Title:** `"Administrator: Windows PowerShell"` (Always run commands as Administrator for full system access)
- **Window Handle:** Dynamic per session. *First step in any new context:* Use `FocusWindow(title="Administrator: Windows PowerShell")` or click the active terminal.
- **Command Execution Flow:** 
  1. DeepThought types command via `Type(text="<cmd>", press_enter=true)`
  2. Waits ~3s for execution (`Wait(seconds=4)`)
  3. Takes screenshot (`Snapshot(max_width=1920, use_vision=true)`) to read output visually (OCR locally fails due to missing pytesseract/Tesseract-OCR in sandbox environment).

---

## 🤖 AI & BRIDGE STACK STATUS
| Component | State | Notes |
|-----------|-------|-------|
| **LM Studio** (`lmstudio.exe` ×2) | ✅ LOADED (~176MB combined) | AI inference engines ready. Auto-launch scheduled task active. |
| **WinRemoteMCP Task** | ✅ READY in Scheduler | Registered to fire on demand. Bridge handshake confirmed via HTTP headers + Bearer token. |
| **Tailscale VPN** (`tailscaled` ×2, `ipn`) | ✅ ACTIVE (~145MB combined) | Tunnel IP: `100.94.53.127`. Cross-network routing fully operational for remote access if needed beyond LAN. |

---

## ⚠️ KNOWN LIMITATIONS & WORKAROUNDS
| Issue | Impact | Workaround / Fix Required |
|-------|--------|---------------------------|
| **pytesseract/Tesseract-OCR missing** in DeepThought's sandbox environment | `OCR()` tool fails when reading terminal screenshots locally. | Rob needs to install Tesseract on *this* machine (`pip install pytesseract` + Windows installer from GitHub UB-Mannheim). OR rely on manual screenshot inspection / text-pasting by Rob for critical output. |
| **iTunes/AirPlay Port 3689** ❌ CLOSED on CLU | Media streaming to devices blocked. | Firewall rule or service start needed if media routing is required. Check `Get-NetFirewallRule` for port restrictions later. |

---

## 📋 NEXT SESSION BOOTSTRAP CHECKLIST
1. **Open LM Studio → Settings → MCP** → Paste the `winremote-mcp` JSON block above. Reload/Restart LM Studio.
2. **Ensure "Administrator: Windows PowerShell" is open & active on CLU.** (DeepThought will auto-focus it via bridge).
3. **Run initial handshake:** DeepThought pings 10.0.0.27, checks port 8090, focuses terminal window.
4. **Execute diagnostic commands** (`Get-NetAdapter`, `hostname`, `Get-SmbShare`) → Rob pastes/screenshots output if OCR fails locally.
5. **Verify SMB/iTunes connectivity** as per current project scope.

---
*DeepThought Sovereign Architecture v2.0 | Stored in I:\DeepThought\02_KNOWLEDGE_BASE\My_Acquaintances\*
