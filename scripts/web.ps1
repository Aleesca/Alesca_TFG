$ErrorActionPreference = 'Stop'

$repoRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..')).Path
$sourceWebDir = Join-Path $repoRoot 'web'

$modo = if ($args.Length -gt 0) { [string]$args[0] } else { 'dev' }
$port = $null

if ($modo -notin @('dev', 'preview', 'build', 'verify', 'lint', 'format')) {
    Write-Error 'Uso: .\scripts\web.ps1 [dev|preview|build|verify|lint|format] [--port <1024-65535>]'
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
        Write-Error 'Uso: .\scripts\web.ps1 [dev|preview|build|verify|lint|format] [--port <1024-65535>]'
        exit 2
    }
}

if (-not (Get-Command pnpm -ErrorAction SilentlyContinue)) {
    throw 'Se requiere pnpm instalado en el sistema.'
}

# Keep pnpm's links on the local filesystem. Each repository gets its own cache.
$sha = [System.Security.Cryptography.SHA256]::Create()
try {
    $bytes = [System.Text.Encoding]::UTF8.GetBytes($repoRoot.ToLowerInvariant())
    $key = [BitConverter]::ToString($sha.ComputeHash($bytes)).Replace('-', '').Substring(0, 20)
} finally { $sha.Dispose() }
$cacheRoot = Join-Path $env:LOCALAPPDATA "TFG-web-cache\$key"
$webDir = Join-Path $cacheRoot 'web'
New-Item -ItemType Directory -Path $webDir -Force | Out-Null
& robocopy $sourceWebDir $webDir /MIR /XD node_modules .astro dist /XF '*.log' /R:2 /W:1 /NFL /NDL /NJH /NJS /NP
if ($LASTEXITCODE -ge 8) { throw "No se pudo actualizar la copia local de la web (robocopy: $LASTEXITCODE)." }
Copy-Item -Path (Join-Path $repoRoot '.oxlintrc.json'), (Join-Path $repoRoot '.oxfmtrc.json') -Destination $cacheRoot -Force
$env:TFG_REPO_ROOT = $repoRoot
& pnpm --dir $webDir install --frozen-lockfile
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

$portArgs = @()
if ($null -ne $port) {
    $portArgs = @('--port', $port)
}

switch ($modo) {
    'dev' {
        & pnpm --dir $webDir exec astro dev --host 127.0.0.1 --open @portArgs
    }
    'preview' {
        & pnpm --dir $webDir run build
        if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
        & pnpm --dir $webDir exec astro preview --host 127.0.0.1 --open @portArgs
    }
    'lint' {
        & pnpm --dir $webDir run lint
    }
    'format' {
        Push-Location $repoRoot
        try {
            & (Join-Path $webDir 'node_modules\.bin\oxfmt.cmd') --threads=1 --write .
        } finally { Pop-Location }
    }
    'verify' {
        & pnpm --dir $webDir run lint
        if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
        Push-Location $repoRoot
        try {
            & (Join-Path $webDir 'node_modules\.bin\oxfmt.cmd') --threads=1 --check .
        } finally { Pop-Location }
        if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
        & pnpm --dir $webDir run verify
    }
    'build' {
        & pnpm --dir $webDir run build
    }
}

exit $LASTEXITCODE
