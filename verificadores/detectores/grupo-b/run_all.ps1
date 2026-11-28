# Roda os tres detectores do grupo B nos 85 chunks e monta o resumo.
# Uso:  powershell -ExecutionPolicy Bypass -File verificadores\detectores\grupo-b\run_all.ps1
$ErrorActionPreference = "Stop"

$HERE = $PSScriptRoot
$RUNTIME = (Resolve-Path "$HERE\..\..\.runtime").Path
$PY = "$RUNTIME\env-det-b\Scripts\python.exe"

$env:UV_CACHE_DIR = "$RUNTIME\uv-cache"
$env:HF_HOME = "$RUNTIME\hf-cache"
$env:HF_HUB_CACHE = "$env:HF_HOME\hub"
$env:TOKENIZERS_PARALLELISM = "false"

$CHUNKS = "$RUNTIME\chunks\chunks.json"
$RELATORIOS = "$RUNTIME\relatorios"

if (-not (Test-Path $PY)) { throw "ambiente ausente: $PY" }

foreach ($det in @("conpara", "detectorscope", "wavedetect")) {
    Write-Host "=== $det ===" -ForegroundColor Cyan
    if ($det -eq "conpara") {
        & $PY "$HERE\run.py" --detector $det --chunks $CHUNKS --out $RELATORIOS --bands
    } else {
        & $PY "$HERE\run.py" --detector $det --chunks $CHUNKS --out $RELATORIOS
    }
    if ($LASTEXITCODE -ne 0) { throw "$det falhou (exit $LASTEXITCODE)" }
}

Write-Host "=== resumo ===" -ForegroundColor Cyan
& $PY "$HERE\run.py" --summarize --out "$HERE\resumo.json" --relatorios $RELATORIOS
