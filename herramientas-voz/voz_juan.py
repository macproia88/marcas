"""Voz en off con la voz de Juan (clonada con Chatterbox multilingüe, licencia MIT).
Las muestras de su voz están cifradas en herramientas-voz/juan/*.enc con la clave pública del robot;
solo se descifran adentro de GitHub Actions (secret IG_APP_SECRET). Nunca se guardan en claro en el repo.
Uso: python3 voz_juan.py pedidos.json   (lista de {video, salida, texto, [exageracion], [cfg], [musica]})"""
import json, os, re, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "quinta-ig", "publicador"))
import conectar  # fernet() y la clave privada del robot
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

AQUI = os.path.dirname(os.path.abspath(__file__))


def descifrar(origen, destino):
    priv = serialization.load_pem_private_key(conectar.fernet().decrypt(open(conectar.PRIVADA, "rb").read()), password=None)
    crudo = open(origen, "rb").read()
    k = priv.decrypt(crudo[:256], padding.OAEP(mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None))
    open(destino, "wb").write(AESGCM(k).decrypt(crudo[256:268], crudo[268:], None))


def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))


def frases(texto):
    # Corta en frases cortas para que el modelo no se coma palabras. "..." = pausa larga.
    partes = [x.strip() for x in re.split(r"(?<=[.!?…])\s+", texto.replace("...", "… ")) if x.strip(" .…")]
    return partes


def main():
    pedidos = json.load(open(sys.argv[1], encoding="utf-8"))
    pendientes = [p for p in pedidos if p.get("rehacer") or not os.path.exists(p["salida"])]
    if not pendientes:
        print("nada para hacer"); return
    descifrar(os.path.join(AQUI, "juan", "ref.wav.enc"), "/tmp/ref-juan.wav")
    import torch, torchaudio as ta
    _load = torch.load
    torch.load = lambda *a, **k: _load(*a, **{**k, "map_location": torch.device("cpu")})  # modelo guardado en GPU
    modo = pendientes[0].get("modo") or os.environ.get("VOZ_MODO", "clonada")
    if modo == "argentina":
        from chatterbox.vc import ChatterboxVC
        modelo = ChatterboxVC.from_pretrained(device="cpu")
    else:
        from chatterbox.mtl_tts import ChatterboxMultilingualTTS
        modelo = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    for p in pendientes:
        print("procesando", p["salida"], flush=True)
        trozos = []
        for i, f in enumerate(frases(p["texto"])):
            if modo == "argentina":
                # 1) voz porteña (Piper es_AR), 2) bajar el tono a voz de hombre, 3) pasarla al timbre de Juan
                subprocess.run(["piper", "--model", "voces/es_AR-daniela-high.onnx", "--output_file", "/tmp/base.wav",
                                "--length_scale", str(p.get("velocidad", 0.92))], input=f.encode(), check=True)
                semi = float(p.get("semitonos", -5))
                fac = 2 ** (semi / 12)
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "/tmp/base.wav", "-af",
                                f"asetrate=22050*{fac:.4f},aresample=22050,atempo={1/fac:.4f}", "/tmp/base-grave.wav"], check=True)
                w = modelo.generate("/tmp/base-grave.wav", target_voice_path="/tmp/ref-juan.wav")
            else:
                w = modelo.generate(f, language_id="es", audio_prompt_path="/tmp/ref-juan.wav",
                                    exaggeration=float(p.get("exageracion", 0.8)), cfg_weight=float(p.get("cfg", 0.3)))
            ruta = f"/tmp/fr{i}.wav"; ta.save(ruta, w, modelo.sr); trozos.append(ruta)
            print("  frase", i, f[:50], f"{dur(ruta):.1f}s", flush=True)
        sil = "/tmp/sil.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"anullsrc=r={modelo.sr}:cl=mono", "-t", str(p.get("pausa", 0.2)), sil], check=True)
        open("/tmp/l.txt", "w").write("".join(f"file '{t}'\nfile '{sil}'\n" for t in trozos))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "/tmp/l.txt", "-af", "loudnorm=I=-13:TP=-1", "-ar", "44100", "/tmp/voz.wav"], check=True)
        dv, dvid = dur("/tmp/voz.wav"), dur(p["video"])
        total = max(dvid, dv + 1.0); extra = max(0, total - dvid)
        tiene_audio = bool(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", p["video"]]).strip())
        filtro = ((f"[0:v]tpad=stop_mode=clone:stop_duration={extra:.2f},trim=0:{total:.2f}[v];" if extra > 0.05 else f"[0:v]trim=0:{total:.2f},setpts=PTS-STARTPTS[v];")
                  + (f"[0:a]apad,atrim=0:{total:.2f},volume={p.get('vol_musica', 0.16)}[m];" if tiene_audio else f"anullsrc=r=44100:cl=stereo,atrim=0:{total:.2f}[m];")
                  + f"[1:a]adelay=300|300,volume=1.9,apad,atrim=0:{total:.2f}[vo];"
                  f"[m][vo]amix=inputs=2:normalize=0,afade=t=out:st={total-1.2:.2f}:d=1.2[a]")
        os.makedirs(os.path.dirname(p["salida"]) or ".", exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p["video"], "-i", "/tmp/voz.wav", "-filter_complex", filtro,
                        "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-maxrate", "3M", "-bufsize", "6M",
                        "-c:a", "aac", "-b:a", "160k", "-t", f"{total:.2f}", "-movflags", "+faststart", p["salida"]], check=True, stdin=subprocess.DEVNULL)
        print("ok", p["salida"], f"voz {dv:.1f}s video {dvid:.1f}s")
    os.remove("/tmp/ref-juan.wav")


if __name__ == "__main__":
    main()
