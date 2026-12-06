$ErrorActionPreference = 'Stop'

& (Join-Path $PSScriptRoot 'uv.ps1') run --locked python scripts/infra/buscar_contexto.py --actualizar
exit $LASTEXITCODE
