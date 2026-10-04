$ErrorActionPreference = 'Stop'

$repoRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..')).Path
$originalLocation = Get-Location
$processEnvironment = [System.Environment]::GetEnvironmentVariables('Process')
$hadOriginalProjectEnvironment = $processEnvironment.Contains('UV_PROJECT_ENVIRONMENT')
$originalProjectEnvironment = $processEnvironment['UV_PROJECT_ENVIRONMENT']
$uvExitCode = 1

try {
    Set-Location -LiteralPath $repoRoot
    $env:UV_PROJECT_ENVIRONMENT = 'C:\Python\Entornos_Virtuales\Alesca_TFG'
    $PSNativeCommandUseErrorActionPreference = $false
    & uv @args
    $uvExitCode = $LASTEXITCODE
}
finally {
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
