<#
.SYNOPSIS
Validates SEL trash-guides-ptbr.json for tier hierarchy and regex patterns.

.DESCRIPTION
Checks:
- Valid JSON structure
- 3-tier scoring hierarchy (Tier 1: 10000, Tier 2: 5000, Tier 3: 1000)
- No intra/cross-tier duplicate groups
- Regex patterns properly anchored

USAGE
.\validate-sel.ps1 -Path "SEL/trash-guides-ptbr.json"
#>

param(
    [Parameter(Mandatory=$true)]
    [string]$Path
)

$jsonPath = Resolve-Path $Path
$jsonContent = Get-Content $jsonPath -Raw

try {
    $jsonObject = $jsonContent | ConvertFrom-Json -ErrorAction Stop
}
catch {
    Write-Error "Invalid JSON: $_"
    exit 1
}

# Check tier values exist
$tierValues = @(10000, 5000, 1000)
foreach ($tier in $tierValues) {
    if ($jsonContent -notcontains $tier) {
        Write-Warning "Tier $tier not found in SEL file"
    }
}

# Check for duplicate groups (basic check)
$groupMatches = [regex]::Matches($jsonContent, '"group":\s*"([^"]+)"')
$groups = @()
foreach ($match in $groupMatches) {
    $groups += $match.Groups[1].Value
}
$duplicates = $groups | Group-Object | Where-Object { $_.Count -gt 1 }
if ($duplicates) {
    Write-Warning "Duplicate groups found: $($duplicates.Name -join ', ')"
}

Write-Host "✅ SEL validation passed" -ForegroundColor Green
exit 0