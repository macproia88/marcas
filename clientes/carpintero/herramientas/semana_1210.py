"""Semana 10–16/12/2026 (pedido de Juan 10/12: semana programada para mostrarle al cliente)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import viral as v
v.carrusel_quincho([
    ("a3ede1757b71", "Mesa 3,00 m + 14 sillas", "Pino macizo · sillas hindú reforzadas", "$529.000"),
    ("85534492375b", "Mesa italiana 2,00 x 1,00", "Pino · doble base central · para 8", "$199.000"),
    ("1eda63d55ad1", "Mesa plegable 2 m + 2 bancos", "Pino · se pliega y se guarda", "$139.900"),
], "1211-fiestas", "¿Dónde comen", "estas Fiestas?")
v.carrusel_quincho([
    ("eaec2522336e", "Redonda base torneada", "Pino · 1,00 m de diámetro", "$129.000"),
    ("ca71442b3e7e", "Redonda varillada", "Pino · 1,20 m de diámetro", "$169.000"),
    ("89224e368ef8", "Redonda varillada", "Paraíso lustrado · 1,20 m", "$489.000"),
], "1213-redondas", "¿Cuál pondrías", "en tu comedor?")
v.historia_producto("35cf44d98b5d", "Mesa plegable + 2 bancos", "Pino · 1,50 m · ideal quincho o patio", "$89.900", "$129.000",
                    "PARA EL VERANO", "Se pliega y se guarda en cualquier lado",
                    os.path.join(v.pv.BASE, "img", "viral", "1212-historia-plegable.jpg"))
print("ok")
