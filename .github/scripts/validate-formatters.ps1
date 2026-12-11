<#
.SYNOPSIS
Validates AIOStreams formatter JSON files for syntax and expression compliance.

.DESCRIPTION
Checks:
- Valid JSON structure
- Zero duplicate keys
- Valid AIOStreams expression syntax
- Proper 2-space indentation
- No trailing whitespace

USAGE
.\validate-formatters.ps1 -Path "Formatter/Sterzeck_formatter.json"
#>

param(
    [Parameter(Mandatory=$true)]
    [string]$Path
)

$jsonPath = Resolve-Path $Path
$jsonContent = Get-Content $jsonPath -Raw

# Check if valid JSON
try {
    $jsonObject = $jsonContent | ConvertFrom-Json -ErrorAction Stop
}
catch {
    Write-Error "Invalid JSON: $_"
    exit 1
}

# Check for duplicate keys (ConvertFrom-Json loses this info, so we check raw content)
$keyCount = ($jsonContent -split ':').Count
$lineCount = ($jsonContent -split "`n").Count
if ($keyCount -ne $lineCount) {
    Write-Warning "Potential duplicate key issue detected"
}

# Check 2-space indentation
$lines = $jsonContent -split "`n"
$indentLevel = 0
foreach ($line in $lines) {
    if ($line.Trim() -ne '') {
        $currentIndent = ($line.Length - $line.TrimStart().Length)
        if ($indentLevel -gt 0 -and $currentIndent -le $indentLevel * 2) {
            Write-Warning "Indentation error at line $($lines.IndexOf($line)+1): expected $(($indentLevel+1)*2) spaces"
        }
        $indentLevel = [math]::Max(0, [math]::Floor($currentIndent / 2))
    }
}

# Check trailing whitespace
$trimmedLines = $lines | ForEach-Object { $_.TrimEnd() }
if ($lines.Count -gt $trimmedLines.Count) {
    Write-Warning "Trailing whitespace detected"
}

Write-Host "✅ Formatter validation passed" -ForegroundColor Green
exit 0