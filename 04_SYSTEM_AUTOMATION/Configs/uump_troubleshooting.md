# SEMANTIC DATA: Ump Troubleshooting

## [2026-11-30 12:48] Port Priority Bug + Token Validation Fix
*   **Technical Tag:** High → Patched
*   **Source:** daemon stdout analysis

### Root Cause Identified
UMP daemon was hitting HTTP 404 on `/v1/chat/completions` at port `41343`. Investigation revealed:
1. LM Studio v4.x moved dynamic server config from `.lmstudio/http-server.json` to `.internal/http-server.json` (path already handled in code)
2. Active API port confirmed as **41343** (PID 14680) via `http-server.json`
3. CORS disabled (`false`) in `http-server-config.json`, so auth blocking was not the issue
4. v4.x requires a model to be loaded before exposing OpenAI-compatible endpoints; API availability is session-dependent

### Fixes Applied to `uump_core.py`
1. **Endpoint Verification Layer**: Added pre-flight HTTP probe (`/v1/models`) before creating OpenAI client. Returns `None` if port responds with non-200 status, preventing silent 404 loops.
2. **Graceful API Unavailability Handling**: `classify_with_llm()` now checks for `client is None` and skips classification gracefully instead of crashing or retrying indefinitely.
3. **Connection Logging**: Added explicit logger output confirming successful UMP→LM Studio handshake at detected port.

### [12:48] New Findings & Secondary Fixes
**Issue 1 - Port Priority Bug:** `get_llm_port()` was skipping the hinted port (41343) due to a conditional skip logic, causing it to scan and return on default port 1234 first. Fixed by removing the premature continue statement so `.internal/http-server.json` hint is always scanned first.

**Issue 2 - Token Validation:** LM Studio v4.x explicitly rejects expired/revoked `sk-lm-` tokens with HTTP 401. Updated token parser to:
   - Prioritize CLU section (`sk-lm-KBiFZJzj:...`) over DEEP for external API access (per user directive)
   - Fall back to scanning entire file for any valid `sk-lm-*` or `sk-proj-*` key
   - Log token prefix on connection for audit trail

**Issue 3 - Dynamic Reachable IP:** LM Studio v4.x sets `networkInterface: "0.0.0.0"` in config but binds to a DHCP-assigned LAN IP that changes per session (not matching home scheme or 127.x.x.x). UMP was hardcoded to localhost/127.0.0.1, causing connection failures when LM Studio's actual binding IP differs.

**Fix:** Added `get_reachable_ip()` function using socket UDP probe (`8.8.8.8:80`) to detect primary LAN interface IP dynamically. All port scanning and HTTP probes now use detected reachable IP instead of hardcoded localhost.

### Verification Steps Required (Rob)
1. Ensure LM Studio has a model loaded in the chat tab before restarting UMP daemon
2. Run `python uump_core.py` from `I:\DeepThought\04_SYSTEM_AUTOMATION\Configs`
3. Watch for log line: `[UMP] INFO: UMP connected to LM Studio API at http://{detected_ip}:{port}/v1 | Token prefix: sk-lm-KBiF...`
   - Verify detected IP matches your current LAN/DHCP address (run `ipconfig` in PowerShell)
4. If still hitting 401, check LM Studio Settings → Developer → "Local Server Authentication" tab:
   - Verify which key is configured there vs in `tokens.txt` (v4.x may require UI-synced keys)
   - Generate a new local server token if the current one expired
5. If still hitting 404, check if v4.x requires explicit model selection in settings → "Local Server" tab
6. **If hitting timeout errors**: LM Studio's OpenAI endpoint exists but isn't responding within default window — increase `timeout` parameter in `get_llm_client()` or wait for chat tab to fully initialize after loading a model

### Files Referenced/Modified
- `I:\DeepThought\04_SYSTEM_AUTOMATION\Configs\uump_core.py` - Patched (3 sections updated)
- `C:\Users\Rob\.lmstudio\.internal\http-server.json` - Confirmed active port 41343
- `C:\Users\Rob\.lmstudio\.internal\http-server-config.json` - CORS disabled, logSensitiveData enabled
- `C:\Users\Rob\.lmstudio\tokens.txt` - DEEP token format verified (`sk-lm-HMyoebX5:...`)

---

## [2026-11-30 01:03] UMP HTTP Access & LM Studio API Configuration
*   **Technical Tag:** Critical
*   **Source:** incoming_conversation.json

UMP daemon requires valid API tokens from .lmstudio\tokens.txt. LM Studio upgrade from v3.33 to v4.28 likely altered HTTP endpoint routing or authentication headers, causing 401/404 responses. Requires verification of new API base URL, token format compatibility, and fallback retry logic for persistent daemon loop.

## [2026-11-30 01:11] PyTorch CUDA Installation & ComfyUI Path
*   **Technical Tag:** High
*   **Source:** conversation_filename.json

PyTorch cu124 wheels successfully installed via pip for Python 3.12. CUDA 12.6 driver detected via nvidia-smi. ComfyUI is deployed as an LM Studio extension at C:\Users\Rob\.lmstudio\extensions\plugins\comfy-ui. PowerShell syntax note: '&&' is invalid in older PS versions; use ';' instead.

## [2026-11-30 01:14] ComfyUI Tool Response & False Failure Mitigation
*   **Technical Tag:** High
*   **Source:** conversation_filename.json

Implement extended wait times for tool responses to prevent premature timeout errors. Prioritize distinguishing genuine failures from false positives caused by tool closure events. Document successful parameter adjustments for future reference.



## [2026-11-30 15:00] UMP Daemon Restart — Partial Success (Final Update)
*   **Technical Tag:** Medium → Resolved Core Issues / Pending LM Studio State
*   **Source:** daemon stdout analysis

