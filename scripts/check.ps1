[CmdletBinding()]
param()

$ErrorActionPreference = "Stop"
$repoRoot = Split-Path -Parent $PSScriptRoot
$projectPython = Join-Path $repoRoot ".conda\python.exe"

if (Test-Path -LiteralPath $projectPython) {
    $pythonCommand = $projectPython
} else {
    $systemPython = Get-Command python -ErrorAction SilentlyContinue
    if ($null -eq $systemPython) {
        throw "Python was not found. Expected canonical interpreter: $projectPython"
    }
    $pythonCommand = $systemPython.Source
    Write-Warning "Canonical interpreter is absent; using existing bootstrap interpreter: $pythonCommand"
}

& $pythonCommand (Join-Path $repoRoot "tools\check_repo.py")
if ($LASTEXITCODE -ne 0) {
    exit $LASTEXITCODE
}

& $pythonCommand -m unittest discover -s (Join-Path $repoRoot "tests") -p "test_*.py"
exit $LASTEXITCODE
