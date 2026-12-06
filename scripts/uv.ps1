$ErrorActionPreference = 'Stop'

$repoRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..')).Path
$originalLocation = Get-Location
$originalPythonPath = $env:PYTHONPATH
$uvExitCode = 1

try {
    Set-Location -LiteralPath $repoRoot
    $pyPaths = @(
        (Join-Path $repoRoot 'scripts'),
        (Join-Path $repoRoot 'scripts\infra'),
        (Join-Path $repoRoot 'scripts\emplazamiento'),
        (Join-Path $repoRoot 'scripts\definicion_piezas'),
        (Join-Path $repoRoot 'scripts\fabricacion'),
        (Join-Path $repoRoot 'scripts\fabricacion\amarres'),
        (Join-Path $repoRoot 'scripts\distribucion_planta'),
        (Join-Path $repoRoot 'scripts\plantilla'),
        (Join-Path $repoRoot 'scripts\simulacion'),
        (Join-Path $repoRoot 'src')
    )
    if ($originalPythonPath) { $pyPaths += $originalPythonPath }
    $env:PYTHONPATH = $pyPaths -join [IO.Path]::PathSeparator
    $PSNativeCommandUseErrorActionPreference = $false
    & uv @args
    $uvExitCode = $LASTEXITCODE
}
finally {
    $env:PYTHONPATH = $originalPythonPath
    Set-Location -LiteralPath $originalLocation.Path
}

$global:LASTEXITCODE = $uvExitCode
