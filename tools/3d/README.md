# Kit de videos 3D
1. `bash tools/3d/preparar.sh torno /home/claude/trabajo` (o `polvo`, `laser`, `zirconia`): copia ese ejemplo e instala todo. Tarda 1-2 min.
2. En la carpeta de trabajo, en este orden:
   - `voz.py`: cambia las frases de `L` (texto en pantalla, texto hablado o None). La última es la del cierre. `python3 voz.py` genera voz.wav y t.json (tiempos) y elige la toma mejor entendida.
   - `main.js`: escenas three.js. `window.draw(t)` elige la escena según `a(i)` = inicio de la frase i. El índice del cierre (END) es el de la última frase.
   - `sh build.sh`, luego `python3 film.py still 0 5 10 ...` y REVISAR las imágenes st_*.jpg en cada escena.
   - `snd.py`: efectos por escena. Se ejecuta después de voz.py.
   - `bash render.sh salida.mp4` en segundo plano (5-12 min) y revisar un mosaico del resultado.
- Piezas listas en main.js: `molar`, `crown` (corona con soportes), `Laser`, `glowMat`, `Cut` (corte de capa), torno, polvo, `pill` (etiqueta), `cap` (subtítulos). En `laser/` hay cama de polvo, rasero y fusión; en `zirconia/`, disco, fresa, horno, cristales y boca.
- El ejemplo `zirconia` es el más antiguo: úsalo para copiar escenas, no como base.
- Decir "circonia/zirconia" como en zirconia/ (fonemas en voz.py). Evitar palabras que la voz pronuncia mal.
