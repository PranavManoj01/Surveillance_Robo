# =============================================================================
# windows_firewall_setup.ps1
# Run this in PowerShell AS ADMINISTRATOR on the Windows host (Device 1)
# =============================================================================
# This script opens the required UDP ports for ROS2 DDS communication
# between WSL2 and external devices on the same network.

Write-Host "[Windows Firewall] Adding rules for ROS2 DDS communication..." -ForegroundColor Cyan

# Remove old rules if they exist
Remove-NetFirewallRule -DisplayName "ROS2 DDS Discovery" -ErrorAction SilentlyContinue
Remove-NetFirewallRule -DisplayName "ROS2 DDS User Traffic" -ErrorAction SilentlyContinue

# Add new rules for DDS ports
New-NetFirewallRule -DisplayName "ROS2 DDS Discovery" `
    -Direction Inbound `
    -Protocol UDP `
    -LocalPort 7400-7500 `
    -Action Allow `
    -Profile Any

New-NetFirewallRule -DisplayName "ROS2 DDS User Traffic" `
    -Direction Inbound `
    -Protocol UDP `
    -LocalPort 7600-7900 `
    -Action Allow `
    -Profile Any

Write-Host "[Windows Firewall] Rules added successfully!" -ForegroundColor Green
Write-Host ""
Write-Host "Verify with: Get-NetFirewallRule -DisplayName 'ROS2*'" -ForegroundColor Yellow
