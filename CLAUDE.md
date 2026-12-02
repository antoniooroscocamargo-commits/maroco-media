# MAROCO media — reel diario

Repositorio PÚBLICO de MAROCO IMPORTACIONES S.A.C. (Lima, Perú). Aquí se guardan los videos
publicitarios para que Facebook e Instagram los descarguen por link directo.

## Rutina diaria (la ejecuta una tarea programada)
1. Lee `PLAN_CONTENIDO.md` y `HISTORIAL.md`. Toma el siguiente tema del calendario que no esté en el historial.
2. Usa SOLO los datos de `DATOS_APROBADOS.md`. Nunca inventes especificaciones técnicas, precios,
   certificaciones, testimonios ni cifras. Nunca nombres marcas de impresoras ni de competidores.
3. Produce un reel vertical 1080x1920, 30 fps, 15–25 s, con:
   - logo `assets/logo_maroco.png` al inicio, en esquina y al cierre;
   - fotos reales de `assets/fotos/` con zoom lento (no fotos de internet, no personas reales);
   - gancho en los primeros 2 s, texto grande y legible, cierre con WhatsApp **988 691 137**
     (para posts dirigidos a República Dominicana: **+51 988 691 137**);
   - música original generada con `tools/music.py` (nunca música con derechos).
   - Usa `tools/reel_referencia.py` como base de estilo (fondo azul oscuro, dorado, azul #00A0FF).
   - Antes del render completo, revisa 4–6 fotogramas a tamaño completo.
4. Guarda el video en `videos/AAAA-MM-DD-tema.mp4`, haz commit y push a `main`.
   Link público: `https://raw.githubusercontent.com/antoniooroscocamargo-commits/maroco-media/main/videos/<archivo>`
5. Publica con Windsor.ai (conector social media):
   - `facebook_organic` → `create_reel` en las páginas 329911746883184 (Maroco Importaciones) y 100977406396309 (Fusión Laser 3D)
   - `instagram` → `create_video_post` (share_to_feed true) en 17841444085363469
   - TikTok: NO publicar automáticamente (Windsor no acepta este dominio); avisar al usuario para que lo suba a mano.
6. Añade una línea a `HISTORIAL.md` (fecha, tema, archivo, ids de publicación) y haz push.
7. Envía al usuario (en español, breve) el video, el texto publicado y el texto para TikTok.

Si algo falla (Windsor, push, render), no publiques a medias: informa al usuario qué pasó.
