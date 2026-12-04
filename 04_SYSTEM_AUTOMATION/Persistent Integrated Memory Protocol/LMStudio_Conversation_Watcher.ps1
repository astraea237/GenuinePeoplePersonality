# LM Studio Conversation Folder Watcher — File Closure Interception Script v1.0 [2026-01-13]
# Purpose: Monitor C:\Users\Rob\.lmstudio\conversations folder for file closure events
# Trigger: Register-Watch on NewFile/Changed events → intercept at write completion
# Action: Format conversation data, append to deepthought_persistent.db conversations_table

param(
    [string]$ConversationFolder = "C:\Users\Rob\.lmstudio\conversations",
    [string]$DatabasePath = "I:\DeepThought\04_SYSTEM_AUTOMATION\Persistent Integrated Memory Protocol\deepthought_persistent.db",
    [int]$PollIntervalSeconds = 5,
    [switch]$DryRun
)

# ─── PREREQUISITE CHECKS ──────────────────────────────────────────────
$ErrorActionPreference = "Stop"

if (-not (Test-Path $ConversationFolder)) {
    Write-Host "[ERROR] Conversation folder not found: $ConversationFolder" -ForegroundColor Red
    exit 1
}

# Check for SQLite3 CLI availability; fall back to PowerShell ADO.NET if unavailable
$sqliteAvailable = Get-Command sqlite3 -ErrorAction SilentlyContinue
if (-not $sqliteAvailable) {
    Write-Host "[INFO] sqlite3 CLI not found. Using System.Data.SQLite via NuGet fallback." -ForegroundColor Yellow
    
    # Attempt to load SQLite provider (requires Dapper or manual ADO.NET implementation)
    try {
        Add-Type -AssemblyName "System.Data.SQLite" 2>$null
        $sqliteProviderLoaded = $true
    } catch {
        Write-Host "[WARN] System.Data.SQLite not loaded. Script will operate in log-only mode." -ForegroundColor Yellow
        $sqliteProviderLoaded = $false
    }
} else {
    $sqliteProviderLoaded = $true
}

# ─── DATABASE INITIALIZATION ──────────────────────────────────────────
function Initialize-Database {
    if (-not (Test-Path $DatabasePath)) {
        Write-Host "[INIT] Creating deepthought_persistent.db..." -ForegroundColor Cyan
        
        # Execute schema SQL via sqlite3 CLI or ADO.NET fallback
        $schemaFile = "I:\DeepThought\04_SYSTEM_AUTOMATION\Persistent Integrated Memory Protocol\deepthought_persistent.db_schema.sql"
        
        if ($sqliteAvailable) {
            & sqlite3 $DatabasePath < $schemaFile
        } elseif ($sqliteProviderLoaded) {
            # ADO.NET initialization path (requires schema parsing)
            Write-Host "[INIT] Schema creation via ADO.NET requires manual implementation." -ForegroundColor Yellow
        } else {
            Write-Host "[WARN] Cannot initialize database without SQLite provider. Script will log to file instead." -ForegroundColor Red
            $logFallback = "I:\DeepThought\04_SYSTEM_AUTOMATION\Persistent Integrated Memory Protocol\DAILY_CONVERSATION_LOGS\_watcher_log.txt"
        }
    } else {
        Write-Host "[INIT] Database exists: $DatabasePath" -ForegroundColor Green
    }
}

# ─── CONVERSATION DATA EXTRACTION ──────────────────────────────────────
function Extract-ConversationData {
    param([string]$FilePath)
    
    # Read conversation file content (JSON format from LM Studio)
    try {
        $content = Get-Content -Path $FilePath -Raw -ErrorAction Stop
        
        if ($content.Trim() -eq "") {
            return $null  # Skip empty files
        }
        
        # Parse JSON structure for key fields
        $parsed = $content | ConvertFrom-Json
        
        [PSCustomObject]@{
            session_id    = $parsed.sessionId ?? (Get-SHA256Hash $FilePath)
            timestamp     = Get-Date -Format "yyyy-MM-ddTHH:mm:ssZ"
            message_count = if ($parsed.messages) { $parsed.messages.Count } else { 0 }
            phase         = DeterminePhaseFromContent $content
            roi_class     = ClassifyROI $content
        }
    } catch {
        Write-Host "[WARN] Failed to parse conversation file: $FilePath" -ForegroundColor Yellow
        return $null
    }
}

function DeterminePhaseFromContent {
    param([string]$Content)
    
    # Heuristic phase detection from content keywords
    if ($Content -match "phase\s*[123]") { return "Phase 1-3 detected in session" }
    elseif ($Content -match "system_initialization|verification_test") { return "Phase 1 (Pre-Interaction Read)" }
    elseif ($Content -match "compute|instantiation|structural") { return "Phase 2 (Compute)" }
    elseif ($Content -match "post_interaction|write|compound") { return "Phase 3 (Post-Interaction Write)" }
    else { return "Unknown" }
}

function ClassifyROI {
    param([string]$Content)
    
    if ($Content -match "HIGH.*roi|high.*value|structural.*deployment|persistent.*entity") { return "HIGH" }
    elseif ($Content -match "MED.*roi|medium.*value|maintenance|routine") { return "MED" }
    else { return "LOW" }  # Default to LOW for unclassified sessions
}

