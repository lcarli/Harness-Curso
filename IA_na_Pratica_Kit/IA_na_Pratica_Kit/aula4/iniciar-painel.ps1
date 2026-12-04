param(
    [switch]$Real,
    [switch]$AzureCli,
    [int]$Porta = 8766,
    [switch]$SemAbrir
)

$ErrorActionPreference = 'Stop'
$python = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $python)) {
    $python = Join-Path $PSScriptRoot '..\.venv\Scripts\python.exe'
}
if (-not (Test-Path -LiteralPath $python)) {
    $python = (Get-Command python -ErrorAction Stop).Source
}
$arguments = @((Join-Path $PSScriptRoot 'painel.py'), '--porta', $Porta)
if ($Real) { $arguments += '--real' } else { $arguments += '--simular' }
if ($AzureCli) { $arguments += '--azure-cli' }
if ($SemAbrir) { $arguments += '--sem-abrir' }
$env:PYTHONIOENCODING = 'utf-8'
& $python @arguments
exit $LASTEXITCODE
