# Voz en off para reels (todos los clientes)

1. Escribir el guion en `<carpeta del cliente>/voz/pedidos.json` (lista de pedidos):
   `{"video": "ruta/al/video.mp4", "salida": "ruta/al/video-voz.mp4", "texto": "Guion..."}`
   - Carpetas: `clientes/<cliente>/voz/` (carpintero, tallerfatima, ca7rielypaco…) o `quinta-ig/voz/`.
   - Opcional: `"velocidad": 0.95` (más bajo = más rápido), `"rehacer": true` para regenerar.
   - Guion: ~2,5 palabras por segundo de video. Los números se escriben en letras ("seiscientos metros").
2. Hacer push del pedidos.json: el workflow `voz-en-off.yml` genera la voz (Piper, voz argentina es_AR "daniela",
   de mujer) y la mezcla con el video bajando la música. Si la voz es más larga, estira el último cuadro.
3. Cuando aparece el commit "Voz en off agregada a reels", poner la ruta `-voz.mp4` en el `media` del item de la cola.
Música de fondo opcional: `"musica": "ruta.m4a"` (y `"vol_musica": 0.35`). Pistas originales sin derechos: `python3 herramientas-voz/musica_verano.py salida.wav segundos`.
Si el cliente prefiere su propia voz: que mande un audio y se mezcla con ffmpeg de la misma forma.

# Subtítulos automáticos (todas las cuentas)

1. Escribir el pedido en `<carpeta del cliente>/subtitulos/pedidos.json` (lista), por ejemplo
   `clientes/lapresumida/subtitulos/pedidos.json` o `quinta-ig/subtitulos/pedidos.json`:
   `{"video": "ruta/al/video.mp4", "salida": "ruta/al/video-sub.mp4", "guion": "texto de la voz, si se conoce"}`
   - Si `salida` no está, queda `<video>-sub.mp4`.
   - Opcionales: `"correcciones": {"mal": "bien"}` (palabras que Whisper escribió mal), `"palabras_por_linea": 3`,
     `"posicion": 0.70` (0 arriba, 1 abajo; subirla si tapa algo), `"mayusculas": true`, `"modelo": "small"` (o "medium",
     más lento y más preciso), `"rehacer": true` para regenerar, `"retranscribir": true` para volver a escuchar el audio.
   - Para un reel con voz en off: pedir primero la voz y en `video` poner el `-voz.mp4`. Si todavía no existe, el robot
     espera y lo subtitula solo cuando termina la voz en off.
2. Hacer push del pedidos.json: el workflow `subtitulos.yml` escucha la voz con Whisper (faster-whisper), guarda
   `<salida>.palabras.json` y `<salida>.srt`, y quema los subtítulos estilo Instagram (Poppins Bold blanca con borde negro,
   de a 2-3 palabras, la palabra que se dice en amarillo).
3. Revisar el .srt: si hay palabras mal escritas, corregirlas en el `.palabras.json` (o con `correcciones`) y pedir
   `"rehacer": true` (reusa lo escuchado, no vuelve a transcribir).
4. Cuando aparece el commit "Subtítulos agregados a reels", mandarle el video a Juan y, con su ok, poner la ruta `-sub.mp4`
   en el `media` del item de la cola. Nada se publica sin su aprobación.