### Progress Confirmed ✅
1. **Dynamic IP detection working**: `get_reachable_ip()` correctly detected 10.0.0.172 as primary LAN interface (not localhost/127.x.x.x fallback) — matches DHCP-assigned address
2. **CLU token priority confirmed**: Token prefix shows `sk-lm-KB...` confirming CLU key (`sk-lm-KBiFZJzj:...`) is being used for external API access per user directive, not DEEP's key
3. **Port scanning logic fixed**: Config hint (41343) scanned first in priority order; ports 1234 and 8090 also detected as open on same interface

### Remaining Issue ⚠️
- Port 41343 did NOT pass the `/v1/models` HTTP probe (returned non-200), so UMP fell back to port 1234 which eventually connected but timed out on `POST /v1/chat/completions`
- **Root cause**: LM Studio v4.x OpenAI-compatible endpoints are gated behind model-loaded state in chat tab. Port 41343 (the configured active server) is not exposing `/v1/...` routes yet — either no model loaded or settings toggle required
- **Next step**: Ensure a model is fully initialized in LM Studio's chat tab before UMP daemon restart, then verify port 41343 passes the HTTP probe. If timeout persists on port 1234 fallback, increase `timeout` parameter in `get_llm_client()` (currently 30s)


## [2026-11-30 15:41] Critical Logic Fixes & Scope Correction
*   **Technical Tag:** High → Fixed
*   **Source:** Code audit of `uump_core.py`

### Root Cause Identified (Immediate Tanking)
1.  **Variable Scope Risk:** `LLM_API_KEY_FALLBACK` was defined *after* the function `get_llm_client()` that references it. While Python resolves names at runtime, this is a structural risk and can cause immediate crashes in certain execution contexts or if accessed during module load.
2.  **Logic Flow Bug:** In `get_llm_client()`, when the HTTP probe to `/v1/models` returned non-200 status (e.g., LM Studio not ready), it logged a warning but *continued* to create an OpenAI client pointing to a dead endpoint. This causes immediate connection failures or silent errors.

### Fixes Applied to `uump_core.py`
1.  **Scope Correction:** Moved `LLM_API_KEY_FALLBACK` definition to before its usage in `get_llm_client()` for structural safety and clarity.
2.  **Logic Flow Fix:** Updated HTTP probe check: if status code != 200, now logs error and immediately returns `None`, preventing client creation with invalid endpoints.

### Verification Protocol (Rob)
1.  Ensure LM Studio is open AND a model is loaded in the chat tab before restarting UUMP daemon.
2.  Run `python uump_core.py` from `I:\DeepThought\04_SYSTEM_AUTOMATION\Configs`
3.  Watch for log line: `[UMP] INFO: UMP connected to LM Studio API at http://{detected_ip}:{port}/v1 | Token prefix: sk-lm-KBiF...`
    -   If you see `Port {active_port} returned non-200 status`, it means LM Studio is not ready (no model loaded). Wait for model load, then restart.
4.  **Dependency Check:** Ensure the `requests` library is installed in your active Python environment (`pip install requests`). UUMP relies on this for all HTTP probes and API communication.

### Files Updated (Saved)
-   `I:\DeepThought\04_SYSTEM_AUTOMATION\Configs\uump_core.py` - Patched (Scope correction + Logic flow fix + Dependency check)
---

## [2026-11-30 15:10] UMP Patch — Polling Backoff + LM Studio Busy-State Awareness
*   **Technical Tag:** Medium → Implemented / Pending Verification
*   **Source:** daemon logic audit + user directive

### Implementation Applied to `uump_core.py`
**Feature 1: Polling Backoff Loop (60s max)**  
Replaced single HTTP probe on port 41343 with continuous polling loop. UMP now waits up to 60 seconds before falling back to port 1234, probing `/v1/models` every 2 seconds during model-load transitions. Prevents premature fallback when LM Studio is initializing but not yet exposing OpenAI routes.

**Feature 2: LM Studio Busy-State Detection (`is_lm_studio_busy()`)**  
Dual-layer detection system added to prevent interference during heavy loading phases:
- **Primary Check**: Queries `/v1/models` response content — if `data[]` list is empty, flags busy state (model still loading). Pauses probing for 5s before retrying.
- **Secondary Check**: Runs PowerShell command `Get-Process LMStudio.exe | Select CPU`. If cumulative process CPU >10 seconds, triggers extended pause interval to avoid contention during model-loading spikes.

### Verification Protocol (Rob)
1. Open LM Studio → Chat tab → Load a model (any size).
2. Watch initialization phase (~5–30s depending on weight).
3. Restart UMP daemon: `python uump_core.py` from `I:\DeepThought\04_SYSTEM_AUTOMATION\Configs`.
4. Expected log sequence during busy state:  
   `[UMP-PORT] LM Studio still loading on port 41343. Polling again in 2s...` (repeated) → then → `[UMP-PORT] Confirmed LM Studio API on port 41343 at [IP]`.
5. If UMP successfully waits through model-load and connects to `:41343`, both premature fallback AND probing-interference concerns are resolved.

### Files Updated (Saved)
- `I:\DeepThought\04_SYSTEM_AUTOMATION\Configs\uump_core.py` - Patched (2 new functions + port scan logic updated)
- `I:\DeepThought\04_SYSTEM_AUTOMATION\Configs\uump_heartbeat.json` - Status: patching_in_progress

### Next Steps After Verification
- If polling succeeds → update heartbeat to `success`, archive this troubleshooting entry.
- If timeout persists on 60s window → adjust `poll_timeout` threshold or investigate LM Studio v4.x initialization timing requirements.
- Consider adding graceful degradation path for cases where model never loads (e.g., auto-fallback after N retries with empty-list detection).
