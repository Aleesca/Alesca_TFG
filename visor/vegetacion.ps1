# Recursos USD CC0 de Poly Haven. Kit solo lee la copia local.
$ErrorActionPreference = 'Stop'
$carpeta = Join-Path (Split-Path $PSScriptRoot) 'build/plantasim/recursos/vegetacion'
New-Item -ItemType Directory -Force "$carpeta/textures" | Out-Null
$archivos = Get-Content "$PSScriptRoot/vegetacion.json" -Raw | ConvertFrom-Json
foreach ($archivo in $archivos.PSObject.Properties) {
    $nombre = Split-Path $archivo.Name -Leaf
    $destino = if ($nombre -like '*.usdc') { "$carpeta/$nombre" } else { "$carpeta/textures/$nombre" }
    if ((Test-Path -LiteralPath $destino) -and (Get-FileHash -LiteralPath $destino).Hash -eq $archivo.Value) {
        continue
    }
    $url = "https://dl.polyhaven.org/file/ph-assets/Models/$($archivo.Name)"
    Invoke-WebRequest -UseBasicParsing -Uri $url -OutFile "$destino.part"
    if ((Get-FileHash -LiteralPath "$destino.part").Hash -ne $archivo.Value) {
        throw "El archivo descargado no coincide con el catálogo de vegetación: $nombre"
    }
    Move-Item -LiteralPath "$destino.part" -Destination $destino -Force
}
