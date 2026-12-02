"""Semana 3 al 6/12/2026 con el catálogo (productos que todavía no salieron en la cuenta)."""
import os, sys, subprocess, tempfile
sys.path.insert(0, os.path.dirname(__file__))
from PIL import ImageDraw
import viral as v, piezas_v2 as pv

def tapa_texto(l1, l2, l3, l4):
    L = pv.fondo_estudio(1080, 1920, piso=0.999).convert("RGB"); d = ImageDraw.Draw(L)
    v.centrado(d, 260, l1, v.f("InterDisplay-Black.otf", 150), v.TERRA)
    v.centrado(d, 430, l2, v.f("InterDisplay-Black.otf", 150), v.TX)
    v.centrado(d, 660, l3, v.f("Inter-Medium.otf", 54), v.TX)
    v.placa(l4, 790, d, v.f("Inter-Bold.otf", 50), v.TERRA)
    return pv.sello(pv.firma(L), k=1.45)

def reel_mas_vendidos(items, salida):
    tmp = tempfile.mkdtemp(); partes = []
    def add(im, seg):
        p = f"{tmp}/{len(partes):02d}.mp4"; v.clip(im, seg, p); partes.append(p)
    add(tapa_texto("LOS MÁS", "PEDIDOS", "de la semana en el showroom", "Precio de fábrica vs Mercado Libre"), 2.5)
    v.ADIVINA[:] = items
    for n, a in enumerate(items, 1):
        add(v.cuadro_respuesta(a, n), 3.2)
    add(tapa_texto("¿Cuál", "te llevás?", "Comentá el número 1, 2, 3 o 4", "WhatsApp 11 4194-3328"), 3.0)
    open(f"{tmp}/l.txt", "w").write("".join(f"file '{p}'\n" for p in partes))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{tmp}/l.txt", "-c", "copy", f"{tmp}/c.mp4"], check=True)
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{tmp}/c.mp4"]))
    subprocess.run([sys.executable, os.path.join(pv.BASE, "..", "tallerfatima", "herramientas", "musica.py"), f"{tmp}/m.wav", str(dur + 0.5), "pop"], check=True)
    out = os.path.join(pv.BASE, "videos", "v2", salida)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{tmp}/c.mp4", "-i", f"{tmp}/m.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac",
                    "-shortest", "-movflags", "+faststart", out], check=True)
    print(out)

if __name__ == "__main__":
    v.ADIVINA[:] = [
        ("3163c740844a", "Poltrona de petiribí", "Tejida en hilo kraft", "$179.000", "$281.889"),
        ("dc195c0b70aa", "Alacena de pino 1,40 m", "Para colgar · sin pintar", "$75.900", "$149.900"),
        ("5ec9cb8975cc", "Mesa redonda 1,20 m", "Base central torneada", "$149.000", "$229.000"),
        ("baefb9aec7af", "Cocina completa 1,60 m", "Bajo mesada + alacena + mesada", "$319.000", "$539.000"),
    ]
    print(v.reel_adivina("1203-reel-adivina-precio-3.mp4"))
    print(v.carrusel_quincho([("2cc1c317aaac", "Sillón nórdico", "Madera de paraíso · matero", "$150.000"),
                              ("e2501e96318e", "2 sillones canasto", "En pana con tachas", "$220.000"),
                              ("7291f5310aa0", "Mesa ratona redonda", "Nórdica · paraíso lustrado", "$89.900")],
                             "1203-living", "¿Cuál va en", "tu living?"))
    print(v.historia_producto("a011dc19f679", "Banqueta de petiribí", "Tejida en hilo kraft", "$135.000", "$199.000",
                              "STOCK DISPONIBLE", "Efectivo o transferencia", "1204-historia-banqueta.jpg"))
    reel_mas_vendidos([("acbc18bd965c", "Bajo mesada 1,40 m", "Pino · con cajonera", "$105.900", "$139.900"),
                       ("9b4882eb25f1", "Mesa de luz flotante", "Pino · cajón y hueco", "$22.890", "$28.990"),
                       ("b4fde6d47e92", "Banqueta alta en cruz", "Pino · para barra", "$32.990", "$39.900"),
                       ("f4caa2158fad", "Bajo mesada + alacena", "Pino macizo · 1,40 m", "$145.000", "$249.800")],
                      "1204-reel-mas-pedidos.mp4")
    print(v.historia_producto("1f54a75ae2fb", "Despensero 4 puertas", "Pino macizo", "$119.900", "$169.900",
                              "HOY SÁBADO ABRIMOS DE 11 A 16", "Vení a verlo al showroom", "1205-historia-sabado.jpg"))
    print(v.carrusel_quincho([("db7039b4eafc", "Mesa de luz flotante", "Pino · 2 cajones", "$26.990"),
                              ("e75d32c9eb3d", "Banqueta taburete", "Pino · para desayunador", "$28.590"),
                              ("fe710a5e2a3f", "Despensero 40 cm", "Pino · cocina o comedor", "$75.500")],
                             "1205-regalos", "Regalá algo", "que dure años"))
    print(v.historia_producto("d2c56d78df98", "Ropero 0,80 m", "Pino macizo · con cajonera", "$120.000", "$169.900",
                              "STOCK DISPONIBLE", "Efectivo o transferencia", "1206-historia-ropero.jpg"))
    print(v.carrusel_quincho([("1ce5683ef2d5", "Mesa Restoration 1,60", "Francesa · pino doble base", "$359.000"),
                              ("87bebc43a45a", "Mesa Restoration 2,00", "Francesa · pino doble base", "$389.000"),
                              ("92ad151b59dc", "Mesa Restoration 2,40", "Francesa · pino doble base", "$429.000")],
                             "1206-mesas", "¿Cuántos son", "en Navidad?"))
