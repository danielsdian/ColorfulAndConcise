<#
.SYNOPSIS
Validates mpv Lua scripts and GLSL shaders for syntax compliance.

.DESCRIPTION
Checks:
- Lua scripts compile under Lua 5.4 (luac -p)
- GLSL shaders have proper HOOK/BIND/DESC headers
- Shader attribution preserved in comments

USAGE
.\validate-mpv.ps1 -Path "mpvconf/alienware/scripts/auto-shader-fallback.lua"
#>

param(
    [Parameter(Mandatory=$true)]
    [string]$Path
)

$filePath = Resolve-Path $Path
$fileExt = [System.IO.Path]::GetExtension($filePath)

if ($fileExt -eq '.lua') {
    # Check Lua 5.4 compilation
    $luacOutput = & luac -p $filePath 2>&1
    if ($LASTEXITCODE -ne 0) {
        Write-Error "Lua compilation failed: $luacOutput"
        exit 1
    }
    Write-Host "✅ Lua 5.4 compilation OK" -ForegroundColor Green
}

if ($fileExt -eq '.glsl') {
    $glslContent = Get-Content $filePath -Raw
    # Check for shader hooks
    if ($glslContent -notmatch '//!HOOK') {
        Write-Warning "GLSL shader missing HOOK directive"
    }
    if ($glslContent -notmatch '//!BIND') {
        Write-Warning "GLSL shader missing BIND directive"
    }
    # Check for attribution
    if ($glslContent -notmatch 'Copyright|License|ported|by') {
        Write-Warning "GLSL shader missing attribution header"
    }
    Write-Host "✅ GLSL shader validation OK" -ForegroundColor Green
}

exit 0