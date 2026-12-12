<#
.SYNOPSIS
Runs the repository validation (same checks as CI).

.DESCRIPTION
Thin wrapper around .github/scripts/validate.py, the single source of truth
used by .github/workflows/validate.yml. All arguments are forwarded, e.g.:

  pwsh -File .\.github\scripts\validate-all.ps1
  pwsh -File .\.github\scripts\validate-all.ps1 formatters sel
  pwsh -File .\.github\scripts\validate-all.ps1 external-links
  pwsh -File .\.github\scripts\validate-all.ps1 --list
#>

$ErrorActionPreference = "Stop"
$script = Join-Path $PSScriptRoot "validate.py"

$python = $null
foreach ($candidate in @("py", "python3", "python")) {
    if (Get-Command $candidate -ErrorAction SilentlyContinue) { $python = $candidate; break }
}
if (-not $python) {
    Write-Error "Python 3 not found. Install it from https://www.python.org/downloads/ and re-run."
    exit 1
}

if ($python -eq "py") {
    & py -3 $script @args
} else {
    & $python $script @args
}
exit $LASTEXITCODE
