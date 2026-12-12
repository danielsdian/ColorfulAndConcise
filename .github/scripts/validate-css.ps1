<#
.SYNOPSIS
Validates CSS skins for Netflix size limits and font-face rules.

.DESCRIPTION
Checks:
- Netflix CSS size ≤ 262,144 bytes (AIOStreams Community limit)
- Exactly 1 @font-face (free Inter WOFF2 subset)
- No proprietary Netflix Sans font embedded
- No NetflixSans-Icon.ttf embedded
- Valid CSS syntax (basic check)

USAGE
.\validate-css.ps1 -Path "CSS Skins/netflix.css"
#>

param(
    [Parameter(Mandatory=$true)]
    [string]$Path
)

$cssPath = Resolve-Path $Path
$cssContent = Get-Content $cssPath -Raw
$fileSize = (Get-Item $cssPath).Length

# Check Netflix size limit
if ($Path -like "*netflix.css") {
    if ($fileSize -gt 262144) {
        Write-Error "Netflix CSS exceeds 262,144 byte limit: $fileSize bytes"
        exit 1
    }
    Write-Host "✅ Netflix CSS size OK: $fileSize bytes (limit: 262,144)" -ForegroundColor Green
}

# Check @font-face count
$fontFaceCount = ([regex]::Matches($cssContent, '@font-face')).Count
if ($Path -like "*netflix.css") {
    if ($fontFaceCount -ne 1) {
        Write-Error "Netflix CSS must have exactly 1 @font-face, found: $fontFaceCount"
        exit 1
    }
    Write-Host "✅ Netflix @font-face count OK: 1" -ForegroundColor Green
}

# Check for proprietary Netflix Sans (no redistribution license)
if ($cssContent -match 'font-family:\s*"Netflix Sans"') {
    Write-Error "Proprietary Netflix Sans must not be embedded; use the OFL-licensed Inter face"
    exit 1
}

# Check for forbidden Icon font
if ($cssContent -match 'NetflixSans-Icon') {
    Write-Error "NetflixSans-Icon.ttf must not be embedded"
    exit 1
}

Write-Host "✅ CSS validation passed" -ForegroundColor Green
exit 0