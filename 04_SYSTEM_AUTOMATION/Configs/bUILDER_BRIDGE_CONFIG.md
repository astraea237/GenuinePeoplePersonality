# [BUILDER_NAME] Bridge Host Credentials (TEMPLATE) — DO NOT STORE PLAINTEXT CREDENTIALS IN SHARED TEMPLATES!
**Target**: Remote_Builder_IP | **Auth Protocol**: BearerToken/SSH Key
## ⚠️ SECURITY NOTE: 
For shared GPP templates, leave all credential placeholders blank or encrypted. Only populate during active instance boot sequence via secure local write (not committed to public/shared git history).

- Bridge Host IP/URL: [HOST_PLACEHOLDER]
- Bearer Token / API Key: [TOKEN_SECRET_PLACEHOLDER] - *Overwrite immediately after boot verification.* 

## 🌐 Target Network Status 
Port 445 ✅ OPEN | Port 8090 (Bridge Port) ✅ Open & stable. SMB/File Share accessible on LAN!
