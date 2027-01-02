# Prepara los modelos y los datos de simulación para el visor de Omniverse.
param([string]$Blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe')
$ErrorActionPreference = 'Stop'
Push-Location (Split-Path $PSScriptRoot)
try {
    $recursos = 'build/plantasim/recursos'
    New-Item -ItemType Directory -Force "$recursos/maquinas" | Out-Null
    pnpm --dir visor install --frozen-lockfile
    if ($LASTEXITCODE) { throw 'Fallo en pnpm' }
    & "$PSScriptRoot/vegetacion.ps1"
    Copy-Item visor/maquinas.json,visor/implantacion.json,data/cad/estudio/nave.glb.gz $recursos
    Copy-Item data/maquinaria-3d/glb/*.glb.gz "$recursos/maquinas"
    ./scripts/uv.ps1 run --locked $Blender --background data/cad/estudio/TAP-01-R80.blend --python-exit-code 1 --python visor/blender.py
    if ($LASTEXITCODE) { throw 'Fallo al extraer el detalle de Blender' }
    ./scripts/uv.ps1 run --locked --extra cad --group geometria python scripts/simulacion/exportar_piezas.py
    if ($LASTEXITCODE) { throw 'Fallo al teselar las piezas' }
    ./scripts/uv.ps1 run --locked --group geometria python scripts/simulacion/exportar_turno.py --referencia
    if ($LASTEXITCODE) { throw 'Fallo al simular el turno' }
    ./scripts/uv.ps1 run --locked --group geometria python scripts/simulacion/exportar_turno.py --referencia --jornada
    if ($LASTEXITCODE) { throw 'Fallo al reconstruir la jornada' }
    ./scripts/uv.ps1 run --locked --group geometria python scripts/simulacion/exportar_a_pie.py
    if ($LASTEXITCODE) { throw 'Fallo al calcular los caminos a pie' }
    ./scripts/uv.ps1 run --locked --group geometria python scripts/simulacion/exportar_logistica.py
    if ($LASTEXITCODE) { throw 'Fallo al preparar almacenes y patio' }
    & $Blender --background --factory-startup --python-exit-code 1 --python visor/modelos.py
    if ($LASTEXITCODE) { throw 'Fallo al modelar almacenes y patio' }
    & $Blender --background --factory-startup --python-exit-code 1 --python visor/personajes.py
    if ($LASTEXITCODE) { throw 'Fallo al preparar los personajes' }
    pnpm --dir visor test
    if ($LASTEXITCODE) { throw 'Fallo en las pruebas del visor' }
    Write-Output (Resolve-Path $recursos).Path
} finally {
    Pop-Location
}
