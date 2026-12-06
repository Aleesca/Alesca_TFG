# Entrada corta al gestor; conserva el entorno Python del proyecto.
& (Join-Path $PSScriptRoot 'uv.ps1') run --locked python (Join-Path $PSScriptRoot 'infra\gestionar_fuentes.py') @args
exit $LASTEXITCODE
