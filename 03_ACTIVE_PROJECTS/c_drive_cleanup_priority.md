# C:\ Drive Space Cleanup - Priority Maintenance Blocker

**Date:** 2026-11-29  
**Status:** ACTIVE BLOCKER — Pauses all CUDA/PyTorch installs until resolved  

## 📊 Current Constraint
- **Drive:** Crucial P3 Plus 500GB NVMe (C:) at capacity  
- **Impact:** Cannot safely install CUDA 12.4 toolkit (~8 GB) + PyTorch cu121 wheels (~6 GB) without risking NVMe wear, system instability, or boot failure  
- **Required Free Space:** ≥15 GB minimum for safe operation  

## 🧹 Cleanup Sequence (Execute in Order)
1. `C:\Users\Rob\AppData\Local\Temp` — Purge all contents (old installers, cache dumps, temp extracts)  
2. LM Studio Model Cache (`C:\Users\Rob\.lmstudio\models`) — Move large GGUFs to D:\Main or G:\Reserve; keep only active inference models on C:  
3. Python Environments — Remove legacy `Python39/310` if unused; retain `Python312` as fallback for PyTorch wheel compatibility  
4. Steam Download Cache & Unused Games — Clear via Steam settings; uninstall titles not actively played (BeamNG saves can be moved to D:\)  
5. Windows System Cleanup — Run `cleanmgr /sagerun:1` (Windows Update leftovers, old drivers, telemetry dumps)  

## 🔁 Resume Trigger
Once ≥15 GB free on C:, resume ComfyUI GPU setup per `ComfyUI_Image_Generation_Setup.txt`.  

**Note:** D:\Main (2TB HDD) and G:\Reserve (HGST 7K4000) have ample space for model storage, game libraries, and overflow. Keep only OS + active CUDA/PyTorch on C:.
