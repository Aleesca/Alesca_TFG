$ErrorActionPreference = 'Stop'

$repoRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..')).Path
$originalLocation = Get-Location
$processEnvironment = [System.Environment]::GetEnvironmentVariables('Process')
$hadOriginalProjectEnvironment = $processEnvironment.Contains('UV_PROJECT_ENVIRONMENT')
$originalProjectEnvironment = $processEnvironment['UV_PROJECT_ENVIRONMENT']
$originalPythonPath = $env:PYTHONPATH
$uvExitCode = 1

try {
    Set-Location -LiteralPath $repoRoot
    $env:UV_PROJECT_ENVIRONMENT = 'C:\Python\Entornos_Virtuales\Alesca_TFG'
    $env:PYTHONPATH = (Join-Path $repoRoot 'scripts') + [IO.Path]::PathSeparator + (Join-Path $repoRoot 'src') + [IO.Path]::PathSeparator + $originalPythonPath
    $PSNativeCommandUseErrorActionPreference = $false
    & uv @args
    $uvExitCode = $LASTEXITCODE
}
finally {
    $env:PYTHONPATH = $originalPythonPath
    Set-Location -LiteralPath $originalLocation.Path
    if ($hadOriginalProjectEnvironment) {
        [System.Environment]::SetEnvironmentVariable(
            'UV_PROJECT_ENVIRONMENT',
            [string]$originalProjectEnvironment,
            'Process'
        )
    }
    else {
        Remove-Item Env:UV_PROJECT_ENVIRONMENT -ErrorAction SilentlyContinue
    }
}

$global:LASTEXITCODE = $uvExitCode
