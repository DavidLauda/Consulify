param(
    [int]$Port = 8502,
    [string]$PythonExe = ''
)

$ErrorActionPreference = 'Stop'
if ($Port -lt 1024 -or $Port -gt 65535) {
    throw 'Pilih port 1024 sampai 65535.'
}
if (-not $PythonExe) {
    $projectPython = Join-Path $PSScriptRoot '.venv/Scripts/python.exe'
    if (Test-Path -LiteralPath $projectPython) {
        $PythonExe = $projectPython
    } else {
        $PythonExe = (Get-Command python.exe -CommandType Application -ErrorAction Stop).Source
    }
}

& $PythonExe -c 'import streamlit, PIL'
if ($LASTEXITCODE -ne 0) {
    throw 'Pasang requirements.txt pada Python Windows yang dipilih, lalu coba lagi.'
}

Push-Location -LiteralPath $PSScriptRoot
try {
    & $PythonExe -m streamlit run app/app.py --server.port $Port
    $demoExitCode = $LASTEXITCODE
} finally {
    Pop-Location
}
exit $demoExitCode