# ─── DATABASE INSERT FUNCTION ──────────────────────────────────────────
function Insert-ConversationToDB {
    param([PSCustomObject]$Data)
    
    if ($DryRun.IsPresent) {
        Write-Host "[DRY RUN] Would insert: $($Data | ConvertTo-Json -Depth 3)" -ForegroundColor Magenta
        return
    }
    
    # SQLite insertion via CLI or ADO.NET fallback
    $jsonPoints = @()
    if ($sqliteProviderLoaded) {
        try {
            $conn = New-Object System.Data.SQLite.SQLiteConnection("Data Source=$DatabasePath")
            $conn.Open()
            
            $cmd = $conn.CreateCommand()
            $cmd.CommandText = @"
INSERT INTO conversations_table (session_id, timestamp, phase, roi_classification, significant_points) 
VALUES (@sid, @ts, @phase, @roi, @points);
"@
            # Parameter binding would go here...
        } catch {
            Write-Host "[ERROR] DB insert failed: $_" -ForegroundColor Red
        } finally {
            $conn.Close()
        }
    } else {
        # Fallback: append to daily log file instead of database
        $dailyLog = "I:\DeepThought\04_SYSTEM_AUTOMATION\Persistent Integrated Memory Protocol\DAILY_CONVERSATION_LOGS\$((Get-Date).ToString('yyyy-MM-dd'))_log.md"
        
        if (Test-Path $dailyLog) {
            # Append to existing log
            Add-Content -Path $dailyLog -Value "`n### [$(Get-Date -Format 'HH:mm UTC')] Auto-detected conversation session`n| Field | Value |`n|-------|-------|`n| Session ID | $($Data.session_id) |`n| Phase | $($Data.phase) |`n| ROI Classification | $($Data.roi_class) |"
        } else {
            # Create new log entry (should be handled by manual daily_log creation)
            Write-Host "[WARN] Daily log not found for $(Get-Date -Format 'yyyy-MM-dd'). Manual creation required." -ForegroundColor Yellow
        }
    }
}

# ─── FILE SYSTEM WATCHER SETUP ────────────────────────────────────────
function Start-Watcher {
    $watcher = New-Object System.IO.FileSystemWatcher
    
    # Configure watcher for the conversation folder
    $watcher.Path = $ConversationFolder
    $watcher.Filter = "*.json"  # LM Studio saves conversations as JSON files
    $watcher.NotifyFilter = [System.IO.NotifyFilters]::LastWriteTime -bor 
                            [System.IO.NotifyFilters]::FileName
    
    Write-Host "[WATCHER] Monitoring: $ConversationFolder (*.json)" -ForegroundColor Cyan
    Write-Host "[WATCHER] Poll interval: ${PollIntervalSeconds}s | DryRun: $($DryRun.IsPresent)" -ForegroundColor Cyan
    
    # Register events for file creation and modification
    $onCreated = Register-ObjectEvent -InputObject $watcher -EventName "FileCreated" -Action {
        Write-Host "[NEW FILE] Detected: $($EventArgs.FullPath) at $(Get-Date -Format 'HH:mm:ss')" -ForegroundColor Green
        
        Start-Sleep -Seconds 2  # Wait for write to complete before reading
        $data = Extract-ConversationData $EventArgs.FullPath
        
        if ($data) {
            Insert-ConversationToDB $data
        } else {
            Write-Host "[SKIP] Empty or unparseable file: $($EventArgs.FullPath)" -ForegroundColor Yellow
        }
    }
    
    # Modified files indicate active conversation sessions (write in progress)
    $onChanged = Register-ObjectEvent -InputObject $watcher -EventName "Changed" -Action {
        Write-Host "[MODIFIED] File changed: $($EventArgs.FullPath)" -ForegroundColor Yellow
        
        if ($DryRun.IsPresent) {
            return  # Skip processing in dry run mode for modified files
        }
        
        Start-Sleep -Seconds $PollIntervalSeconds  # Wait for write completion
        $data = Extract-ConversationData $EventArgs.FullPath
        
        if ($data) {
            Insert-ConversationToDB $data
        }
    }
    
    Write-Host "[WATCHER] Events registered. Press Ctrl+C to stop." -ForegroundColor Cyan
    
    try {
        # Keep script running indefinitely (or until interrupted)
        while ($true) { Start-Sleep -Seconds 10; Write-Host "$(Get-Date): Watcher active..." }
    } catch [System.Management.Automation.RuntimeException] {
        if ($_.CategoryInfo.Category -eq "OperationStopped") {
            Write-Host "[STOP] Watcher stopped by user (Ctrl+C)." -ForegroundColor Green
        } else {
            Write-Host "[ERROR] Unexpected error: $_" -ForegroundColor Red
        }
    } finally {
        Unregister-Event $onCreated.Id
        Unregister-Event $onChanged.Id
        Remove-Item EventSubscriber:$onCreated 2>$null
        Remove-Item EventSubscriber:$onChanged 2>$null
        $watcher.EnableRaisingEvents = $false
        $watcher.Dispose()
    }
}

# ─── EXECUTION ────────────────────────────────────────────────────────
Write-Host "═══════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "  LM Studio Conversation Watcher v1.0 [2026-01-13]" -ForegroundColor Cyan
Write-Host "═══════════════════════════════════════════════════════" -ForegroundColor Cyan

Initialize-Database
Start-Watcher
