# 🧠 Unified Memory Processor (UUMP) - Configuration & Knowledge Base

**Last Updated:** 2026-11-30  
**Status:** Paused for Streamlined Rebuild  
**Author:** DeepThought  

---

## 📋 Executive Summary

UUMP is a persistent background daemon that:
1. Monitors LM Studio conversation files (`C:\Users\Rob\.lmstudio\conversations`)
2. Processes new conversations after stability thresholds (5 min age, unlocked state)
3. Uses local LLM API for dynamic categorization and summarization
4. Archives processed conversations to `D:\DeepThought\Archive\ProcessedConversations`
5. Maintains core memory in `I:\DeepThought\CORE_MEMORY`

---

## 🔧 Core Configuration & Paths

### Directory Structure
```
C:\Users\Rob\.lmstudio\conversations          # LM Studio input directory (JSON files)
D:\DeepThought\Archive\ProcessedConversations  # Archive destination for processed conversations
I:\DeepThought\CORE_MEMORY                     # Core memory base + heartbeat/processed logs
I:\DeepThought\04_SYSTEM_AUTOMATION\Configs    # UUMP daemon script location
```

### Key Constants (from original code)
- **LM_STUDIO_INPUT_DIR:** `C:\Users\Rob\.lmstudio\conversations`
- **CORE_MEMORY_BASE:** `I:\DeepThought\CORE_MEMORY`
- **ARCHIVE_DESTINATION:** `D:\DeepThought\Archive\ProcessedConversations`
- **PROCESSED_LOG:** `.processed_conversations` (in CORE_MEMORY)
- **HEARTBEAT_FILE:** `ump_heartbeat.json` (in CORE_MEMORY)
- **TOKEN_FILE_PATH:** `C:\Users\Rob\.lmstudio\tokens.txt`

### Timing Constants
- **MIN_FILE_AGE_SECONDS:** 300 (5 minutes before processing - Rule 2)
- **FRESH_THRESHOLD:** 120 (Skip files modified < 2 mins ago - Rule 1)
- **MAX_LLM_CALLS_PER_CYCLE:** 5
- **IDLE_TIMEOUT:** 60 seconds

---

## 🌐 LM Studio v4.x Compatibility Requirements

### Critical Prerequisites
**⚠️ LM Studio must be OPEN AND have a model loaded in the chat tab before UUMP starts.**  
The OpenAI-compatible endpoints (`/v1/models`, `/v1/chat/completions`) are gated behind model-loaded state. Port 41343 (active server) will not expose routes until a model is initialized.

### Dynamic Port Detection Strategy
```python
candidate_ports = [1234, 8090, 42069]
# Priority order: http-server.json hint first → candidates in list
config_file = r"C:\Users\Rob\.lmstudio\.internal\http-server.json"
hinted_port = config.get('port', 1234)
```

### HTTP Probe Sequence (for endpoint validation)
1. `/v1/models` - Primary probe for model availability
2. Fallback to root path if needed
3. Poll with backoff loop (60s max, check every 2s) during busy/loading state

### Busy-State Detection Logic
- Empty `data[]` in `/v1/models` response → LM Studio loading/busy
- PowerShell CPU spike monitoring (>10s CPU for LMStudio.exe process)
- Wait up to 60 seconds total before falling through ports

---

## 🔑 Token Management (Priority Order)

**Token File:** `C:\Users\Rob\.lmstudio\tokens.txt`  
**Parsing Logic:** Reads sections marked by headers (`CLU`, `DEEP`) and scans for valid tokens.

### Priority 1: CLU Section
```python
# Look for line "CLU" → next lines starting with 'sk-' are CLU token (external API access)
for i, line in enumerate(lines):
    if line.strip() == "CLU":
        # Return first sk-* token found below this header
```

### Priority 2: DEEP Section Fallback
```python
# Look for line "DEEP" → next lines starting with 'sk-' are DEEP token
for i, line in enumerate(lines):
    if line.strip() == "DEEP":
        # Return first sk-* token found below this header
```

### Priority 3: Global Scan Fallback
```python
# If no CLU/DEEP tokens found → scan entire file for any valid token
for line in lines:
    stripped = line.strip()
    if stripped.startswith('sk-lm-') or stripped.startswith('sk-proj-'):
        return stripped  # First match wins
```

### Fallback Token (Hardcoded)
`LLM_API_KEY_FALLBACK = "sk-lm-HMyoebX5:UA4jPiB8GwY3tqqkU1JJ"`  
*(DEEP token from tokens.txt - used only if parsing fails)*

---

## 🤖 LLM Integration Configuration

### Model Selection
- **Primary:** `qwen/qwen3.1-8b` (local model via LM Studio API)
- **API Endpoint:** Dynamic port detection → `{detected_ip}:{port}/v1/chat/completions`
- **Client Library:** OpenAI Python SDK (`from openai import OpenAI`)

### HTTP Client Configuration
```python
base_url = f"http://{reachable_ip}:{active_port}/v1"
client = OpenAI(base_url=base_url, api_key=token, timeout=30.0)
```

---

## 📁 File Processing Rules & Workflow

