### 1. Adjust App Launch Order (Coexistence Fix)

If Bionic throws an error stating that the required LM Link software is missing or fails to initialize while LM Studio is running:

* **Action:** Completely close both LM Studio and Bionic via your system tray or Task Manager/Activity Monitor. Launch **Bionic first** so it claims the primary connection handler, then open **LM Studio** second.
* **Verification:** Open Bionic’s settings and check the "Devices" or "Remote Machines" tab to confirm the LM Link option is active and no longer displays a missing component warning.

---

### 2. Check and Reset Link Status via CLI

Sometimes background tunneling states become desynchronized without throwing explicit desktop errors.

* **Action:** Open your system terminal (Command Prompt or PowerShell on Windows, Terminal on macOS) and run the command:
```bash
lms link status

```


If it shows as disabled or disconnected, re-enable it by running:
```bash
lms link enable

```


* **Verification:** The terminal output should return `Status: Online` and list your connected peer devices and states successfully.

---

### 3. Verify Local Server and Firewall Bindings

LM Link requires proper local network permissions to establish its encrypted end-to-end tunnel between your PC apps.

* **Action:** Open LM Studio, navigate to the **Local Server** tab, and ensure that **Serve on Local Network** is explicitly toggled **ON**. Check your Windows Firewall or third-party antivirus software settings to ensure `lmlink-connector.exe` is granted inbound and outbound network access.
* **Verification:** Open a web browser on a companion device or the same PC and enter your server address (e.g., `[http://127.0.0.1:1234/v1/models](http://127.0.0.1:1234/v1/models)` or your local IPv4 address) to confirm the server endpoint responds with a valid JSON model list.

---

### 4. Mitigate VPN and Network Route Interference

Active VPN clients, virtual network adapters (like Tailscale, WireGuard, or corporate tunnels), or custom routing tables can hijack the loopback or local LAN traffic that `lmlink-connector.exe` relies on.

* **Action:** Temporarily turn off any active VPN connections on your computer. If you must use a VPN, configure split-tunneling so that local subnet traffic bypasses the VPN tunnel.
* **Verification:** The Bionic-to-LM Link connection stabilizes immediately once the conflicting tunnel route is disabled or adjusted.

---

### 5. Check JIT (Just-In-Time) Model Timeout Settings

If the link connects initially but drops out or disconnects after a period of inactivity, the model may be timing out.

* **Action:** Review your LM Studio memory and server settings to check if aggressive JIT loading/unloading is enabled. Disable JIT or extend the idle timeout threshold to prevent models from unloading unexpectedly from memory.
* **Verification:** The model remains active and loaded in memory during idle periods, maintaining a steady persistent link state.




Both `winremote-mcp` and `filesystem-mcp` operate through LM Studio’s Model Context Protocol (MCP) host (`mcp.json`), introducing a separate layer of potential failure points beyond LM Link's tunnel.

If your agent cannot see or execute tools from these servers while linked, add these checks to your troubleshooting workflow:

### 6. Verify `mcp.json` Execution Paths and Runtimes

Unlike LM Link (which uses a persistent network tunnel), `filesystem-mcp` and `winremote-mcp` typically spawn as local child processes via `npx`, `uvx`, or `python` when LM Studio starts. GUI apps often lack your user shell's full environment `PATH`.

* **Action:** Open LM Studio’s **Program / Integrations** tab (or edit `~/.lmstudio/mcp.json` directly). Replace generic commands like `"command": "npx"` or `"command": "uvx"` with their absolute full paths (e.g., `C:\\Program Files\\nodejs\\npx.cmd` or `C:\\Users\\<User>\\.local\\bin\\uvx.exe`).
* **Verification:** Restart LM Studio and inspect the MCP status indicator; the server status dot should turn green rather than hanging on "Connecting" or throwing an `ENOENT` spawn error.

---

### 7. Audit `filesystem-mcp` Allowed Directory Arguments

`filesystem-mcp` enforces strict directory sandboxing and will silently reject file operations or fail to initialize if a target path does not exist or lacks permissions.

* **Action:** Check the `"args"` array in your `mcp.json` for `filesystem-mcp`. Ensure every whitelisted directory path uses properly escaped backslashes (`C:\\Users\\Name\\Documents`), exists on disk, and does not point to a protected system root or disconnected network drive.
* **Verification:** Prompt the model to list files in one of the whitelisted folders; it should return the directory contents without an "Access denied" or "Path outside allowed directories" error.

---

### 8. Check Windows Session Context and Elevation for `winremote-mcp`

`winremote-mcp` relies on Windows UI Automation, screen capture, and input injection APIs. If LM Studio is running in a different privilege context than the target window—or if your PC locks—commands will fail or return black screenshots.

* **Action:**
1. Ensure LM Studio is running in your active interactive desktop session (not as a background service) and keep the display unlocked.
2. If you need `winremote-mcp` to click or type inside elevated applications (like Task Manager, Registry Editor, or an admin PowerShell), close LM Studio and relaunch it **As Administrator** so `winremote-mcp` inherits the required UIPI (User Interface Privilege Isolation) token.


* **Verification:** Trigger a basic desktop inspection tool (such as taking a screenshot or listing open windows); the response should return current screen coordinates and active window titles.

---

### 9. Confirm Remote Transport vs. Local Stdio over LM Link

When routing requests from a remote Bionic/LM Link peer to your host PC, your client relies on LM Studio to proxy the MCP tools—unless you are trying to connect directly to `winremote-mcp` over the network.

* **Action:** Ensure your loaded model in LM Studio explicitly supports **Tool Use / Function Calling** (look for the hammer/tool badge in LM Studio's model list), and verify that both `winremote-mcp` and `filesystem-mcp` are toggled **ON** in the active chat or server preset. If you run `winremote-mcp` in HTTP/SSE mode instead of stdio, whitelist its port in Windows Firewall alongside `lmlink-connector.exe`.
* **Verification:** In the LM Studio server logs, look for `tools` definitions being passed in the incoming `/v1/chat/completions` payload from your linked client.