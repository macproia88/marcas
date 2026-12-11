"""Reels cortos en loop (7 s): gancho en el primer segundo, sin placa final, para que se vuelvan a mirar.
Pedido por Juan 05/12 (estrategia de alcance: punto 3)."""
import os, sys, subprocess, tempfile
sys.path.insert(0, os.path.dirname(__file__))
import piezas_v2 as pv, reels_wa1127 as r


def loop(nombre, video, ini, dur, titulo, sub, estilo="auto"):
    tmp = tempfile.mkdtemp(); q = f"{tmp}/v.mp4"
    r.tramo(video, ini, dur, titulo, sub, q, tmp)
    # fundido corto del final al principio para que el corte del loop no se note
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", q, "-i", q, "-filter_complex",
                    f"[0:v]trim=0:{dur}[a];[1:v]trim=0:0.4,setpts=PTS-STARTPTS[b];[a][b]xfade=transition=fade:duration=0.4:offset={dur - 0.4}[v]",
                    "-map", "[v]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", f"{tmp}/l.mp4"], check=True)
    musica = os.path.join(r.B, "..", "tallerfatima", "herramientas", "musica.py")
    subprocess.run([sys.executable, musica, f"{tmp}/m.wav", str(dur + 0.5), estilo], check=True)
    out = os.path.join(r.OUT, nombre)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{tmp}/l.mp4", "-i", f"{tmp}/m.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1", "-i", out, "-frames:v", "1", out.replace(".mp4", "-tapa.jpg")], check=True)
    print(out)



if __name__ == "__main__":
    r.W = os.path.join(pv.BASE, "fotos", "wa-1205")
    loop("1207-loop-sillones.mp4", "v1.mp4", 1.0, 7.0, "¿CUÁNTO CREÉS\nQUE SALE?", "Comentá PRECIO y te lo mandamos", "urbano")
    r.W = os.path.join(pv.BASE, "fotos", "wa-1127")
    loop("1208-loop-silla-soga.mp4", "v8.mp4", 0.0, 7.0, "¿LA PONDRÍAS\nEN TU CASA?", "Comentá PRECIO y te lo mandamos", "latino")
    loop("1209-loop-cocina.mp4", "v6.mp4", 0.3, 7.0, "¿TU COCINA\nNECESITA ESTO?", "Comentá PRECIO y te lo mandamos", "pop")