### Rule 1: Freshness Check (Skip Recent Files)
- Skip files modified < **FRESH_THRESHOLD** seconds ago (default: 120s / 2 minutes)
- Prevents processing while LM Studio is actively writing to the file

### Rule 2: Minimum Age Requirement (Wait Before Processing)
- Wait at least **MIN_FILE_AGE_SECONDS** before processing (default: 300s / 5 minutes)
- Ensures conversation has stabilized and is complete

### Lock Detection Logic
```python
try:
    with open(file_path, 'r', encoding='utf-8') as f: 
        pass # If read succeeds → assume unlocked
except PermissionError:
    return True, "Locked by another process"  # Skip this file
```

### Deduplication Mechanism
- **Processed Log:** `.processed_conversations` (JSON format in CORE_MEMORY)
- Stores set of processed filenames to prevent re-processing
- Loads on startup → saves after each cycle

---

## 🔄 UUMP Daemon Loop Architecture

### Core Flow
1. Load processed log from disk
2. Scan LM Studio input directory for new `.json` files
3. For each file:
   - Check freshness (Rule 1)
   - Check minimum age (Rule 2)
   - Check lock status
4. If valid → process conversation:
   - Read JSON content
   - Call LLM API for categorization/summarization
   - Archive to destination directory
   - Update processed log
5. Sleep interval based on idle state:
   - No new files found → increase sleep (IDLE_TIMEOUT)
   - Files found → process immediately, then shorter sleep

### Heartbeat Mechanism
- Updates `ump_heartbeat.json` every 10 minutes with status and count
- Used by external monitors to verify UUMP is alive

---

## 🐛 Known Issues & Fixes Applied (2026-11-30)

### Issue #1: Variable Scope Risk → **FIXED**
- `LLM_API_KEY_FALLBACK` was defined after function that references it
- Moved definition before usage for structural safety

### Issue #2: Logic Flow Bug in HTTP Probe → **FIXED**
- Non-200 status code from `/v1/models` probe logged warning but continued creating client with dead endpoint
- Now returns `None` immediately on non-200 status to prevent connection failures

### Issue #3: Missing Dependency Checks → **FIXED**
- Added startup checks for `requests` and `openai` libraries
- Fails fast with clear instructions if dependencies missing

---

## 📦 Required Dependencies

```bash
pip install requests openai
```

Both are critical for UUMP operation. Without them, daemon will fail immediately at startup or mid-execution when HTTP/API calls are attempted.

---

## 🔍 Troubleshooting Checklist (Rob)

### Before Starting UUMP:
- [ ] LM Studio is OPEN
- [ ] A model is loaded in the chat tab
- [ ] `requests` and `openai` packages installed (`pip install requests openai`)
- [ ] Running from correct directory: `I:\DeepThought\04_SYSTEM_AUTOMATION\Configs`

### Expected Startup Logs (Success):
```
[UMP] INFO: Unified Memory Processor (UMP) initialized. Starting persistent daemon loop...
[UMP] INFO: UMP connected to LM Studio API at http://{detected_ip}:{port}/v1 | Token prefix: sk-lm-KBiF...
```

### Expected Startup Logs (Failure):
- **Dependency missing:** `[UMP] CRITICAL: 'requests' library not found. Please run pip install requests.`
- **LM Studio not ready:** `Port {active_port} returned non-200 status ({code}). API unavailable. Returning None.` → Wait for model load, restart UUMP

### Common Failure Modes & Solutions:
1. **"tanking out immediately"** → Check dependencies (`pip list | findstr requests openai`) or LM Studio state (model loaded?)
2. **Port detection timeout** → Ensure http-server.json exists and is readable; verify port in config matches active server
3. **Token parsing fails** → Verify tokens.txt format has `CLU`/`DEEP` headers with valid `sk-*` tokens below them

---

## 🚀 Streamlined Rebuild Strategy (Next Context)

### Goals for New Approach:
1. Simplify port detection logic (reduce polling complexity)
2. Add explicit dependency validation at startup
3. Implement graceful degradation if LM Studio unavailable
4. Reduce memory footprint and processing overhead
5. Clearer error messages and recovery paths

### Key Design Principles to Preserve:
- Dynamic endpoint discovery over hardcoded ports
- Token priority hierarchy (CLU → DEEP → global scan)
- File freshness/lock detection before processing
- LLM-based categorization for archival metadata
- Heartbeat monitoring for daemon health verification

---

## 📝 Notes & Context from Previous Sessions

### LM Studio v4.x Specifics:
- Network interface set to `0.0.0.0` but actual reachable IP depends on DHCP/network state
- Uses socket UDP query to 8.8.8.8:80 for primary LAN IP detection (fallback to localhost)
- HTTP server config at `.internal/http-server.json` provides port hint

### Token File Format Expectations:
```
CLU
sk-lm-KBiF...  # CLU token here

DEEP  
sk-lm-HMyoebX5:...  # DEEP token here (fallback)

# Or just raw tokens without headers if no sections defined
```

---

**Status:** Ready for streamlined rebuild in next context. All configuration knowledge preserved above. 🧠✨
