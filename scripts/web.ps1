$ErrorActionPreference = 'Stop'

$repoRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..')).Path
$webDir = Join-Path $repoRoot 'web'

if (-not (Get-Command pnpm -ErrorAction SilentlyContinue)) {
    throw 'Se requiere pnpm instalado en el sistema.'
}

if (-not (Test-Path -LiteralPath (Join-Path $webDir 'node_modules'))) {
    & pnpm --dir $webDir install --frozen-lockfile
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}

$modo = if ($args.Length -gt 0) { $args[0] } else { 'dev' }
$resto = if ($args.Length -gt 1) { $args[1..($args.Length - 1)] } else { @() }

switch ($modo) {
    'dev' {
        & pnpm --dir $webDir exec astro dev --open @resto
    }
    'completo' {
        & pnpm --dir $webDir exec astro dev --open /completo @resto
    }
    'preview' {
        & pnpm --dir $webDir run build
        if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
        & pnpm --dir $webDir exec astro preview --open @resto
    }
    'verify' {
        & pnpm --dir $webDir run verify
    }
    'build' {
        & pnpm --dir $webDir run build
    }
    default {
        Write-Error 'Uso: .\scripts\web.ps1 [dev|completo|preview|build|verify]'
        exit 2
    }
}

exit $LASTEXITCODE
