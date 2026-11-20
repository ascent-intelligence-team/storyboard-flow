# Busca actualizaciones de todo lo que usa storyboard-flow: la skill misma, gflow y faster-whisper.
# Uso: powershell -ExecutionPolicy Bypass -File actualizar.ps1
$skill = Split-Path $PSScriptRoot -Parent
Write-Host "== La skill ($skill)" -ForegroundColor Cyan
if (Test-Path (Join-Path $skill ".git")) {
  git -C $skill fetch -q
  $antes = git -C $skill rev-parse HEAD
  git -C $skill pull -q --ff-only
  $despues = git -C $skill rev-parse HEAD
  if ($antes -ne $despues) { "skill ACTUALIZADA:"; git -C $skill log --oneline "$antes..$despues" } else { "skill al dia (version $(Get-Content (Join-Path $skill VERSION)))" }
} else { "la skill no vino de un repositorio: se actualiza copiando la carpeta nueva encima" }

Write-Host "== gflow" -ForegroundColor Cyan
$env:GFLOW_CLI_TELEMETRY = "0"
uv tool upgrade gflow-cli 2>&1 | Select-Object -Last 3
$gpy = Join-Path (uv tool dir) "gflow-cli\Scripts\python.exe"
& $gpy -c "import importlib.metadata as m; print('gflow-cli', m.version('gflow-cli'))"

Write-Host "== faster-whisper" -ForegroundColor Cyan
python -m pip install --user -q --upgrade faster-whisper truststore
python -c "import faster_whisper; print('faster-whisper', faster_whisper.__version__)"

Write-Host "== Chequeo" -ForegroundColor Cyan
gflow auth status 2>&1 | Select-Object -Last 6
Write-Host "Si gflow cambio de version: probar una tanda chica (2 prompts) antes de una grande. Las piezas internas que usa el pegador pueden cambiar." -ForegroundColor Yellow
