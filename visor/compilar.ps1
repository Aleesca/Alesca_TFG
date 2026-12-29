# Compila la aplicación ligera de Windows con los recursos comunes.
param([string]$Blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe')
$ErrorActionPreference = 'Stop'
Push-Location (Split-Path $PSScriptRoot)
try {
    $out = 'build\u45\app'
    $ui = "$out/ui"
    $sdk = 'build/u45/wv'
    New-Item -ItemType Directory -Force $ui | Out-Null
    ./visor/recursos.ps1 -Blender $Blender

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

    Copy-Item visor/index.html,visor/estilo.css,visor/app.mjs,visor/lista.mjs,visor/linea.mjs,visor/nombres.mjs,visor/escena.mjs,visor/turno.mjs,visor/nave.mjs,visor/tapa.mjs,visor/pieza.mjs,visor/poses.mjs,visor/proceso.mjs,visor/tareas.mjs,visor/ejes.mjs,visor/personas.mjs,visor/personal.mjs,visor/vehiculos.mjs,visor/oficinas.mjs,visor/informe.mjs,visor/esquemas.mjs $ui
    Copy-Item build/u45/recursos/* $ui -Recurse -Force
    $three = 'visor/node_modules/three'
    Copy-Item "$three/build/three.module.js","$three/build/three.core.js","$three/LICENSE" $ui
    foreach ($grupo in 'controls/OrbitControls','loaders/GLTFLoader','environments/RoomEnvironment','utils/BufferGeometryUtils','utils/SkeletonUtils') {
        $carpeta = Split-Path $grupo
        New-Item -ItemType Directory -Force "$ui/$carpeta" | Out-Null
        Copy-Item "$three/examples/jsm/$grupo.js" "$ui/$carpeta"
    }
    Write-Output (Resolve-Path "$out/U45.exe").Path
} finally {
    Pop-Location
}
