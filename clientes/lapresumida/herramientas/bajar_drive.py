"""Baja de Drive (carpetas compartidas por link) la sesión de fotos y reels de Black Coffee (dic 2025),
achica las fotos a 1600 px en fotos/sesion/ y los reels a 720p en videos/sesion/ (+ hoja de cuadros).
Lista: herramientas/drive_sesion.json {nombre: id}."""
import os, json, subprocess, urllib.request
from PIL import Image
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(B, "fotos", "sesion"); V = os.path.join(B, "videos", "sesion"); os.makedirs(F, exist_ok=True); os.makedirs(V, exist_ok=True)
TMP = "/tmp/drv"; os.makedirs(TMP, exist_ok=True)
for nombre, fid in json.load(open(os.path.join(B, "herramientas", "drive_sesion.json"))).items():
    url = f"https://drive.usercontent.google.com/download?id={fid}&export=download&confirm=t"
    p = os.path.join(TMP, nombre)
    try:
        open(p, "wb").write(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=180).read())
        tam = os.path.getsize(p)
        if nombre.startswith("REEL"):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p, "-vf", "scale=-2:720", "-c:v", "libx264", "-preset", "veryfast", "-crf", "26",
                            "-c:a", "aac", "-b:a", "96k", os.path.join(V, nombre + ".mp4")], check=True)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p, "-vf", "fps=1/2,scale=-2:240,tile=8x2", "-frames:v", "1",
                            os.path.join(V, nombre + "-cuadros.jpg")], check=True)
        else:
            src = p
            if nombre.startswith("IMG_"):  # CR2: se usa la vista previa JPG que trae adentro
                subprocess.run(f"exiftool -b -PreviewImage '{p}' > '{p}.jpg'", shell=True, check=True); src = p + ".jpg"
            im = Image.open(src); im.draft("RGB", (1600, 1600)); im = im.convert("RGB")
            from PIL import ImageOps; im = ImageOps.exif_transpose(im); im.thumbnail((1600, 1600))
            im.save(os.path.join(F, nombre + ".jpg"), quality=85)
        print("ok", nombre, tam)
    except Exception as e:
        print("FALLO", nombre, e)
    finally:
        for q in (p, p + ".jpg"):
            if os.path.exists(q): os.remove(q)
