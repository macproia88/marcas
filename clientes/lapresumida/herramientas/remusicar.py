"""Le pone a cada reel una canción distinta (musica_variada.py). Mantiene el video, cambia el audio.
Uso: python3 remusicar.py [video ...]  (sin argumentos: todos los de ASIGNA)
"""
import os, sys, subprocess, tempfile, json
from concurrent.futures import ThreadPoolExecutor
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASIGNA = {  # video: (estilo, semilla)
 "duelo-pasteros": ("tarantela", 1), "viral-etiqueta": ("swing", 1), "viral-buendia": ("bossa", 1), "viral-pedido": ("polka", 1),
 "viral-tips": ("lofi", 1), "viral-elegi": ("concurso", 1), "fiestas-nadie": ("navidad", 1), "fiestas-argentina": ("folk", 2),
 "fiestas-menu": ("vals", 1), "viral-dinero": ("disco", 1), "viral-otravez": ("folk", 1), "viral-calor": ("bossa", 9),
 "viral-domingo": ("tarantela", 5), "viral-mucha": ("polka", 6), "viral-diciembre": ("navidad", 8), "viral-bolsa": ("swing", 4),
 "viral-hambre": ("lofi", 7), "viral-liviano": ("concurso", 9), "club-corto-v1": ("vals", 2), "club-texto-v2": ("folk", 5),
 "tutorial-club-v1": ("disco", 6), "navidad-v1": ("navidad", 11), "viral-navidad": ("navidad", 3), "viral-faltan": ("navidad", 5), "viral-menu": ("navidad", 13), "viral-horario": ("navidad", 9), "viral-mesa": ("navidad", 19), "viral-pasos": ("navidad", 21), "viral-el25": ("navidad", 23), "viral-quientrae": ("navidad", 25), "paz-viral-menu": ("navidad", 27), "duelo-pasteros-paz": ("tarantela", 3), "receta-noquis": ("bossa", 41), "viral-sorteo": ("navidad", 43), "paz-viral-sorteopaz": ("navidad", 45), "sorteo-presumida": ("navidad", 47), "sorteo-paz": ("navidad", 49), "sorteo-noticia-presumida": ("concurso", 51), "sorteo-noticia-paz": ("concurso", 53), "sorteo-tragamonedas": ("navidad", 55), "paz-viral-horario": ("navidad", 29), "paz-viral-mesa": ("navidad", 31), "paz-viral-pasos": ("navidad", 33), "paz-viral-el25": ("navidad", 35), "paz-viral-quientrae": ("navidad", 37), "viral-menu-rosa": ("navidad", 15), "viral-horario-rosa": ("navidad", 17),
}


def uno(v):
    est, sem = ASIGNA[v]; mp4 = os.path.join(B, "videos", v + ".mp4")
    if not os.path.exists(mp4): return f"falta {v}"
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp4], capture_output=True, text=True).stdout)
    tmp = tempfile.mkdtemp(); w = f"{tmp}/m.wav"
    subprocess.run([sys.executable, os.path.join(B, "herramientas", "musica_variada.py"), w, f"{dur:.2f}", est, str(sem)], check=True, capture_output=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp4, "-i", w, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                    "-shortest", "-movflags", "+faststart", f"{tmp}/o.mp4"], check=True)
    os.replace(f"{tmp}/o.mp4", mp4)
    return f"ok {v} {est}"


if __name__ == "__main__":
    vs = sys.argv[1:] or list(ASIGNA)
    with ThreadPoolExecutor(8) as ex:
        for r in ex.map(uno, vs): print(r)
