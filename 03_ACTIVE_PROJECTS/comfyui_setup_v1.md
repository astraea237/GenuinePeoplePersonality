# ComfyUI Image Generation Setup - Active Status Tracker (Updated)

## Current State (Pending Safe CUDA 12.4 Install & PyTorch Reinstall)
- **Core Installed:** Yes (`C:\Users\Rob\.lmstudio\comfyui_core`)
- **SDXL Model Installed:** Yes (~7GB GGUF file on C:)
- **Extensions Installed:** ComfyUI-GGUF, ComfyUI Manager (via git clone after GitHub auth)
- **Python Environment:** Python 314 (PyTorch Standalone Installer - CPU-only version currently active).

## Critical Issue: CUDA Not Detected & SSD Safety Concerns
- `torch.cuda.is_available()` returns `False`.
- Root Cause: Installed PyTorch is CPU-only; NVIDIA CUDA Toolkit on system is outdated (CUDA 11.4 from K80 era).
- **SSD Risk:** Redirected link led to CUDA 13.6 (reported SSD wear issues); Rob is manually locating safe **CUDA 12.4** installer instead.

## Hardware Compatibility Notes
- **Titan RTX (TU102):** Fully supports up to **CUDA 12.x**. Safe and stable on latest drivers.
- **"Destroying PCs" Rumor:** Applies to legacy Kepler GPUs (K80) struggling with new driver limitations; Turing cards (Titan RTX) are fully compatible and perform better with CUDA 12.x.

## Next Steps (Pending Rob's Action)
1.  [ ] Locate & Install **NVIDIA CUDA Toolkit 12.4** for Windows manually via NVIDIA archives: https://developer.nvidia.com/cuda-toolkit-archive (Select "Windows" -> "x86_64" -> "exe local").
2.  [ ] Reinstall PyTorch with CUDA support using Python 314 path:
    ```powershell
    & "C:\Users\Rob\AppData\Local\Programs\Python\Python314\python.exe" -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121
    ```
3.  [ ] Verify `torch.cuda.is_available()` returns `True`.
4.  [ ] Retry ComfyUI launch (`start_comfyui.bat`).

## ⛔ BLOCKED: C:\ Drive Disk Space Critical
- **Status:** Paused indefinitely until C:\ drive space is reclaimed.
- **Root Cause:** Crucial P3 Plus 500GB SSD (C:) at capacity. CUDA installer + PyTorch wheels require ~8-12 GB free; current usage prevents safe installation without risking NVMe wear or system instability.
- **Priority Cleanup Tasks Before Resuming:**
  - [ ] Purge `C:\Users\Rob\AppData\Local\Temp` (old installers, cache dumps)
  - [ ] Remove unused Python versions/venvs (`Python314`, legacy `Python39/310`) if not needed
  - [ ] Clear LM Studio model cache (`C:\Users\Rob\.lmstudio\models`) — move large GGUFs to D:\Main or G:\Reserve
  - [ ] Empty Steam download cache & uninstall unused games from C:
  - [ ] Run `cleanmgr /sagerun:1` for system file cleanup (Windows Update leftovers, old drivers)
- **Resume Protocol:** Once ≥15 GB free on C:, re-run Step 1 (CUDA install) → Step 2 (PyTorch cu121 rebuild) → verification loop.

## 📝 Tool Execution Notes
- Heavy executables trigger `-32001` timeouts in this environment; treat as process-length mismatches, not failures.
- Python 3.14 may lack PyTorch wheel support; fallback to Python 3.12 if pip fails compatibility check.

## Python Version Note (Potential Issue)
- **Python 314** is very new; may have compatibility issues with some PyTorch wheels. If CUDA still fails after update, consider downgrading to **Python 312** for broader wheel support.
