# Instalador de storyboard-flow para Windows. Se puede correr las veces que haga falta: lo que ya esta, lo saltea.
#   powershell -ExecutionPolicy Bypass -File instalar.ps1 [-Disco D]
#   -Disco D  -> si C: esta lleno, todo lo pesado (herramientas, cache, sesiones de Flow) va a D:\Herramientas
# Instala SOLO dos cosas en la maquina: uv (el instalador de Python) y, si falta, Google Chrome.
# Todo lo demas (Python, gflow, Pillow, ffmpeg, transcripcion) queda dentro de UN entorno propio de la skill.
# (Este archivo va sin acentos a proposito: Windows PowerShell 5 los rompe.)
param([string]$Disco = "")
$ErrorActionPreference = "Continue"
$skill = Split-Path $PSScriptRoot -Parent
function Paso($t) { Write-Host "`n== $t" -ForegroundColor Cyan }
function Recargar { $env:Path = [Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [Environment]::GetEnvironmentVariable("Path","User") }
function Fijar($n, $v) { [Environment]::SetEnvironmentVariable($n, $v, "User"); Set-Item -Path "Env:$n" -Value $v }
function BuscarUv {
  $c = Get-Command uv -ErrorAction SilentlyContinue
  if ($c) { return $c.Source }
  foreach ($p in @("$env:USERPROFILE\.local\bin\uv.exe", "$env:LOCALAPPDATA\Microsoft\WinGet\Links\uv.exe", "$env:USERPROFILE\.cargo\bin\uv.exe")) {
    if (Test-Path $p) { return $p }
  }
  return $null
}
$req = Get-Content (Join-Path $PSScriptRoot "requisitos.json") -Raw | ConvertFrom-Json
New-Item -ItemType Directory -Force (Join-Path $skill "local") | Out-Null

Paso "1/4 Disco"
if ($Disco) {
  $h = "$($Disco):\Herramientas"
  New-Item -ItemType Directory -Force "$h\uv-tools", "$h\uv-cache", "$h\uv-python", "$h\gflow-home\gflow-cli" | Out-Null
  Fijar "UV_TOOL_DIR" "$h\uv-tools"; Fijar "UV_TOOL_BIN_DIR" "$h\uv-tools\bin"
  Fijar "UV_CACHE_DIR" "$h\uv-cache"; Fijar "UV_PYTHON_INSTALL_DIR" "$h\uv-python"
  Fijar "GFLOW_CLI_HOME" "$h\gflow-home\gflow-cli"
  Write-Host "todo lo pesado va a $h"
} else {
  $libre = [math]::Round((Get-PSDrive C).Free / 1GB, 1)
  Write-Host "C: tiene $libre GB libres (la instalacion ocupa ~1 GB)"
  if ($libre -lt 3 -and -not $env:UV_TOOL_DIR) { Write-Host "POCO ESPACIO en C: -> volver a correr con  -Disco D  (u otra letra con lugar)" -ForegroundColor Yellow }
}

Paso "2/4 uv (trae su propio Python: no hace falta instalar Python aparte)"
$uv = BuscarUv
if (-not $uv) {
  if (Get-Command winget -ErrorAction SilentlyContinue) {
    winget install --id astral-sh.uv -e --silent --accept-source-agreements --accept-package-agreements | Out-Null
    Recargar; $uv = BuscarUv
  }
}
if (-not $uv) {
  try { Invoke-RestMethod https://astral.sh/uv/install.ps1 | Invoke-Expression } catch { Write-Host $_.Exception.Message }
  Recargar; $uv = BuscarUv
}
if ($uv) { & $uv --version } else { Write-Host "FALTA uv: instalarlo a mano desde https://docs.astral.sh/uv/ y volver a correr" -ForegroundColor Red; exit 1 }

Paso "3/4 Google Chrome (Flow se maneja con el)"
$chrome = @("$env:ProgramFiles\Google\Chrome\Application\chrome.exe", "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe", "$env:LOCALAPPDATA\Google\Chrome\Application\chrome.exe") | Where-Object { $_ -and (Test-Path $_) } | Select-Object -First 1
if (-not $chrome -and (Get-Command winget -ErrorAction SilentlyContinue)) {
  winget install --id Google.Chrome -e --silent --accept-source-agreements --accept-package-agreements | Out-Null
}
if ($chrome) { Write-Host "Chrome ok" } else { Write-Host "Chrome: si no quedo instalado, bajarlo de google.com/chrome" -ForegroundColor Yellow }

Paso "4/4 El entorno de la skill (gflow $($req.gflow) + Pillow + ffmpeg + transcripcion). La primera vez baja ~500 MB."
$env:GFLOW_CLI_TELEMETRY = "0"
$gpy = Join-Path (& $uv tool dir) "gflow-cli\Scripts\python.exe"
# Si la skill ya tiene anotado un entorno que existe en otro lado (por ejemplo en otro disco), se usa ESE:
# nunca se crea un segundo entorno en otra carpeta.
$anotado = Join-Path $skill "local\python.txt"
if (Test-Path $anotado) {
  $viejo = ((Get-Content $anotado -Raw).Trim() -replace "/", "\")
  if ($viejo -and (Test-Path $viejo) -and ($viejo -ne $gpy)) { Write-Host "ya hay un entorno de la skill en $viejo : se usa ese"; $gpy = $viejo }
}
# Lo esencial (generar imagenes y la previsualizacion) y, aparte, la transcripcion de referencias: si la
# transcripcion no se puede instalar en una maquina, lo esencial igual queda andando.
$esencial = @("gflow-cli==$($req.gflow)", "pillow", "truststore", "imageio-ffmpeg")
$voz = @("faster-whisper", "av<19")
$pruebaEsencial = "import importlib.metadata as m, sys; import PIL, imageio_ffmpeg, truststore, gflow_cli; sys.exit(0 if m.version('gflow-cli') == '$($req.gflow)' else 1)"
$pruebaVoz = "import importlib.metadata as m, sys; import faster_whisper, av; sys.exit(0 if int(m.version('av').split('.')[0]) < 19 else 1)"
function Anda($codigo) {
  if (-not (Test-Path $gpy)) { return $false }
  & $gpy -c $codigo 2>$null | Out-Null
  return ($LASTEXITCODE -eq 0)
}
function Liberar {
  # Antes de tocar un entorno que ya existe: que no haya una tanda corriendo, y cerrar la previsualizacion
  # (se vuelve a abrir sola). Nunca se RECREA el entorno: eso borra archivos en uso y lo deja roto (paso el 23-11).
  $enUso = Get-CimInstance Win32_Process | Where-Object { $_.ExecutablePath -eq $gpy -and $_.CommandLine -like "*pegador*" }
  if ($enUso) { Write-Host "Hay una tanda corriendo con este entorno: esperar a que termine y volver a correr." -ForegroundColor Yellow; exit 1 }
  Get-CimInstance Win32_Process | Where-Object { $_.ExecutablePath -eq $gpy -and $_.CommandLine -like "*tablero.py*" } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
}
if (Anda $pruebaEsencial) {
  Write-Host "lo esencial ya esta instalado: no se toca"
} elseif (Test-Path $gpy) {
  Liberar
  Write-Host "el entorno existe: se completa sin recrearlo"
  & $uv pip install --python $gpy @esencial
} else {
  & $uv tool install "gflow-cli==$($req.gflow)" --python $req.python --with pillow --with truststore --with imageio-ffmpeg
  if ($LASTEXITCODE -ne 0) {
    Write-Host "reintento..." -ForegroundColor Yellow
    & $uv tool install "gflow-cli==$($req.gflow)" --python $req.python --with pillow --with truststore --with imageio-ffmpeg --force
  }
}
if (-not (Anda $pruebaEsencial)) {
  if (Test-Path $gpy) { Write-Host "ultimo intento: completar en el lugar" -ForegroundColor Yellow; & $uv pip install --python $gpy @esencial }
  if (-not (Anda $pruebaEsencial)) { Write-Host "FALTA: el entorno no quedo completo. Copiar el error de arriba." -ForegroundColor Red; exit 1 }
}
if (-not (Anda $pruebaVoz)) {
  Write-Host "transcripcion de referencias (opcional)..."
  Liberar
  & $uv pip install --python $gpy @voz
  if (-not (Anda $pruebaVoz)) { Write-Host "La transcripcion no se pudo instalar: las referencias se analizan sin texto. Todo lo demas anda." -ForegroundColor Yellow }
}
[IO.File]::WriteAllText((Join-Path $skill "local\python.txt"), ($gpy -replace "\\", "/"), (New-Object Text.UTF8Encoding($false)))
if ($Disco) {
  $cfg = Join-Path $skill "local\config.json"
  if (-not (Test-Path $cfg)) {
    $casa = ("$($Disco):\Herramientas\gflow-home\gflow-cli" -replace "\\", "/")
    [IO.File]::WriteAllText($cfg, "{`"perfil`": `"trabajo`", `"puerto`": 8794, `"gflow_home`": `"$casa`"}", (New-Object Text.UTF8Encoding($false)))
  }
}

Paso "Chequeo"
& $gpy (Join-Path $PSScriptRoot "doctor.py")
Write-Host "`nPYTHON DE LA SKILL: $gpy"
exit $LASTEXITCODE
