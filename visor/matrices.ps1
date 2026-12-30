# Compila el módulo para el Python y el SDK de la misma instalación de Kit.
param([string]$Kit = 'C:\Omniverse\kit-app-template\_build\windows-x86_64\release')
$ErrorActionPreference = 'Stop'
$Kit = (Resolve-Path $Kit).Path
$deps = (Resolve-Path "$Kit/../../target-deps").Path
$instalador = "${env:ProgramFiles(x86)}\Microsoft Visual Studio\Installer"
$vs = & "$instalador/vswhere.exe" -latest -products '*' -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath
if (!$vs) { throw 'Faltan las herramientas de C++ para x64 de Visual Studio.' }
$salida = Join-Path (Split-Path $PSScriptRoot) 'build/plantasim/nativo'
New-Item -ItemType Directory -Force $salida | Out-Null
$opciones = @(
    '/nologo /std:c++17 /EHsc /MD /O2 /LD /DNDEBUG /utf-8 /external:W0'
    "/external:I`"$Kit/kit/dev/include`" /external:I`"$Kit/kit/dev/gsl/include`""
    "/external:I`"$Kit/kit/dev/fabric/include`" /external:I`"$Kit/kit/python/include`""
    "/external:I`"$deps/pybind11/include`" `"$PSScriptRoot/matrices.cpp`""
    "/link /LIBPATH:`"$Kit/kit/python/libs`" `"$deps/carb_sdk_plugins/_build/windows-x86_64/release/carb.lib`""
    '/OUT:_matrices.pyd'
)
Push-Location $salida
try {
    cmd.exe /d /c "set `"PATH=$instalador;%PATH%`" && call `"$vs\VC\Auxiliary\Build\vcvars64.bat`" >nul && cl $opciones"
    if ($LASTEXITCODE) { throw 'Falló la compilación de las matrices de Fabric.' }
} finally {
    Pop-Location
}
