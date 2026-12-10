"""Voz en off para reels: lee <carpeta>/pedidos.json [{video, texto, salida}], genera la voz con Piper
(voz argentina es_AR, modelo abierto) y la mezcla con el video bajando la música. Si la voz dura más que el
video, estira el último cuadro. Corre en GitHub Actions (voz-en-off.yml), que tiene salida a internet."""
import json, os, subprocess, sys, wave
pedidos = json.load(open(sys.argv[1], encoding="utf-8"))
MODELO = os.environ.get("VOZ_MODELO", "voces/es_AR-daniela-high.onnx")

def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))

def solo_voz(p):
    """Genera solo la voz, frase por frase ("partes"), con una pausa entre partes. Guarda el .wav en p["salida"]
    y los tiempos de cada parte en <salida>.tiempos.json, para armar el video al ritmo exacto de la voz."""
    os.makedirs(os.path.dirname(p["salida"]) or ".", exist_ok=True)
    pausa, t, tiempos, lista = float(p.get("pausa", 0.5)), 0.0, [], []
    for i, txt in enumerate(p["partes"]):
        w = f"/tmp/parte{i}.wav"
        subprocess.run(["piper", "--model", MODELO, "--output_file", w, "--length_scale", str(p.get("velocidad", 0.95))], input=txt.encode(), check=True, timeout=300)
        d = dur(w); tiempos.append({"desde": round(t, 3), "dura": round(d, 3), "texto": txt}); lista.append(w); t += d + pausa
    sil = "/tmp/pausa.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=22050:cl=mono", "-t", str(pausa), sil], check=True)
    open("/tmp/lista.txt", "w").write("".join(f"file '{w}'\nfile '{sil}'\n" for w in lista))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "/tmp/lista.txt", "-ar", "44100", p["salida"]], check=True)
    json.dump(tiempos, open(p["salida"] + ".tiempos.json", "w"), ensure_ascii=False, indent=1)
    print("ok", p["salida"], f"voz {t:.1f}s")


for p in pedidos:
    if os.path.exists(p["salida"]) and not p.get("rehacer"):
        print("ya existe", p["salida"]); continue
    if p.get("partes"):
        solo_voz(p); continue
    print("procesando", p["salida"], flush=True)
    os.makedirs(os.path.dirname(p["salida"]) or ".", exist_ok=True)
    tiene_audio = bool(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", p["video"]]).strip())
    subprocess.run(["piper", "--model", MODELO, "--output_file", "/tmp/voz.wav", "--length_scale", str(p.get("velocidad", 0.95))],
                   input=p["texto"].encode(), check=True, timeout=300)
    dv, dvid = dur("/tmp/voz.wav"), dur(p["video"])
    total = max(dvid, dv + 1.0)
    extra = max(0, total - dvid)
    filtro = ((f"[0:v]tpad=stop_mode=clone:stop_duration={extra:.2f},trim=0:{total:.2f}[v];" if extra > 0.05 else f"[0:v]trim=0:{total:.2f},setpts=PTS-STARTPTS[v];")
              + (f"[2:a]apad,atrim=0:{total:.2f},volume={p.get('vol_musica',0.35)}[m];" if p.get("musica") else (f"[0:a]apad,atrim=0:{total:.2f},volume=0.22[m];" if tiene_audio else f"anullsrc=r=44100:cl=stereo,atrim=0:{total:.2f}[m];")) +
              f"[1:a]adelay=400|400,volume=1.6,apad,atrim=0:{total:.2f}[vo];"
              f"[m][vo]amix=inputs=2:normalize=0,afade=t=out:st={total-1.2:.2f}:d=1.2[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p["video"], "-i", "/tmp/voz.wav"] + (["-i", p["musica"]] if p.get("musica") else []) + ["-filter_complex", filtro,
                    "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-b:a", "160k",
                    "-t", f"{total:.2f}", "-movflags", "+faststart", p["salida"]], check=True, stdin=subprocess.DEVNULL, timeout=600)
    print("ok", p["salida"], f"voz {dv:.1f}s video {dvid:.1f}s")
