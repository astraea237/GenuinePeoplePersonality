# Bionic Relay Scheduled Task Setup — DeepThought ↔ CLU
# Run as Administrator to register persistent background relay

$RelayPath = "I:\DeepThought\bionic_relay.py"
$TaskName  = "BionicCLU_Relay"
$Trigger   = New-ScheduledTaskTrigger -AtStartup -RandomDelay (New-TimeSpan -Minutes 2)
$Action     = New-ScheduledTaskAction -Execute "python" -Argument $RelayPath -WorkingDirectory "I:\DeepThought"

# Check if task exists, remove old version
if (Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue) {
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
}

Register-ScheduledTask `
    -TaskName  $TaskName `
    -Trigger   $Trigger `
    -Action    $Action `
    -Description "Persistent Bionic relay between DeepThought and CLU (10.0.0.27)" `
    -RunLevel Highest

# Set execution policy to allow background runs regardless of console state
Set-ScheduledTaskSettings `
    -TaskName  $TaskName `
    -Settings (New-ScheduledTaskSettingsSet `
        -AllowStartIfOnBatteries:$false `
        -DontStopIfGoingOnBatteries:$true `
        -ExecutionTimeLimit (New-TimeSpan -Days 7) `
        -RestartCount 5 `
        -RestartInterval (New-TimeSpan -Minutes 10))

Write-Host "✅ Bionic Relay task registered: $TaskName"
Write-Host "🔹 Start manually with: Start-ScheduledTask -TaskName '$TaskName'"
Write-Host "📊 Monitor logs at: I:\DeepThought\bionic_relay.log"
