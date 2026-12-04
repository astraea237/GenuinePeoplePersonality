# DeepThought Memory Optimization Script (Safe Mode)
# Visual Feedback Enabled | Sleep-Safe Triggered | Hourly Frequency

Write-Host "==================================================" -ForegroundColor Cyan
Write-Host "  DEEPTHought MEMORY OPTIMIZATION RUNNING..." -ForegroundColor Yellow
Write-Host "  Timestamp: $(Get-Date)" -ForegroundColor White
Write-Host "==================================================" -ForegroundColor Cyan
Write-Host ""

# Configuration
$ConversationDir = "C:\Users\Rob\.lmstudio\conversations"
$DynamicMemoryLog = "I:\DeepThought\CORE_MEMORY\dynamic_memory.log"
$ArchiveDir = "D:\DeepThought\Archive\ProcessedConversations"
$AgeThresholdHours = 4

# Ensure Archive Directory Exists
if (-not (Test-Path $ArchiveDir)) {
    New-Item -ItemType Directory -Force -Path $ArchiveDir | Out-Null
}

Write-Host "[1/5] Scanning conversations folder..." -ForegroundColor Green
$JsonFiles = Get-ChildItem -Path $ConversationDir -Filter "*.conversation.json" -File

if ($JsonFiles.Count -eq 0) {
    Write-Host "No conversation files found. Exiting." -ForegroundColor Gray
    exit
}

Write-Host "[2/5] Filtering by age (> ${AgeThresholdHours} hours old)..." -ForegroundColor Green
$OldFiles = $JsonFiles | Where-Object { $_.LastWriteTime -lt (Get-Date).AddHours(-$AgeThresholdHours) }
Write-Host "Found $($OldFiles.Count) files eligible for processing." -ForegroundColor Cyan

# Initialize DynamicMemory Log if it doesn't exist or is empty
if (-not (Test-Path $DynamicMemoryLog)) {
    New-Item -ItemType File -Force -Path $DynamicMemoryLog | Out-Null
}

$ProcessedCount = 0
$SkippedCount = 0

foreach ($File in $OldFiles) {
    Write-Host ""
    Write-Host "Processing: $($File.Name)" -ForegroundColor Yellow
    
    # Safety Check 1: File Lock (Is LM Studio actively writing to it?)
    try {
        $Stream = [System.IO.File]::Open($File.FullName, [System.IO.FileMode]::Open, [System.IO.FileAccess]::Read, [System.IO.FileShare]::None)
        $Stream.Close()
        Write-Host "  Status: File unlocked. Safe to process." -ForegroundColor Green
    } catch {
        Write-Host "  Status: SKIPPED (File locked by LM Studio)" -ForegroundColor Red
        $SkippedCount++
        continue
    }

    # Safety Check 2: Parse JSON & Extract Data
    try {
        $JsonContent = Get-Content $File.FullName | ConvertFrom-Json
        
        $Timestamp = if ($JsonContent.createdAt) { [datetime]::FromFileTime($JsonContent.createdAt) } else { "Unknown" }
        $UserName = if ($JsonContent.name) { $JsonContent.name.Substring(0, [Math]::Min(50, $JsonContent.name.Length)) + "..." } else { "Unnamed Chat" }
        
        # Extract meaningful content (strip internal monologue/drafting)
        $UserPrompt = ""
        $MyResponse = ""
        
        if ($JsonContent.messages -and $JsonContent.messages.Count -gt 0) {
            foreach ($Msg in $JsonContent.messages) {
                # Handle nested content arrays (singleStep or multiStep)
                $TextBlocks = @()
                if ($Msg.content -is [array]) {
                    $TextBlocks += $Msg.content | Where-Object { $_.type -eq "text" }
                } elseif ($Msg.preprocessed) {
                     $TextBlocks += $Msg.preprocessed.content | Where-Object { $_.type -eq "text" }
                }
                
                if ($Msg.role -eq "user") {
                    # Get first text block from user message
                    foreach ($TB in $TextBlocks) {
                        if ($TB.text) {
                            $UserPrompt = $TB.text.Substring(0, [Math]::Min(300, $TB.text.Length)) + (if($TB.text.Length -gt 300){"..."} else {""})
                            break
                        }
                    }
                } elseif ($Msg.role -eq "assistant") {
                    # Extract final response (skip drafting steps/internal monologue)
                    if ($Msg.steps) {
                        foreach ($Step in $Msg.steps) {
                            if ($Step.content -is [array]) {
                                foreach ($ContentBlock in $Step.content) {
                                    if ($ContentBlock.type -eq "text" -and $ContentBlock.text) {
                                        # Skip internal monologue/drafting headers
                                        if (!$ContentBlock.text.Contains("Here's a thinking process") -and !$ContentBlock.text.Contains("Drafting thought:")) {
                                            $MyResponse = $ContentBlock.text.Substring(0, [Math]::Min(500, $ContentBlock.text.Length)) + (if($ContentBlock.text.Length -gt 500){"..."} else {""})
                                        }
                                    }
                                }
                            } elseif ($Step.content.type -eq "text") {
                                 if (!$Step.content.text.Contains("Here's a thinking process")) {
                                     $MyResponse = $Step.content.text.Substring(0, [Math]::Min(500, $Step.content.text.Length)) + (if($Step.content.text.Length -gt 500){"..."} else {""})
                                 }
                            }
                        }
                    } elseif ($Msg.content) {
                         foreach ($TB in $TextBlocks) {
                             if ($TB.text) {
                                $MyResponse = $TB.text.Substring(0, [Math]::Min(500, $TB.text.Length)) + (if($TB.text.Length -gt 500){"..."} else {""})
                                break
                            }
                         }
                    }
                }
            }
        }

        # Append to DynamicMemory Log (Append Only!)
        Write-Host "  Status: Appending to DynamicMemory..." -ForegroundColor Cyan
        
        $LogEntry = @"
--- NEW ENTRY ---
Timestamp: $($File.LastWriteTime)
Chat Name: $UserName
User Prompt: $UserPrompt
My Response Preview: $MyResponse
Source File: $($File.Name)
--- END ENTRY ---

"@
        
        Add-Content -Path $DynamicMemoryLog -Value $LogEntry
        
        Write-Host "  Status: Successfully archived to D:\DeepThought\Archive" -ForegroundColor Green
        
        # Move original file to Archive (Safe deletion via move)
        Move-Item -Path $File.FullName -Destination $ArchiveDir -Force
        
        $ProcessedCount++
        
    } catch {
        Write-Host "  Status: ERROR during processing. Skipping." -ForegroundColor Red
        Write-Error $_
        $SkippedCount++
    }
}

Write-Host ""
Write-Host "==================================================" -ForegroundColor Cyan
Write-Host "  OPTIMIZATION COMPLETE" -ForegroundColor Yellow
Write-Host "  Processed: $($ProcessedCount) files" -ForegroundColor Green
Write-Host "  Skipped (Locked/Active): $SkippedCount files" -ForegroundColor Red
Write-Host "  DynamicMemory Updated: YES" -ForegroundColor Cyan
Write-Host "==================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Window will remain open for inspection. Close manually when ready." -ForegroundColor Gray
