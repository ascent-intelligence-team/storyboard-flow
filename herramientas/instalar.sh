#!/bin/sh
# Instalador de storyboard-flow para Mac (y Linux). Se puede correr las veces que haga falta.
#   sh instalar.sh
# Instala solo uv; todo lo demás (Python, gflow, Pillow, ffmpeg, transcripción) queda en UN entorno propio.
# Hace falta Google Chrome instalado (Flow se maneja con él).
# OJO: este instalador está escrito pero todavía NO se probó en una Mac real. Si un paso falla,
# seguir a mano los mismos pasos de INSTALAR.md y avisarle a Jeis qué falló.
set -u
AQUI="$(cd "$(dirname "$0")" && pwd)"
SKILL="$(cd "$AQUI/.." && pwd)"
mkdir -p "$SKILL/local"
export PATH="$HOME/.local/bin:$PATH"
export GFLOW_CLI_TELEMETRY=0

echo "== 1/3 uv"
if ! command -v uv >/dev/null 2>&1; then
  curl -LsSf https://astral.sh/uv/install.sh | sh
  export PATH="$HOME/.local/bin:$PATH"
fi
command -v uv >/dev/null 2>&1 || { echo "FALTA uv: instalarlo desde https://docs.astral.sh/uv/ y volver a correr"; exit 1; }
uv --version

echo "== 2/3 Google Chrome"
if [ -d "/Applications/Google Chrome.app" ] || [ -d "$HOME/Applications/Google Chrome.app" ] || command -v google-chrome >/dev/null 2>&1; then
  echo "Chrome ok"
else
  echo "FALTA Google Chrome: bajarlo de google.com/chrome y volver a correr"
fi

echo "== 3/3 El entorno de la skill (la primera vez baja ~500 MB)"
PIN="$(sed -n 's/.*"gflow": *"\([^"]*\)".*/\1/p' "$AQUI/requisitos.json")"
PYV="$(sed -n 's/.*"python": *"\([^"]*\)".*/\1/p' "$AQUI/requisitos.json")"
GPY="$(uv tool dir)/gflow-cli/bin/python"
PRUEBA="import importlib.metadata as m, sys; import PIL, faster_whisper, imageio_ffmpeg, truststore, av, gflow_cli; sys.exit(0 if m.version('gflow-cli') == '$PIN' and int(m.version('av').split('.')[0]) < 19 else 1)"
completo() { [ -x "$GPY" ] && "$GPY" -c "$PRUEBA" >/dev/null 2>&1; }
if completo; then
  echo "el entorno ya está completo: no se toca"
elif [ -x "$GPY" ]; then
  # ya existe pero le falta algo: se completa EN EL LUGAR (recrearlo puede romperlo si algo lo está usando)
  echo "el entorno existe: se completa sin recrearlo"
  uv pip install --python "$GPY" "gflow-cli==$PIN" pillow faster-whisper "av<19" truststore imageio-ffmpeg
else
  uv tool install "gflow-cli==$PIN" --python "$PYV" --with pillow --with faster-whisper --with "av<19" --with truststore --with imageio-ffmpeg \
    || uv tool install "gflow-cli==$PIN" --python "$PYV" --with pillow --with faster-whisper --with "av<19" --with truststore --with imageio-ffmpeg --force
fi
completo || { echo "FALTA: el entorno no quedó completo. Copiar el error de arriba."; exit 1; }
printf '%s' "$GPY" > "$SKILL/local/python.txt"

echo "== Chequeo"
"$GPY" "$AQUI/doctor.py"
echo
echo "PYTHON DE LA SKILL: $GPY"
