"""Tutorial del Paz Club (Pastas Paz) con pantallas reales: mismo formato que el del Club La Presumida, en azul y rojo de Paz.
Uso: python3 tutorial_club_paz.py [--cuadros] -> clientes/pastaspaz/videos/tutorial-paz-club.mp4"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reel_club as rc
AZUL, ROJO, CREMA, TX = (28, 45, 110), (210, 40, 45), (250, 251, 255), (30, 40, 70)
rc.MOSTAZA, rc.MOSTAZA2, rc.CREMA, rc.BORDO, rc.TX = (205, 218, 242), (190, 205, 234), CREMA, AZUL, TX
rc.LOGO_CLUB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logo_paz_club_circ.png")
import tutorial_club as tc
from PIL import Image, ImageDraw
from reel_club_texto import tipeo, aparece
tc.BORDO, tc.CREMA, tc.TX, tc.MU = AZUL, CREMA, TX, (90, 100, 130)
B = tc.B; P = "../pastaspaz/club/"
tc.SALIDA = os.path.abspath(os.path.join(B, "..", "pastaspaz", "videos", "tutorial-paz-club.mp4"))

def e_final():
    L = rc.cargar("fotos/full/DdwM3KKjLVI.jpg", tc.W, tc.H, 0.5, 0.5); W = tc.W
    L = Image.blend(L, Image.new("RGB", L.size, (14, 22, 55)), 0.5)
    rc.logo_club(L, W // 2, 420, 330)
    def txt(im, t):
        dd = ImageDraw.Draw(im)
        dd.rounded_rectangle((W // 2 - 190, 620, W // 2 + 190, 715), 48, fill=CREMA)
        dd.text((W // 2, 667), "PASO 6", font=tc.sans(58, "Bold"), fill=AZUL, anchor="mm")
        f = tipeo(dd, W // 2, 790, "En el local,", tc.serif(120, 650), CREMA, t, 0.3)
        f = tipeo(dd, W // 2, 920, "decí tu DNI", tc.serif(120, 650), CREMA, t, f + 0.05)
        f = tipeo(dd, W // 2, 1130, "¡y a disfrutar!", tc.serif(136, 650, it=True), (255, 120, 110), t, f + 0.3)
        return aparece(im, lambda c, x: (tc.centrado(x, 1370, "Olivos · Gutiérrez 1186", tc.sans(62, "SemiBold"), CREMA),
                                         tc.centrado(x, 1460, "El clásico de Olivos hace 25 años", tc.sans(50, "Regular"), CREMA)), t, f + 0.2)
    return L, txt, 4.2

tc.ESCENAS = [
    tc.e_inicio,
    lambda: tc.escena_paso(1, "Desde Instagram", P + "perfil-ig.jpg", (565, 50, 905, 272), [(575, 248, 855, 268)], "Entrá al perfil", "y tocá el link"),
    lambda: tc.escena_paso(2, "Elegí el enlace", P + "ig-enlaces.jpg", (466, 232, 850, 358), [(472, 238, 845, 292)], "Tocá", "\"Paz Club\""),
    lambda: tc.escena_paso(3, "En la página del club", P + "alax-login.jpg", (500, 70, 985, 455), [(696, 404, 788, 437)], "Tocá", "\"Registrate\""),
    lambda: tc.escena_paso(4, "Tus datos", P + "alax-registro.jpg", (500, 70, 985, 530), [(505, 170, 978, 435), (505, 494, 978, 525)], "Completá tus datos", "y confirmá", 4.0),
    lambda: tc.escena_paso(5, "Tus beneficios", P + "alax-landing.jpg", (600, 310, 868, 590), [(734, 532, 862, 557)], "Elegí tu cupón y", "tocá \"Activar cupón\"", 3.8),
    e_final,
]
if __name__ == "__main__":
    if "--cuadros" in sys.argv:
        os.makedirs("/tmp/cx", exist_ok=True)
        for k, fn in enumerate(tc.ESCENAS):
            L, txt, s = fn(); txt(L.convert("RGB"), s - 0.1).save(f"/tmp/cx/paz-{k}.jpg", quality=80)
    else: tc.render()
