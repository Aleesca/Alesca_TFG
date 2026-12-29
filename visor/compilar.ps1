param([string]$Blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe')
$ErrorActionPreference = 'Stop'
Push-Location (Split-Path $PSScriptRoot)
try {
    $out = 'build\u45\app'
    $ui = "$out/ui"
    $sdk = 'build/u45/wv'
    New-Item -ItemType Directory -Force $ui | Out-Null
    pnpm --dir visor install --frozen-lockfile
    if ($LASTEXITCODE) { throw 'Fallo en pnpm' }

    $zip = 'build/u45/wv.zip'
    $version = '1.0.4402.50'
    if (!(Test-Path $zip)) {
        Invoke-WebRequest "https://api.nuget.org/v3-flatcontainer/microsoft.web.webview2/$version/microsoft.web.webview2.$version.nupkg" -OutFile $zip
    }
    if ((Get-FileHash $zip).Hash -ne 'CE932A5FC2E49A050839434EEC3D31F8FF0B7CB8E2FFCC79CB541B256F4B1F2B') {
        throw 'El paquete de WebView2 no coincide con la versión fijada'
    }
    Expand-Archive $zip $sdk -Force
    Copy-Item "$sdk/lib/net462/Microsoft.Web.WebView2.Core.dll","$sdk/lib/net462/Microsoft.Web.WebView2.WinForms.dll","$sdk/build/native/x64/WebView2Loader.dll","$sdk/LICENSE.txt","$sdk/NOTICE.txt" $out
    $numero = (Get-Content visor/package.json -Raw | ConvertFrom-Json).version
    Set-Content build/u45/version.cs "[assembly: System.Reflection.AssemblyInformationalVersion(`"$numero`")]"
    & "$env:WINDIR/Microsoft.NET/Framework64/v4.0.30319/csc.exe" /nologo /target:winexe /platform:x64 /codepage:65001 /out:$out\U45.exe /reference:$out\Microsoft.Web.WebView2.Core.dll /reference:$out\Microsoft.Web.WebView2.WinForms.dll visor\Planta.cs build\u45\version.cs
    if ($LASTEXITCODE) { throw 'Fallo al compilar la aplicación' }

    Copy-Item visor/index.html,visor/estilo.css,visor/app.mjs,visor/lista.mjs,visor/linea.mjs,visor/nombres.mjs,visor/escena.mjs,visor/turno.mjs,visor/nave.mjs,visor/tapa.mjs,visor/pieza.mjs,visor/poses.mjs,visor/tareas.mjs,visor/ejes.mjs,visor/personas.mjs,visor/personal.mjs,visor/vehiculos.mjs,visor/oficinas.mjs,visor/informe.mjs,visor/esquemas.mjs,visor/maquinas.json,visor/implantacion.json,data/cad/estudio/nave.glb.gz $ui
    New-Item -ItemType Directory -Force "$ui/maquinas" | Out-Null
    Copy-Item data/maquinaria-3d/glb/*.glb.gz "$ui/maquinas"
    $three = 'visor/node_modules/three'
    Copy-Item "$three/build/three.module.js","$three/build/three.core.js","$three/LICENSE" $ui
    foreach ($grupo in 'controls/OrbitControls','loaders/GLTFLoader','environments/RoomEnvironment','utils/BufferGeometryUtils','utils/SkeletonUtils') {
        $carpeta = Split-Path $grupo
        New-Item -ItemType Directory -Force "$ui/$carpeta" | Out-Null
        Copy-Item "$three/examples/jsm/$grupo.js" "$ui/$carpeta"
    }
    ./scripts/uv.ps1 run --locked $Blender --background data/cad/estudio/TAP-01-R80.blend --python-exit-code 1 --python visor/blender.py
    if ($LASTEXITCODE) { throw 'Fallo al extraer el detalle de Blender' }
    ./scripts/uv.ps1 run --locked --extra cad --group geometria python scripts/simulacion/exportar_piezas.py
    if ($LASTEXITCODE) { throw 'Fallo al teselar las piezas' }
    ./scripts/uv.ps1 run --locked python scripts/simulacion/exportar_turno.py
    if ($LASTEXITCODE) { throw 'Fallo al simular el turno' }
    ./scripts/uv.ps1 run --locked --group geometria python scripts/simulacion/exportar_a_pie.py
    if ($LASTEXITCODE) { throw 'Fallo al calcular los caminos a pie' }
    pnpm --dir visor test
    if ($LASTEXITCODE) { throw 'Fallo en las pruebas del visor' }
    Write-Output (Resolve-Path "$out/U45.exe").Path
} finally {
    Pop-Location
}
