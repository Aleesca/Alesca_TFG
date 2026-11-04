$ErrorActionPreference = 'Stop'

& (Join-Path $PSScriptRoot 'uv.ps1') run --locked python scripts/buscar_contexto.py --actualizar
exit $LASTEXITCODE
