# Lleva el turno a USD, comprueba en Omniverse que coincide con la aplicación y graba el vídeo.
param(
    [string]$Kit = 'C:\Omniverse\kit-app-template\_build\windows-x86_64\release',
    [string]$Nombre = 'turno',
    [double]$Velocidad = 120,
    [string]$Camara = '/U45/Camaras/Recorrido',
    [string[]]$Tramo = @(),
    [switch]$SinVideo
)
$ErrorActionPreference = 'Stop'
Push-Location (Split-Path $PSScriptRoot)
try {
    $carpeta = "build/u45/omniverse/$Nombre"
    $raiz = (Get-Location).Path -replace '\\', '/'
    New-Item -ItemType Directory -Force $carpeta | Out-Null
    $fps = 30

    function Invoke-Kit([string]$Argumentos) {
        # Solo las extensiones que hacen falta: arranca en segundos, sin la interfaz de USD Composer.
        $extensiones = 'omni.kit.uiapp', 'omni.kit.viewport.window', 'omni.hydra.rtx', 'omni.kit.capture.viewport' |
            ForEach-Object { '--enable', $_ }
        $carpetas = 'extscache', 'kit/exts', 'kit/extscore' | ForEach-Object { '--ext-folder', "$Kit/$_" }
        & "$Kit/kit/kit.exe" @carpetas @extensiones --no-window --/app/extensions/registryEnabled=0 `
            --/renderer/enabled=rtx --/renderer/active=rtx --/telemetry/enableAnonymousData=false `
            --exec "$raiz/scripts/simulacion/render_omniverse.py $raiz/$carpeta/turno.usda $Argumentos" > "$carpeta/kit.txt"
        if ($LASTEXITCODE) { throw "Fallo en Omniverse. Consulta $carpeta/kit.txt" }
    }

    node visor/exportar_usd.mjs --salida "$carpeta/turno.usda" --velocidad $Velocidad @Tramo
    if ($LASTEXITCODE) { throw 'Fallo al escribir la escena' }
    Invoke-Kit "$raiz/$carpeta/medidas.json --medir"
    node visor/contrastar_usd.mjs "$carpeta/medidas.json"
    if ($LASTEXITCODE) { throw 'Omniverse no coincide con la aplicación' }
    if ($SinVideo) { return }

    $fotogramas = "$carpeta/video_frames"
    if (Test-Path $fotogramas) { Remove-Item -Recurse -Force $fotogramas }
    Invoke-Kit "$raiz/$carpeta/video.png --camara $Camara"
    Push-Location $carpeta
    try {
        $primero = [int]((Get-ChildItem video_frames/*.png | Select-Object -First 1).Name -split '\.')[1]
        ffmpeg -v error -y -framerate "$fps/$Velocidad" -start_number $primero -i video_frames/video.%04d.png `
            -/filter:v rotulos.txt -r $fps -c:v libx264 -crf 20 -movflags +faststart "$Nombre.mp4"
        if ($LASTEXITCODE) { throw 'Fallo al codificar el vídeo' }
    } finally { Pop-Location }
    Remove-Item -Recurse -Force $fotogramas
    Write-Output (Resolve-Path "$carpeta/$Nombre.mp4").Path
} finally {
    Pop-Location
}
