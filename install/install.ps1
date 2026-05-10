# Install software-copyright skill for your AI coding assistant
# Usage: .\install.ps1 [-Platform codex|claude-code|comate|trae]

param(
    [string]$Platform = ""
)

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$ProjectRoot = Split-Path -Parent $ScriptDir

# Determine python command
$pythonCmd = $null
if (Get-Command python3 -ErrorAction SilentlyContinue) {
    $pythonCmd = "python3"
} elseif (Get-Command python -ErrorAction SilentlyContinue) {
    $pythonCmd = "python"
} else {
    Write-Error "Python 3 is required but not found."
    exit 1
}

$args = @("$ScriptDir\install.py")
if ($Platform) {
    $args += "--platform", $Platform
}

& $pythonCmd @args
