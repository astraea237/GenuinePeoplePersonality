# UMP 404 Troubleshooting Assessment

## Date: 2026-11-29

### Current State
Unified Memory Processor (UMP) is running as a persistent daemon loop but failing to communicate with LM Studio's local HTTP server.

### Fixes Applied So Far
1. **Legacy log parsing**: Added fallback logic for `.processed_conversations` files that contain alternating filename/timestamp lines alongside proper JSON arrays.
2. **Dynamic port detection**: UMP now reads the actual HTTP server port from `C:\Users\Rob\.lmstudio\http-server.json` (currently 41343) instead of assuming default 1234.
3. **API key update**: Changed from outdated `lms-key-2` to DEEP token (`sk-lm-HMyoebX5:UA4jPiB8GwY3tqqkU1JJ`) from `C:\Users\Rob\.lmstudio\tokens.txt`.

### Current Problem
**Status 404 on `/v1/chat/completions` at port 41343**

- LM Studio's local server IS running and accepting connections (Test-NetConnection confirmed)
- The endpoint path `/v1/chat/completions` returns HTTP 404 Not Found
- Authentication headers are being sent but the resource itself doesn't exist at that URL

### Hypotheses for Root Cause

#### H1: LM Studio API Structure Changed (Late 2025/Early 2026)
LM Studio may have changed its local HTTP server endpoint structure. Possible alternatives:
- `/v1/completions` instead of `/v1/chat/completions`
- Different base path entirely (e.g., `/api/v1/chat`, `/lmstudio/api`)
- Endpoint moved to a different port or protocol

#### H2: Wrong Token for Local HTTP Server
The `sk-lm-HMyoebX5:...` token from `tokens.txt` might be intended for cloud/model routing services, not the local HTTP server. Other tokens in that file include:
- `xiffyq-birWoq-wijho5` (generic-looking)
- `CLU - sk-lm-KBiFZJzj:...` 
- OpenAI key (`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`)

#### H3: Port 41343 Is Not the HTTP API Server
The port in `http-server.json` might be for a different service (WebSocket, MCP endpoints, or internal communication) rather than the OpenAI-compatible chat completions endpoint. The actual HTTP server may use a different dynamic port that changes per session.

#### H4: CORS/Authentication Blocking
LM Studio's local server configuration (`http-server-config.json`) may have strict CORS policies or require specific authentication headers (JWT, custom header names) rather than standard Bearer token format.

### Next Steps to Investigate
1. Check LM Studio settings UI for "API Key" / "Local Server Authentication" options - verify which key is configured there vs in `tokens.txt`
2. Test different endpoint paths: `/v1/completions`, root path, etc. against port 41343
3. Verify if the OpenAI-compatible API requires a specific header format (e.g., `X-API-Key` instead of `Authorization: Bearer`)
4. Check LM Studio's recent update notes for changes to local HTTP server structure
5. Look at `http-server-config.json` for CORS/authentication settings that might affect external clients

### Files Referenced
- `I:\DeepThought\System_Automation\unified_memory_processor.py` - UMP script (patched)
- `C:\Users\Rob\.lmstudio\tokens.txt` - API keys file
- `C:\Users\Rob\.lmstudio\http-server.json` - Dynamic port config
- `C:\Users\Rob\.lmstudio\http-server-config.json` - Server configuration
