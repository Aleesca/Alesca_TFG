# Abre el simulador en Omniverse. Con -Comprobar contrasta su escena con la aplicación y con -Video graba un vídeo.
param(
    [string]$Kit = 'C:\Omniverse\kit-app-template\_build\windows-x86_64\release',
    [switch]$Comprobar,
    [switch]$Fluidez,
    [switch]$SinNativo,
    [string]$Video,
    [string]$Archivo,
    [ValidateSet('recorrido', 'planta', 'plano', 'foco', 'pieza', 'baja', 'oficina2', 'oficina3', 'recepcion', 'expedicion', 'pasillo', 'patio', 'aparcamiento', 'entrada', 'porteria', 'metrologia', 'limpieza', 'fluidos', 'residuos', 'utillaje', 'taller')]
    [string]$Vista = 'recorrido',
    [int]$Puesto = -1,
    [double]$Desde = -1,
    [double]$Hasta = -1,
    [double]$Velocidad = 120
)
$ErrorActionPreference = 'Stop'
$raiz = Split-Path $PSScriptRoot
$carpeta = "$raiz/build/plantasim/omniverse"
if (!(Test-Path "$Kit/kit/kit.exe")) { throw "No está Kit en $Kit. Indica su carpeta con -Kit" }
foreach ($programa in @('node', 'pnpm') + $(if ($Video) { 'ffmpeg' })) {
    if (!(Get-Command $programa -ErrorAction Ignore)) { throw "No se encuentra $programa. Instálalo y vuelve a abrir la terminal" }
}
if (!(Test-Path "$raiz/build/plantasim/recursos/jornada.jsonl.gz")) { throw 'Prepara antes los recursos con visor/recursos.ps1' }
New-Item -ItemType Directory -Force $carpeta | Out-Null

pnpm --dir $PSScriptRoot build
if ($LASTEXITCODE) { throw 'Fallo al compilar el simulador' }

if ($Fluidez -and ($Comprobar -or $Video)) { throw 'Usa -Fluidez por separado' }
if ($Comprobar -and $Archivo) { throw 'La comprobación usa siempre la jornada y no admite -Archivo' }
$orden = @("$PSScriptRoot/kit/plantasim.kit")
$modulo = "$raiz/build/plantasim/nativo/_matrices.pyd"
if (!$SinNativo -and (Test-Path $modulo)) {
    $orden += "--/plantasim/matrices=$modulo"
}
$orden += 'extscache', 'kit/exts', 'kit/extscore' | ForEach-Object { '--ext-folder', "$Kit/$_" }
if ($Archivo) { $orden += "--/plantasim/archivo=$((Resolve-Path $Archivo).Path)" }
if ($Comprobar) {
    $orden += '--no-window', "--/plantasim/medir=$carpeta/medidas.json"
} elseif ($Fluidez) {
    $orden += '--no-window', "--/plantasim/fluidez=$carpeta/fluidez.json"
} elseif ($Video) {
    $ruta = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Video)
    $orden += '--no-window', "--/plantasim/video=$ruta", "--/plantasim/vista=$Vista"
    $cultura = [Globalization.CultureInfo]::InvariantCulture
    $orden += "--/plantasim/velocidad=$($Velocidad.ToString($cultura))"
    if ($Puesto -ge 0) { $orden += "--/plantasim/puesto=$Puesto" }
    if ($Desde -ge 0) { $orden += "--/plantasim/desde=$($Desde.ToString($cultura))" }
    if ($Hasta -ge 0) { $orden += "--/plantasim/hasta=$($Hasta.ToString($cultura))" }
}
& "$Kit/kit/kit.exe" @orden > "$carpeta/kit.txt"
if ($LASTEXITCODE) { throw "Fallo en Omniverse. Consulta $carpeta/kit.txt" }
if ($Comprobar) {
    node "$PSScriptRoot/contrastar_omniverse.mjs" "$carpeta/medidas.json"
    if ($LASTEXITCODE) { throw 'Omniverse no coincide con la aplicación' }
}
if ($Video) { Write-Output $ruta }
if ($Fluidez) { Get-Content "$carpeta/fluidez.json" }
