# Keep the laptop-side demo links alive: the admin SSH tunnel and the judge relay.
#
#   .\scripts\rpi5\demo_links.ps1 -Part tunnel   # Pi /operator -> http://127.0.0.1:18081
#   .\scripts\rpi5\demo_links.ps1 -Part relay    # copy the ingest token to the clipboard first
#
# Each part restarts its process after any exit. The relay token is read from the clipboard
# once, the clipboard is cleared, and the token lives only in this window's environment.
param(
    [Parameter(Mandatory = $true)][ValidateSet('tunnel', 'relay')][string]$Part,
    [string]$PiHost = 'gonogo-pi-wifi',
    [int]$LocalPort = 18081,
    [string]$Target = 'https://gonogo-judge.vercel.app/api/publish',
    [string]$Python = ''
)

$repo = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)

if ($Part -eq 'tunnel') {
    $Host.UI.RawUI.WindowTitle = 'GoNoGo Admin Tunnel'
    while ($true) {
        Write-Host "$(Get-Date -Format HH:mm:ss) tunnel start $PiHost -> 127.0.0.1:$LocalPort"
        # Keep-alives make a dead Wi-Fi path fail within ~15 s instead of hanging silently.
        ssh -N -o BatchMode=yes -o ExitOnForwardFailure=yes `
            -o ServerAliveInterval=5 -o ServerAliveCountMax=3 -o ConnectTimeout=8 `
            -L "${LocalPort}:127.0.0.1:8081" $PiHost
        Write-Host "$(Get-Date -Format HH:mm:ss) tunnel exited ($LASTEXITCODE); retry in 3 s"
        Start-Sleep -Seconds 3
    }
}

$Host.UI.RawUI.WindowTitle = 'GoNoGo Judge Relay'
if (-not $Python) {
    $Python = @("$repo\.conda\python.exe", "$env:USERPROFILE\anaconda3\python.exe") |
        Where-Object { Test-Path $_ } | Select-Object -First 1
    if (-not $Python) { $Python = 'python' }
}
if (-not $env:GONOGO_JUDGE_INGEST_TOKEN) {
    $env:GONOGO_JUDGE_INGEST_TOKEN = (Get-Clipboard -Raw).Trim()
    Set-Clipboard -Value ' '
}
if ($env:GONOGO_JUDGE_INGEST_TOKEN.Length -lt 24) {
    Remove-Item Env:GONOGO_JUDGE_INGEST_TOKEN -ErrorAction SilentlyContinue
    throw 'Copy the judge ingest token to the clipboard, then run again.'
}
try {
    Set-Location $repo
    while ($true) {
        & $Python scripts\rpi5\judge_relay.py --source "http://127.0.0.1:$LocalPort" --target $Target
        Write-Host "$(Get-Date -Format HH:mm:ss) relay exited ($LASTEXITCODE); restart in 3 s (Ctrl+C to stop)"
        Start-Sleep -Seconds 3
    }
} finally {
    Remove-Item Env:GONOGO_JUDGE_INGEST_TOKEN -ErrorAction SilentlyContinue
}
