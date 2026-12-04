@echo off
title DeepThought Memory Optimization (Visual Mode)
color 0A

echo ==================================================
echo   LAUNCHING DEEPTHought MEMORY OPTIMIZATION...
echo   Timestamp: %date% %time%
echo ==================================================
echo.

powershell.exe -NoExit -ExecutionPolicy Bypass -File "I:\DeepThought\CORE_MEMORY\Downscale-Conversations.ps1"

pause
