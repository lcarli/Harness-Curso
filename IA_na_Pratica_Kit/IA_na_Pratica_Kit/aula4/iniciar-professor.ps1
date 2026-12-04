param(
    [ValidateRange(1024, 65535)]
    [int]$Porta = 8767
)

$ErrorActionPreference = 'Stop'
$ambiente = Join-Path $PSScriptRoot '.venv'
$python = Join-Path $ambiente 'Scripts\python.exe'
if (-not (Test-Path -LiteralPath $python)) {
    $base = $null
    if (Get-Command py -ErrorAction SilentlyContinue) {
        $candidates = @(& py --list-paths 2>$null)
        $preferred = @($candidates | Where-Object { $_ -match '3\.12' -and $_ -notmatch 'arm64' }) + @($candidates | Where-Object { $_ -notmatch 'arm64' })
        foreach ($line in $preferred) {
            if ($line -match '([A-Za-z]:\\.+python\.exe)\s*$' -and (Test-Path -LiteralPath $Matches[1])) {
                $base = $Matches[1]
                break
            }
        }
    }
    if (-not $base) { $base = (Get-Command python -ErrorAction Stop).Source }
    & $base -m venv $ambiente
    if ($LASTEXITCODE -ne 0) { throw 'Nao foi possivel criar a .venv. Use Python 3.12 x64.' }
}
& $python -c 'import mcp, pypdf' 2>$null
if ($LASTEXITCODE -ne 0) {
    & $python -m pip install --only-binary=:all: -r (Join-Path $PSScriptRoot 'requirements-painel.txt')
    if ($LASTEXITCODE -ne 0) { throw 'Dependencias incompletas. Confira seu Python (recomendado: 3.12 x64).' }
}
& $python (Join-Path $PSScriptRoot 'preparar_professor.py') --porta $Porta
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
Write-Host ''
Write-Host 'Abra a pasta abaixo em OUTRA janela do VS Code e siga o INSTRUTOR.md:'
Write-Host (Join-Path $PSScriptRoot 'professor')
Write-Host 'Deixe este terminal aberto. Ctrl+C encerra o MCP e a ferramenta RAG.'
Write-Host ''
& $python (Join-Path $PSScriptRoot 'servidor_professor.py') --porta $Porta
exit $LASTEXITCODE
