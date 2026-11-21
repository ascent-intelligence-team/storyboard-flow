# Instalador de storyboard-flow (Windows). Se puede correr las veces que haga falta: lo que ya está, lo saltea.
# Uso:  powershell -ExecutionPolicy Bypass -File instalar.ps1  [-Disco D]
#   -Disco D  -> si C: está lleno, gflow y sus navegadores se instalan en D:\Herramientas
param([string]$Disco = "")
$ErrorActionPreference = "Continue"
function Paso($t) { Write-Host "`n== $t" -ForegroundColor Cyan }
function Hay($c) { [bool](Get-Command $c -ErrorAction SilentlyContinue) }
function Recargar { $env:Path = [Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [Environment]::GetEnvironmentVariable("Path","User") }
$faltan = @()

if ($Disco) {
  Paso "Usar $($Disco): para las herramientas"
  $h = "$($Disco):\Herramientas"
  New-Item -ItemType Directory -Force "$h\uv-tools", "$h\gflow-home" | Out-Null
  [Environment]::SetEnvironmentVariable("UV_TOOL_DIR", "$h\uv-tools", "User")
  [Environment]::SetEnvironmentVariable("UV_TOOL_BIN_DIR", "$h\uv-tools\bin", "User")
  [Environment]::SetEnvironmentVariable("GFLOW_HOME", "$h\gflow-home", "User")
  $env:UV_TOOL_DIR = "$h\uv-tools"; $env:UV_TOOL_BIN_DIR = "$h\uv-tools\bin"; $env:GFLOW_HOME = "$h\gflow-home"
}
[Environment]::SetEnvironmentVariable("GFLOW_CLI_TELEMETRY", "0", "User"); $env:GFLOW_CLI_TELEMETRY = "0"

Paso "0/5 git (para recibir las actualizaciones de la skill)"
if (-not (Hay git)) { winget install --id Git.Git -e --silent --accept-source-agreements --accept-package-agreements; Recargar }
if (Hay git) { git --version } else { $faltan += "git" }

Paso "1/5 Python"
if (-not (Hay python) -or ((python --version 2>&1) -notmatch "Python 3\.(1[0-9])")) {
  winget install --id Python.Python.3.12 -e --silent --accept-source-agreements --accept-package-agreements; Recargar
}
if (Hay python) { python --version } else { $faltan += "Python (cerrar y abrir la terminal y volver a correr)" }

Paso "2/5 ffmpeg"
if (-not (Hay ffmpeg)) { winget install --id Gyan.FFmpeg -e --silent --accept-source-agreements --accept-package-agreements; Recargar }
if (Hay ffmpeg) { "ffmpeg ok" } else { $faltan += "ffmpeg" }

Paso "3/5 uv (instala gflow)"
if (-not (Hay uv)) { winget install --id astral-sh.uv -e --silent --accept-source-agreements --accept-package-agreements; Recargar }
if (-not (Hay uv)) { python -m pip install --user -q uv; Recargar }
if (Hay uv) { uv --version } else { $faltan += "uv" }

Paso "4/5 gflow (Flow sin navegador a la vista)"
if (Hay uv) {
  $lista = uv tool list 2>&1 | Out-String
  if ($lista -match "gflow-cli") { uv tool upgrade gflow-cli } else { uv tool install gflow-cli }
  uv tool update-shell | Out-Null; Recargar
}
$gpy = Join-Path (uv tool dir) "gflow-cli\Scripts\python.exe"
if (Test-Path $gpy) { & $gpy -c "import importlib.metadata as m; print('gflow-cli', m.version('gflow-cli'))" } else { $faltan += "gflow-cli" }

Paso "5/5 Transcripción (faster-whisper)"
python -m pip install --user -q --upgrade faster-whisper truststore
python -c "import faster_whisper; print('faster-whisper ok')"
if ($LASTEXITCODE -ne 0) { $faltan += "faster-whisper" }

Paso "Chequeo de gflow"
if (Hay gflow) { gflow doctor 2>&1 | Select-Object -Last 15; gflow auth status 2>&1 | Select-Object -Last 8 }

Write-Host ""
if ($faltan.Count) { Write-Host "FALTA: $($faltan -join ', ')" -ForegroundColor Yellow }
else { Write-Host "TODO INSTALADO." -ForegroundColor Green }
Write-Host "PYTHON DE GFLOW: $gpy"
Write-Host "Si 'gflow auth status' no muestra una sesion: correr  gflow auth login --profile trabajo  y entrar con la cuenta de Flow (la persona escribe su clave, nunca Claude)."
