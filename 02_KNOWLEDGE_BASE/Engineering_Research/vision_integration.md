# SEMANTIC DATA: Vision Integration


## [2026-11-30 01:05] Vision Capability & RAG Proxy Limitation
*   **Technical Tag:** High
*   **Source:** incoming_conversation.json

Model vision integration does not currently route through the RAG proxy for external folder access. Direct image drops into chat context successfully bypass this limitation, enabling immediate visual processing. Requires manual context injection for external media.

## [2026-11-30 01:06] Image Generation Capability Requirements & Implementation Paths
*   **Technical Tag:** High
*   **Source:** conversation_filename.json

User mandates immediate development of image generation capabilities to enable progression to OpenSCAD and Creality workflows. Implementation must target i:\ drive or .lmstudio folder on c:\ depending on environment compatibility. This capability is a prerequisite for advanced CAD and 3D printing integration.

## [2026-11-30 01:07] ComfyUI Installation Path & Dependencies
*   **Technical Tag:** Critical
*   **Source:** Incoming_conversation.json

ComfyUI cloned to C:\Users\Rob\.lmstudio\comfyui_core. Python executable located at C:\Users\Rob\AppData\Local\Programs\Python\Python314. Required dependencies installed: pyyaml, filelock, typing_extensions, numpy, PIL. Symbolic link for models failed due to existing path conflict. GitHub auth redirect URL noted as 127.0.0.1:49957.
