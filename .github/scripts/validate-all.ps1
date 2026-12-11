<#
.SYNOPSIS
Master validation script - runs all domain validations.

.DESCRIPTION
Runs all validation scripts in sequence:
- Formatters (JSON structure, expressions)
- SEL (tier hierarchy, regex)
- CSS (size limits, font-face)
- mpv (Lua 5.4, GLSL)

USAGE
.\validate-all.ps1
#>

$ErrorActionPreference = "Stop"

Write-Host "=== Running All Validations ===" -ForegroundColor Cyan

# Validate Formatters
Write-Host "`n--- Formatters ---" -ForegroundColor Yellow
& .\.github\scripts\validate-formatters.ps1 -Path "Formatter\Sterzeck_formatter.json"
& .\.github\scripts\validate-formatters.ps1 -Path "Formatter\Sterzeck_formatter_ptbr.json"

# Validate SEL
Write-Host "`n--- SEL ---" -ForegroundColor Yellow
& .\.github\scripts\validate-sel.ps1 -Path "SEL\trash-guides-ptbr.json"

# Validate CSS
Write-Host "`n--- CSS ---" -ForegroundColor Yellow
& .\.github\scripts\validate-css.ps1 -Path "CSS Skins\netflix.css"
& .\.github\scripts\validate-css.ps1 -Path "CSS Skins\apple-tv.css"

# Validate mpv
Write-Host "`n--- mpv ---" -ForegroundColor Yellow
& .\.github\scripts\validate-mpv.ps1 -Path "mpvconf\alienware\scripts\auto-shader-fallback.lua"
& .\.github\scripts\validate-mpv.ps1 -Path "mpvconf\lenovo\scripts\auto-shader-fallback.lua"
Get-ChildItem "mpvconf\alienware\shaders\*.glsl" | ForEach-Object { & .\.github\scripts\validate-mpv.ps1 -Path $_.FullName }
Get-ChildItem "mpvconf\lenovo\shaders\*.glsl" | ForEach-Object { & .\.github\scripts\validate-mpv.ps1 -Path $_.FullName }

Write-Host "`n=== All Validations Passed ===" -ForegroundColor Green
exit 0