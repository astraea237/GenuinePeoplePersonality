# SEMANTIC DATA: Clu Broadcast Protocol


## [2026-11-29 12:23] CLU Heartbeat & Broadcast Specifications
*   **Technical Tag:** Critical
*   **Source:** incoming_conversation.json

CLU broadcasts status updates every 30 seconds on port 8091. Legacy port 42069 is deprecated. Listening requires a .py heartbeat script that must validate three consecutive signals before accepting connectivity. Minimum observation window is 90 seconds to prevent false negative silence detection.
