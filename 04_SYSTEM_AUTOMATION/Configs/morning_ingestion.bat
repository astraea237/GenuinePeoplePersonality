@echo off
REM ============================================================
REM DEEPTHOUGHT MORNING INGESTION TASK — POWER-ON ROUTINE v1.0
REM ============================================================
echo [!] Waking up DeepThought's memory systems...
echo [*] Ingesting pending conversations, organizing knowledge base.
echo [*] Estimated time: 1-5 minutes depending on queue size.
echo.

REM Change to the Configs directory where the script lives
cd /d "I:\DeepThought\04_SYSTEM_AUTOMATION\Configs"

REM Run the Python ingestion pipeline using Windows 'py' launcher (more reliable than 'python')
py daily_memory_sync.py 2>&1

REM Force pause so you can read any error messages before window closes!
echo.
echo [*] Morning Sync cycle complete. Press Enter to close this window...
pause
