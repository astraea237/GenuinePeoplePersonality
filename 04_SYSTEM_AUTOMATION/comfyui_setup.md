# ComfyUI Image Generation Setup (Active)

## Project Overview
- **Goal:** Enable high-fidelity image output capabilities for DeepThought using Stable Diffusion XL.
- **Location:** `C:\Users\Rob\.lmstudio` (Consolidated with LM Studio data).
- **Hardware Target:** NVIDIA Titan RTX 24GB VRAM, i5-12600K CPU.
- **Storage Constraint:** Crucial P3 Plus 500GB SSD (C:); space is tight but manageable for core install + SDXL model (~7GB).

## Core Components Installed
### 1. ComfyUI Core
- **Path:** `C:\Users\Rob\.lmstudio\comfyui_core`
- **Launcher:** `start_comfyui.bat` (Auto-detects Python path, installs deps silently before launch).
- **Status:** Dependencies being installed via mass pip install (`requirements.txt`) to resolve iterative crashes.

### 2. Stable Diffusion XL Model
- **File:** `stable-diffusion-xl-base-1.0-Q4_0.gguf` (~6-7GB)
- **Path:** `C:\Users\Rob\.lmstudio\models\sdxl\stable-diffusion-xl-base-1.0-GGUF`
- **Format:** GGUF (Quantized for speed/size balance; requires ComfyUI-GGUF extension).

### 3. Essential Extensions
- **ComfyUI-GGUF:** `C:\Users\Rob\.lmstudio\comfyui_core\custom_nodes\ComfyUI-GGUF` (Enables GGUF model loading).
- **ComfyUI Manager:** `C:\Users\Rob\.lmstudio\comfyui_core\custom_nodes\ComfyUI_Manager` (Auto-fixes missing nodes/dependencies).

## Python Environment
- **Version:** Python 314 (Installed via PyTorch Standalone Installer for CUDA 12.1 support).
- **Path:** `C:\Users\Rob\AppData\Local\Programs\Python\Python314`
- **Dependencies Status:** Mass pip install of ComfyUI requirements in progress to resolve iterative dependency crashes (yaml, filelock, numpy, Pillow, tqdm, etc.).

## Optimal Settings Profile ("DeepThought")
| Parameter | Value | Reasoning |
| :--- | :--- | :--- |
| **Resolution** | 1024x1024 | Native SDXL size; avoids blur/artifacts. |
| **Sampler** | DPM++ 2M Karras | Best balance of speed and detail convergence. |
| **Steps** | 30 | Sweet spot for ROI (diminishing returns >40). |
| **CFG Scale** | 7.5 | Standard adherence without over-saturation. |
| **Batch Count** | 2-3 | Titan RTX VRAM allows simultaneous generation. |

## Quick Start Workflow JSON
Provided as `deepthought_workflow.json` for drag-and-drop into ComfyUI UI:
- Loads SDXL GGUF model automatically.
- Pre-configured prompt: *"A sleek billet aluminum motorcycle engine component, hyper-realistic..."*
- KSampler configured with optimal settings above.

## Next Steps (Pending)
1.  Wait for mass pip install of `requirements.txt` to complete.
2.  Verify ComfyUI launches successfully ("ComfyUI starting...").
3.  Drag workflow JSON into browser UI (`http://127.0.0.1:8188`).
4.  Execute first render test (billet aluminum engine component).

## Notes on C:\ Drive Pressure
- Core Install + Python/Torch ~5GB used.
- SDXL Model ~7GB used.
- Total usage ~12GB of 500GB SSD; manageable until custom nodes/models accumulate later.
- "Scorched Earth" Windows bloatware cleanup deferred per Rob's request.
