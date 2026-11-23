# Actualiza storyboard-flow en Windows: baja la version nueva y, si cambio lo que hay que instalar, lo instala.
#   powershell -ExecutionPolicy Bypass -File actualizar.ps1
# (Sin acentos a proposito: Windows PowerShell 5 los rompe.)
$skill = Split-Path $PSScriptRoot -Parent
$txt = Join-Path $skill "local\python.txt"
$instalar = Join-Path $PSScriptRoot "instalar.ps1"
$py = $null
if (Test-Path $txt) { $py = (Get-Content $txt -Raw).Trim() }
if ($py -and (Test-Path $py)) {
  & $py (Join-Path $PSScriptRoot "actualizar.py") @args
  if ($LASTEXITCODE -eq 10) { & powershell -ExecutionPolicy Bypass -File $instalar }
} else {
  Write-Host "Primera vez en esta maquina (o falta el entorno): bajo la ultima version e instalo." -ForegroundColor Cyan
  if (Test-Path (Join-Path $skill ".git")) { git -C $skill pull -q --ff-only }
  & powershell -ExecutionPolicy Bypass -File $instalar
}
