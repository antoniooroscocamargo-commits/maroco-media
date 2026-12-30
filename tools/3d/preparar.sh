#!/bin/bash
# Uso: bash tools/3d/preparar.sh <ejemplo: torno|laser|zirconia> <carpeta nueva>
# Crea una carpeta de trabajo con el ejemplo elegido, la voz y las librerias.
set -e
D=$(cd "$(dirname "$0")" && pwd); W=$2; mkdir -p "$W"; cp -r "$D/$1/." "$W/"
cp "$D"/{film.py,asr.py,p.html,render.sh} "$D/../music.py" "$W/"; cp "$D/cierre.mp4" "$W/p4.mp4"
cd "$W"; mkdir -p v2 voz asr; [ -f package.json ] || npm init -y >/dev/null
npm i --silent three esbuild d3-delaunay
pip install --break-system-packages -q piper-tts sherpa-onnx soundfile numpy 2>/dev/null || true
G=https://github.com/k2-fsa/sherpa-onnx/releases/download; V=vits-piper-es_MX-claude-high; A=sherpa-onnx-whisper-small
mkdir -p voz/$V; curl -fsSL -m 300 $G/tts-models/$V.tar.bz2 | tar xj -C voz/$V
curl -fsSL -m 500 $G/asr-models/$A.tar.bz2 | tar xj -C asr
cat > build.sh <<'X'
npx esbuild main.js --bundle --format=iife --loader:.jpg=dataurl --loader:.png=dataurl --outfile=b.js --log-level=warning
X
sh build.sh; echo listo: "$W"
