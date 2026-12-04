param(
    [switch]$Simular,
    [int]$Porta = 8766,
    [switch]$SemAbrir
)

$ErrorActionPreference = 'Stop'
$python = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $python)) {
    throw 'Prepare a .venv da aula 4 e instale requirements-painel.txt antes da aula.'
}
$checks = @((Join-Path $PSScriptRoot 'verificar_demo.py'))
if (-not $Simular) { $checks += '--autenticar' }
& $python @checks
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
$arguments = @{ Porta = $Porta; SemAbrir = $SemAbrir }
if (-not $Simular) { $arguments.Real = $true; $arguments.AzureCli = $true }
& (Join-Path $PSScriptRoot 'iniciar-painel.ps1') @arguments
exit $LASTEXITCODE
