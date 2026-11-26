$ErrorActionPreference = 'Stop'

$repoRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..')).Path
$webDir = Join-Path $repoRoot 'web'

$modo = if ($args.Length -gt 0) { [string]$args[0] } else { 'dev' }
$port = $null

if ($modo -notin @('dev', 'completo', 'preview', 'build', 'verify')) {
    Write-Error 'Uso: .\scripts\web.ps1 [dev|completo|preview|build|verify] [--port <1024-65535>]'
    exit 2
}

$i = 1
while ($i -lt $args.Length) {
    if ([string]$args[$i] -eq '--port' -and ($i + 1) -lt $args.Length) {
        $candidato = [string]$args[$i + 1]
        if ($candidato -notmatch '^[0-9]+$' -or [int]$candidato -lt 1024 -or [int]$candidato -gt 65535) {
            Write-Error 'Error: --port requiere un número entre 1024 y 65535.'
            exit 2
        }
        $port = $candidato
        $i += 2
    }
    else {
        Write-Error 'Uso: .\scripts\web.ps1 [dev|completo|preview|build|verify] [--port <1024-65535>]'
        exit 2
    }
}

if (-not (Get-Command pnpm -ErrorAction SilentlyContinue)) {
    throw 'Se requiere pnpm instalado en el sistema.'
}

if (-not (Test-Path -LiteralPath (Join-Path $webDir 'node_modules'))) {
    & pnpm --dir $webDir install --frozen-lockfile
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}

$portArgs = @()
if ($null -ne $port) {
    $portArgs = @('--port', $port)
}

switch ($modo) {
    'dev' {
        & pnpm --dir $webDir exec astro dev --host 127.0.0.1 --open @portArgs
    }
    'completo' {
        & pnpm --dir $webDir exec astro dev --host 127.0.0.1 --open /completo @portArgs
    }
    'preview' {
        & pnpm --dir $webDir run build
        if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
        & pnpm --dir $webDir exec astro preview --host 127.0.0.1 --open @portArgs
    }
    'verify' {
        & pnpm --dir $webDir run verify
    }
    'build' {
        & pnpm --dir $webDir run build
    }
}

exit $LASTEXITCODE
