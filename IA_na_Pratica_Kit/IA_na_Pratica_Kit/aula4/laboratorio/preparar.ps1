$ErrorActionPreference = 'Stop'
$python = $null
if (Get-Command py -ErrorAction SilentlyContinue) {
    $candidates = @(& py --list-paths 2>$null)
    $preferred = @($candidates | Where-Object { $_ -match '3\.12' }) + @($candidates | Where-Object { $_ -notmatch 'arm64' })
    foreach ($line in $preferred) {
        if ($line -match '([A-Za-z]:\\.+python\.exe)\s*$' -and (Test-Path -LiteralPath $Matches[1])) {
            $python = $Matches[1]
            break
        }
    }
}
if (-not $python) { $python = (Get-Command python -ErrorAction Stop).Source }
& $python (Join-Path $PSScriptRoot 'preparar.py')
exit $LASTEXITCODE
