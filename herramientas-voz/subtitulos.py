"""Subtítulos automáticos para reels de todas las cuentas.
Lee un pedidos.json (lista) con: {"video": "ruta.mp4", "salida": "ruta-sub.mp4" (opcional), "guion": "texto de la voz si se conoce"
(opcional, mejora la ortografía), "correcciones": {"mal": "bien"} (opcional), "modelo": "small" (opcional),
"palabras_por_linea": 3, "posicion": 0.70 (0 arriba, 1 abajo), "mayusculas": false, "rehacer": false, "retranscribir": false}.
1) Transcribe la voz con Whisper (faster-whisper, palabra por palabra) y guarda <salida>.palabras.json y <salida>.srt.
   Si ya existe el .palabras.json (por ejemplo, corregido a mano), lo reusa salvo "retranscribir": true.
2) Quema los subtítulos estilo Instagram: Poppins Bold blanca con borde negro, de a 2-3 palabras, la palabra que se
   está diciendo en amarillo. Corre en GitHub Actions (subtitulos.yml), que tiene salida a internet para bajar el modelo."""
import json, os, re, subprocess, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
FUENTES = os.path.join(AQUI, "fuentes")


def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))


def tamano(p):
    o = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:stream_side_data=rotation", "-of", "json", p])
    s = json.loads(o)["streams"][0]
    w, h = s["width"], s["height"]
    rot = 0
    for sd in s.get("side_data_list", []) or []:
        rot = abs(int(sd.get("rotation", 0)))
    return (h, w) if rot in (90, 270) else (w, h)


def transcribir(video, modelo, guion):
    from faster_whisper import WhisperModel
    import numpy as np
    # el audio se decodifica con ffmpeg (evita problemas de versión de PyAV)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                         check=True, capture_output=True, stdin=subprocess.DEVNULL).stdout
    audio = np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0
    m = WhisperModel(modelo, device="cpu", compute_type="int8")
    segs, _ = m.transcribe(audio, language="es", word_timestamps=True, vad_filter=True,
                           initial_prompt=(guion[:800] if guion else None))
    pal = []
    for s in segs:
        for w in s.words or []:
            t = w.word.strip()
            if t:
                pal.append({"w": t, "a": round(w.start, 3), "b": round(w.end, 3)})
    return pal


def corregir(pal, corr):
    for p in pal:
        for mal, bien in (corr or {}).items():
            if re.sub(r"[^\wáéíóúñü]", "", p["w"].lower()) == mal.lower():
                p["w"] = re.sub(re.escape(re.sub(r"[^\wáéíóúñüÁÉÍÓÚÑÜ]", "", p["w"])), bien, p["w"], flags=re.I) or bien
    return pal


def grupos(pal, n):
    g, cur = [], []
    for p in pal:
        cur.append(p)
        corte = len(cur) >= n or re.search(r"[.,;:!?…]$", p["w"]) or (cur and p["b"] - cur[0]["a"] > 1.6)
        if corte:
            g.append(cur); cur = []
    if cur:
        g.append(cur)
    return g


def ts(t):
    h, r = divmod(max(t, 0), 3600); m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def srt_ts(t):
    h, r = divmod(max(t, 0), 3600); m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s % 1) * 1000)):03d}"


def limpiar(t, may):
    t = t.replace("{", "(").replace("}", ")")
    return t.upper() if may else t


def armar_ass(pal, W, H, p):
    n = int(p.get("palabras_por_linea", 3))
    may = bool(p.get("mayusculas", False))
    fs = round(H * 0.052)                       # ~100 px en 1920 de alto
    mv = round(H * (1 - float(p.get("posicion", 0.70))))
    cab = (f"[Script Info]\nScriptType: v4.00+\nPlayResX: {W}\nPlayResY: {H}\nWrapStyle: 0\n\n"
           "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
           "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
           f"Style: S,Poppins,{fs},&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,{max(3, fs // 14)},{max(1, fs // 30)},2,{round(W*0.08)},{round(W*0.08)},{mv},1\n\n"
           "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    ev, srt = [], []
    gs = grupos(pal, n)
    for gi, g in enumerate(gs):
        fin_g = gs[gi + 1][0]["a"] if gi + 1 < len(gs) else g[-1]["b"] + 0.4
        fin_g = min(fin_g, g[-1]["b"] + 0.6)
        for i, w in enumerate(g):
            a = w["a"] if i else g[0]["a"]
            b = g[i + 1]["a"] if i + 1 < len(g) else fin_g
            if b <= a:
                b = a + 0.05
            txt = r"\h ".join((r"{\c&H00E6FF&}" + limpiar(x["w"], may) + r"{\c&HFFFFFF&}") if j == i else limpiar(x["w"], may) for j, x in enumerate(g))
            ev.append(f"Dialogue: 0,{ts(a)},{ts(b)},S,,0,0,0,,{txt}")
        srt.append(f"{gi+1}\n{srt_ts(g[0]['a'])} --> {srt_ts(fin_g)}\n{' '.join(x['w'] for x in g)}\n")
    return cab + "\n".join(ev) + "\n", "\n".join(srt)


def procesar(p):
    v = p["video"]
    if not os.path.exists(v):
        print("todavía no existe el video (¿esperando la voz en off?):", v); return
    sal = p.get("salida") or re.sub(r"\.(mp4|mov|m4v)$", "", v, flags=re.I) + "-sub.mp4"
    if os.path.exists(sal) and not p.get("rehacer"):
        print("ya existe", sal); return
    os.makedirs(os.path.dirname(sal) or ".", exist_ok=True)
    base = re.sub(r"\.mp4$", "", sal)
    jp = base + ".palabras.json"
    if os.path.exists(jp) and not p.get("retranscribir"):
        pal = json.load(open(jp, encoding="utf-8"))
        print("uso palabras guardadas", jp)
    else:
        print("transcribiendo", v, flush=True)
        pal = transcribir(v, p.get("modelo", os.environ.get("WHISPER_MODELO", "small")), p.get("guion"))
    pal = corregir(pal, p.get("correcciones"))
    json.dump(pal, open(jp, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    if not pal:
        print("SIN VOZ: no se detectó habla en", v); return
    W, H = tamano(v)
    ass, srt = armar_ass(pal, W, H, p)
    open(base + ".ass", "w", encoding="utf-8").write(ass)
    open(base + ".srt", "w", encoding="utf-8").write(srt)
    esc = lambda s: s.replace("\\", "/").replace(":", r"\:").replace("'", r"\'")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-vf", f"subtitles='{esc(base + '.ass')}':fontsdir='{esc(FUENTES)}'",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "copy", "-movflags", "+faststart", sal],
                   check=True, stdin=subprocess.DEVNULL, timeout=900)
    os.remove(base + ".ass")
    print("ok", sal, f"{len(pal)} palabras, {dur(sal):.1f}s")


if __name__ == "__main__":
    errores = 0
    for f in sys.argv[1:]:
        if not os.path.exists(f):
            continue
        for p in json.load(open(f, encoding="utf-8")):
            try:
                procesar(p)
            except Exception as e:
                print("ERROR", p.get("video"), e); errores += 1
    sys.exit(1 if errores else 0)
