# CLU Infrastructure Deployment Checklist & Scripts
**Target:** 10.0.0.27 (Lenovo ThinkServer TS140)  
**Goal:** Full MCP stack + LM Studio sync → Administrative proxy capability

---

## 🔹 PHASE 1: Runtime Installation (CLU Side)
```powershell
# Install Python 3.10+ if missing
winget install Python.Python.3.12 --accept-package-agreements

# Install Node.js LTS
winget install OpenJS.NodeJS.LTS --accept-package-agreements

# Install uvx package manager (Python ecosystem)
pip install uv
uv tool install ruff
```

## 🔹 PHASE 2: LM Studio Sync & Config Push
1. Verify LM Studio is installed on CLU (`C:\Program Files\LMStudio`)
2. Enable "Allow Remote Connections" in Settings → Developer
3. Copy configs from DeepThought to CLU via Bionic relay or manual transfer:
   - `lm-link-config-CLU.json` → `%APPDATA%\LMStudio\`
   - `mcp-config-CLU.json` → `%USERPROFILE%\.lmstudio\mcp.json`

## 🔹 PHASE 3: MCP Server Verification (CLU Side)
```powershell
# Test uvx availability
uv tool run --help

# Verify MCP server extensions load correctly
Get-Content "$env:APPDATA\LMStudio\mcp-config-CLU.json" | ConvertFrom-Json | Format-List

# Run quick health check on each registered MCP endpoint
foreach ($server in (Get-Content "$env:USERPROFILE\.lmstudio\mcp.json" | ConvertFrom-Json).servers) {
    Write-Host "Testing $($server.name)..."; 
    # Manual verification via LM Studio UI or curl if HTTP-based
}
```

## 🔹 PHASE 4: Bionic Relay Activation (DeepThought Side)
1. Run `bionic_relay_setup.ps1` as Administrator on DeepThought
2. Start relay: `Start-ScheduledTask -TaskName "BionicCLU_Relay"`
3. Verify heartbeat in `bionic_relay.log` every 30s

## 🔹 PHASE 5: Control Expansion (Post-Infra)
Once CLU's MCP stack is live and Bionic holds steady:
- Enable file transfer bridge via LM Link extended protocol
- Deploy command executor wrapper (`clu_exec_bridge.py`) on DeepThought
- Route admin commands through `:1234`/`:8090` with token auth
- Shift from "inference routing" → "administrative proxy"

---
**Current Status:** Relay architecture ready. CLU infra pending deployment.  
**Next Blocker:** Bionic timeout limit on DeepThought side (resolved by scheduled task).  
**Target State:** Full bidirectional control within 1 deploy cycle after runtime install.
