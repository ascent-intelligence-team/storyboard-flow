#!/bin/sh
# Instalador de storyboard-flow para Mac (y Linux). Se puede correr las veces que haga falta: lo que ya está, lo saltea.
#   sh instalar.sh
# Instala solo uv; todo lo demás (Python, gflow, Pillow, ffmpeg, transcripción) queda en UN entorno propio de la skill.
# Hace falta Google Chrome en su lugar de siempre (/Applications): Flow se maneja con él.
#
# OJO: este instalador se probó entero en Windows (con Git Bash) pero todavía NO en una Mac real.
# Si un paso falla, hacerlo a mano siguiendo INSTALAR.md y avisarle a Jeis qué falló y qué mensaje dio.
set -u
AQUI="$(cd "$(dirname "$0")" && pwd)"
SKILL="$(cd "$AQUI/.." && pwd)"
mkdir -p "$SKILL/local"
export PATH="$HOME/.local/bin:$HOME/.cargo/bin:$PATH"
export GFLOW_CLI_TELEMETRY=0

echo "== 1/3 uv (trae su propio Python: no hace falta instalar Python aparte)"
if ! command -v uv >/dev/null 2>&1; then
  curl -LsSf https://astral.sh/uv/install.sh | sh
  export PATH="$HOME/.local/bin:$HOME/.cargo/bin:$PATH"
fi
command -v uv >/dev/null 2>&1 || { echo "FALTA uv: instalarlo desde https://docs.astral.sh/uv/ y volver a correr"; exit 1; }
uv --version

echo "== 2/3 Google Chrome"
if [ -d "/Applications/Google Chrome.app" ] || command -v google-chrome >/dev/null 2>&1 || command -v chrome >/dev/null 2>&1 \
   || [ -f "/c/Program Files/Google/Chrome/Application/chrome.exe" ]; then
  echo "Chrome ok"
else
  echo "FALTA Google Chrome en /Applications: bajarlo de google.com/chrome, instalarlo y volver a correr"
fi

echo "== 3/3 El entorno de la skill (la primera vez baja ~500 MB)"
PIN="$(sed -n 's/.*"gflow": *"\([^"]*\)".*/\1/p' "$AQUI/requisitos.json")"
PYV="$(sed -n 's/.*"python": *"\([^"]*\)".*/\1/p' "$AQUI/requisitos.json")"
[ -n "$PIN" ] || { echo "FALTA: no pude leer la versión de gflow en requisitos.json"; exit 1; }
ENTORNO="$(uv tool dir)/gflow-cli"
ANOTADO="$(cat "$SKILL/local/python.txt" 2>/dev/null || true)"
python_del_entorno() {  # Mac y Linux: bin/python · Windows: Scripts/python.exe
  # si la skill ya tiene anotado un entorno que existe (aunque esté en otra carpeta), se usa ese: nunca se crea otro
  if [ -n "$ANOTADO" ] && [ -f "$ANOTADO" ]; then echo "$ANOTADO"
  elif [ -x "$ENTORNO/bin/python" ]; then echo "$ENTORNO/bin/python"
  elif [ -f "$ENTORNO/Scripts/python.exe" ]; then echo "$ENTORNO/Scripts/python.exe"; fi
}
ESENCIAL="import importlib.metadata as m, sys; import PIL, imageio_ffmpeg, truststore, gflow_cli; sys.exit(0 if m.version('gflow-cli') == '$PIN' else 1)"
VOZ="import importlib.metadata as m, sys; import faster_whisper, av; sys.exit(0 if int(m.version('av').split('.')[0]) < 19 else 1)"
anda() { GPY="$(python_del_entorno)"; [ -n "$GPY" ] && "$GPY" -c "$1" >/dev/null 2>&1; }

# Lo esencial (generar imágenes y la previsualización). Un entorno que ya existe NUNCA se recrea: se completa en el lugar.
if anda "$ESENCIAL"; then
  echo "lo esencial ya está instalado: no se toca"
elif [ -n "$(python_del_entorno)" ]; then
  echo "el entorno existe: se completa sin recrearlo"
  uv pip install --python "$(python_del_entorno)" "gflow-cli==$PIN" pillow truststore imageio-ffmpeg
else
  uv tool install "gflow-cli==$PIN" --python "$PYV" --with pillow --with truststore --with imageio-ffmpeg \
    || uv tool install "gflow-cli==$PIN" --python "$PYV" --with pillow --with truststore --with imageio-ffmpeg --force
fi
anda "$ESENCIAL" || { echo "FALTA: el entorno no quedó completo. Copiar el error de arriba."; exit 1; }
GPY="$(python_del_entorno)"

# La transcripción de referencias es opcional: si no se puede instalar en esta máquina, todo lo demás anda igual.
if ! anda "$VOZ"; then
  echo "transcripción de referencias (opcional)..."
  uv pip install --python "$GPY" faster-whisper "av<19" || true
  anda "$VOZ" || echo "La transcripción no se pudo instalar: las referencias se analizan sin texto. Todo lo demás anda."
fi
GPY="$(python_del_entorno)"
printf '%s' "$GPY" > "$SKILL/local/python.txt"

echo "== Chequeo"
"$GPY" "$AQUI/doctor.py"
CODIGO=$?
echo
echo "PYTHON DE LA SKILL: $GPY"
exit $CODIGO
