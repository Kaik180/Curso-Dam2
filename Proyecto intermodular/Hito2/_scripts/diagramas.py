"""Genera los tres diagramas de la memoria (Hito 2) con Pillow.

Salida: ../diagramas/*.png
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(__file__), "..", "diagramas")
FONT = r"C:\Windows\Fonts\calibri.ttf"
FONT_B = r"C:\Windows\Fonts\calibrib.ttf"
FONT_I = r"C:\Windows\Fonts\calibrii.ttf"

INK = (30, 41, 59)
BLUE = (30, 90, 160)
BLUE_BG = (232, 241, 252)
GREEN = (22, 120, 90)
GREEN_BG = (226, 245, 238)
GREY = (120, 130, 145)
GREY_BG = (244, 246, 248)
ORANGE = (200, 110, 20)
ORANGE_BG = (255, 244, 226)


def f(size, bold=False, italic=False):
    return ImageFont.truetype(FONT_B if bold else (FONT_I if italic else FONT), size)


def text_c(d, xy, text, font, fill=INK, spacing=6):
    d.multiline_text(xy, text, font=font, fill=fill, anchor="mm", align="center", spacing=spacing)


def arrow(d, p1, p2, color=INK, width=4, dashed=False, head=True, head_size=22):
    x1, y1 = p1
    x2, y2 = p2
    dist = math.hypot(x2 - x1, y2 - y1)
    if dist == 0:
        return
    ux, uy = (x2 - x1) / dist, (y2 - y1) / dist
    end = (x2 - ux * (head_size * 0.8 if head else 0), y2 - uy * (head_size * 0.8 if head else 0))
    if dashed:
        pos, on = 0.0, True
        seg = 18
        while pos < dist:
            nxt = min(pos + seg, dist)
            if on:
                d.line([(x1 + ux * pos, y1 + uy * pos), (x1 + ux * nxt, y1 + uy * nxt)], fill=color, width=width)
            pos, on = nxt, not on
    else:
        d.line([p1, end], fill=color, width=width)
    if head:
        px, py = -uy, ux
        d.polygon(
            [
                (x2, y2),
                (x2 - ux * head_size + px * head_size * 0.45, y2 - uy * head_size + py * head_size * 0.45),
                (x2 - ux * head_size - px * head_size * 0.45, y2 - uy * head_size - py * head_size * 0.45),
            ],
            fill=color,
        )


def dashed_rect(d, box, color, width=3, dash=16):
    x1, y1, x2, y2 = box
    for (a, b) in [((x1, y1), (x2, y1)), ((x2, y1), (x2, y2)), ((x2, y2), (x1, y2)), ((x1, y2), (x1, y1))]:
        dist = math.hypot(b[0] - a[0], b[1] - a[1])
        ux, uy = (b[0] - a[0]) / dist, (b[1] - a[1]) / dist
        pos, on = 0.0, True
        while pos < dist:
            nxt = min(pos + dash, dist)
            if on:
                d.line([(a[0] + ux * pos, a[1] + uy * pos), (a[0] + ux * nxt, a[1] + uy * nxt)], fill=color, width=width)
            pos, on = nxt, not on


def ellipse_edge(cx, cy, rx, ry, target):
    tx, ty = target
    dx, dy = tx - cx, ty - cy
    if dx == 0 and dy == 0:
        return cx, cy
    t = 1.0 / math.sqrt((dx / rx) ** 2 + (dy / ry) ** 2)
    return cx + dx * t, cy + dy * t


def stick(d, cx, cy, label, color=INK):
    d.ellipse([cx - 30, cy - 120, cx + 30, cy - 60], outline=color, width=6)
    d.line([(cx, cy - 60), (cx, cy + 40)], fill=color, width=6)
    d.line([(cx - 55, cy - 30), (cx + 55, cy - 30)], fill=color, width=6)
    d.line([(cx, cy + 40), (cx - 45, cy + 120)], fill=color, width=6)
    d.line([(cx, cy + 40), (cx + 45, cy + 120)], fill=color, width=6)
    text_c(d, (cx, cy + 165), label, f(34, True), color)


# --------------------------------------------------------------------------- casos de uso
def casos_de_uso():
    W, H = 2000, 1440
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)

    # sistema
    d.rounded_rectangle([480, 40, 1520, 950], radius=24, outline=BLUE, width=4, fill=(250, 252, 255))
    text_c(d, (1000, 80), "LeadCraft AI · Web con IA y app de citas (MVP)", f(36, True), BLUE)

    stick(d, 220, 430, "Cliente final")
    stick(d, 1780, 430, "Comerciante")

    ucs = {
        "login": (1000, 190, "Registrarse / iniciar sesión", False),
        "serv": (800, 340, "Consultar servicios\ny horario del negocio", False),
        "reservar": (800, 490, "Reservar cita", True),
        "misCitas": (800, 640, "Consultar mis citas", False),
        "cancelar": (800, 790, "Cancelar cita", False),
        "gServ": (1230, 340, "Gestionar servicios\ny horarios", False),
        "agenda": (1230, 490, "Gestionar agenda\n(confirmar, cancelar,\ncompletar)", False),
        "genWeb": (1230, 640, "Generar, revisar y\npublicar la web con IA", True),
    }
    rx, ry = 200, 62
    for key, (cx, cy, label, main) in ucs.items():
        fill = GREEN_BG if main else BLUE_BG
        col = GREEN if main else BLUE
        r_x = rx + (20 if main else 0)
        d.ellipse([cx - r_x, cy - ry, cx + r_x, cy + ry], fill=fill, outline=col, width=4 if main else 3)
        text_c(d, (cx, cy), label, f(30, main), INK, spacing=2)
        ucs[key] = (cx, cy, label, main, r_x)

    def link(actor_xy, key, color=INK):
        cx, cy, _, _, r_x = ucs[key]
        p = ellipse_edge(cx, cy, r_x, ry, actor_xy)
        d.line([actor_xy, p], fill=color, width=3)

    # el login se conecta desde la cabeza de cada actor para no cruzar otros casos
    link((250, 330), "login")
    link((1750, 330), "login")
    for k in ["serv", "reservar", "misCitas", "cancelar"]:
        cy = ucs[k][1]
        link((280, max(380, min(540, cy - 40))), k)
    for k in ["gServ", "agenda", "genWeb"]:
        cy = ucs[k][1]
        link((1720, max(380, min(540, cy - 40))), k)

    # nota sobre sesión
    text_c(d, (1000, 905), "Salvo el registro y el login, todos los casos requieren sesión iniciada (JWT).",
           f(26, italic=True), GREY)

    # ampliaciones
    dashed_rect(d, (480, 1010, 1520, 1320), GREY, width=3)
    text_c(d, (1000, 1045), "Ampliaciones futuras (fuera del MVP)", f(30, True), GREY)
    ext = [(710, 1180, "Importar datos\nde Google Maps"), (1000, 1180, "Recordatorios\nautomáticos"), (1290, 1180, "Bot de\nWhatsApp")]
    for cx, cy, label in ext:
        # elipse discontinua simulada con segmentos
        for a in range(0, 360, 10):
            if (a // 10) % 2 == 0:
                x1 = cx + 135 * math.cos(math.radians(a)); y1 = cy + 70 * math.sin(math.radians(a))
                x2 = cx + 135 * math.cos(math.radians(a + 10)); y2 = cy + 70 * math.sin(math.radians(a + 10))
                d.line([(x1, y1), (x2, y2)], fill=GREY, width=3)
        text_c(d, (cx, cy), label, f(26), GREY, spacing=2)
    arrow(d, (1780, 640), (1520, 1170), color=GREY, width=3, dashed=True, head=False)

    # leyenda
    d.ellipse([60, 1340, 140, 1390], fill=GREEN_BG, outline=GREEN, width=4)
    d.text((160, 1365), "Casos de uso principales del MVP", font=f(26), fill=INK, anchor="lm")
    d.ellipse([60, 1395, 140, 1435], fill=BLUE_BG, outline=BLUE, width=3)
    d.text((160, 1415), "Resto de casos de uso del MVP", font=f(26), fill=INK, anchor="lm")

    img.save(os.path.join(OUT, "casos_uso.png"))


# --------------------------------------------------------------------------- arquitectura
def box(d, xy, title, lines, fill, outline, title_size=32, line_size=26, dashed=False):
    x1, y1, x2, y2 = xy
    if dashed:
        d.rounded_rectangle(xy, radius=18, fill=GREY_BG)
        dashed_rect(d, xy, outline, width=3)
    else:
        d.rounded_rectangle(xy, radius=18, fill=fill, outline=outline, width=4)
    d.text(((x1 + x2) // 2, y1 + 38), title, font=f(title_size, True), fill=outline, anchor="mm")
    y = y1 + 90
    for ln in lines:
        d.text(((x1 + x2) // 2, y), ln, font=f(line_size), fill=INK, anchor="mm")
        y += line_size + 14


def arquitectura():
    W, H = 2000, 1200
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)

    # marco de la nube
    d.rounded_rectangle([760, 60, 1960, 910], radius=26, outline=ORANGE, width=4, fill=ORANGE_BG)
    d.text((790, 100), "Servidor en la nube (proveedor por decidir en el Hito 3)", font=f(30, True), fill=ORANGE, anchor="lm")

    # cliente
    box(d, (40, 260, 520, 720), "App móvil (Flutter)",
        ["Pantallas: login, servicios,", "reservar, mis citas, agenda,", "generar y publicar la web", "", "Estado: Provider", "Cliente HTTP (paquete http)", "Token JWT en almacenamiento", "seguro del dispositivo"],
        BLUE_BG, BLUE)

    # API
    d.rounded_rectangle([810, 150, 1500, 880], radius=18, fill=(255, 255, 255), outline=GREEN, width=4)
    d.text((1155, 190), "API REST (Spring Boot, Java)", font=f(32, True), fill=GREEN, anchor="mm")
    layers = [
        ("Seguridad: Spring Security + JWT + BCrypt", 250),
        ("Controladores REST (/api/...)\ny web pública del negocio", 360),
        ("Servicios: reglas de negocio\n(solapamiento de citas, estados)", 490),
        ("Repositorios (Spring Data JPA)", 620),
    ]
    for label, y in layers:
        h = 90 if "\n" in label else 70
        d.rounded_rectangle([850, y, 1460, y + h + 20], radius=10, fill=GREEN_BG, outline=GREEN, width=2)
        text_c(d, (1155, y + (h + 20) // 2), label, f(25), INK, spacing=2)
    for i in range(len(layers) - 1):
        ya = layers[i][1] + (110 if "\n" in layers[i][0] else 90)
        yb = layers[i + 1][1]
        arrow(d, (1155, ya), (1155, yb), color=GREEN, width=3, head_size=14)
    arrow(d, (1155, 710), (1155, 740), color=GREEN, width=3, head_size=14)
    # última fila: tarea programada + cliente de IA
    for x1, x2, label in ((850, 1150, "Tarea programada\n(@Scheduled): cancelar\ncitas pendientes caducadas"),
                          (1160, 1460, "Cliente de IA:\ngenera la web con los\ndatos del negocio")):
        d.rounded_rectangle([x1, 740, x2, 850], radius=10, fill=GREEN_BG, outline=GREEN, width=2)
        text_c(d, ((x1 + x2) // 2, 795), label, f(22), INK, spacing=2)

    # BD
    box(d, (1580, 540, 1930, 740), "Base de datos MySQL",
        ["usuario, negocio, servicio,", "horario, cita, pagina_web", "Restricciones e índices"], (255, 255, 255), ORANGE, line_size=24)

    # documentacion
    d.rounded_rectangle([1580, 770, 1930, 860], radius=14, fill=(255, 255, 255), outline=GREY, width=3)
    text_c(d, (1755, 815), "Documentación OpenAPI\n(Swagger UI)", f(25), INK, spacing=2)
    arrow(d, (1500, 815), (1580, 815), color=GREY, width=3, head_size=14, dashed=True)

    # flechas principales
    arrow(d, (520, 480), (810, 480), color=INK, width=5)
    arrow(d, (810, 530), (520, 530), color=INK, width=5)
    text_c(d, (665, 430), "HTTPS\nJSON + JWT", f(26, True), INK, spacing=2)
    arrow(d, (1460, 625), (1580, 625), color=INK, width=5)
    arrow(d, (1580, 665), (1460, 665), color=INK, width=5)
    d.text((1540, 705), "JDBC", font=f(24, True), fill=INK, anchor="mm")

    # ampliaciones
    # servicio externo del MVP: modelo de IA
    d.rounded_rectangle([1140, 990, 1480, 1100], radius=14, fill="white", outline=ORANGE, width=4)
    text_c(d, (1310, 1045), "API del modelo de IA\n(Gemini, servicio externo)", f(25, True), ORANGE, spacing=2)
    arrow(d, (1310, 850), (1310, 990), color=INK, width=4, head_size=18)
    d.text((1330, 940), "HTTPS · JSON", font=f(24, True), fill=INK, anchor="lm")

    # ampliaciones
    dashed_rect(d, (1530, 960, 1980, 1180), GREY, width=3)
    for i, t in enumerate(["Google Maps /\nPlaces API", "WhatsApp\nBusiness"]):
        x = 1545 + i * 215
        d.rounded_rectangle([x, 990, x + 200, 1080], radius=12, outline=GREY, width=3, fill="white")
        text_c(d, (x + 100, 1035), t, f(23), GREY, spacing=2)
        arrow(d, (x + 100, 990), (1455 + i * 10, 880), color=GREY, width=3, dashed=True, head_size=16)
    text_c(d, (1755, 1135), "Ampliaciones futuras\n(fuera del MVP)", f(25, True), GREY, spacing=2)

    # usuarios
    text_c(d, (280, 170), "Comerciante y cliente final\nusan la misma app (el rol\ndecide las pantallas)", f(26, italic=True), GREY, spacing=2)

    img.save(os.path.join(OUT, "arquitectura.png"))


# --------------------------------------------------------------------------- modelo E-R
def entidad(d, x, y, w, name, attrs):
    row = 46
    head = 64
    h = head + row * len(attrs) + 12
    d.rounded_rectangle([x, y, x + w, y + h], radius=14, fill="white", outline=BLUE, width=4)
    d.rounded_rectangle([x, y, x + w, y + head], radius=14, fill=BLUE)
    d.rectangle([x, y + head - 14, x + w, y + head], fill=BLUE)
    d.text((x + w // 2, y + head // 2), name, font=f(34, True), fill="white", anchor="mm")
    for i, (a, kind) in enumerate(attrs):
        yy = y + head + 8 + i * row + row // 2
        tag = {"PK": "PK", "FK": "FK", "": ""}[kind]
        if tag:
            d.rounded_rectangle([x + 16, yy - 17, x + 70, yy + 17], radius=8, fill=ORANGE_BG if kind == "FK" else GREEN_BG,
                                outline=ORANGE if kind == "FK" else GREEN, width=2)
            d.text((x + 43, yy), tag, font=f(22, True), fill=ORANGE if kind == "FK" else GREEN, anchor="mm")
        d.text((x + 86, yy), a, font=f(28), fill=INK, anchor="lm")
    return (x, y, x + w, y + h)


def er():
    W, H = 2000, 1480
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    w = 480

    horario = entidad(d, 760, 30, w, "HORARIO", [("id", "PK"), ("negocio_id", "FK"), ("dia_semana (1-7)", ""), ("hora_inicio", ""), ("hora_fin", "")])
    usuario = entidad(d, 20, 440, w, "USUARIO", [("id", "PK"), ("nombre", ""), ("email (único)", ""), ("password_hash", ""), ("telefono", ""), ("rol", "")])
    negocio = entidad(d, 760, 440, w, "NEGOCIO", [("id", "PK"), ("propietario_id", "FK"), ("nombre", ""), ("direccion", ""), ("telefono", "")])
    servicio = entidad(d, 1500, 440, w, "SERVICIO", [("id", "PK"), ("negocio_id", "FK"), ("nombre", ""), ("descripcion", ""), ("duracion_min", ""), ("precio", "")])
    cita = entidad(d, 760, 940, w, "CITA", [("id", "PK"), ("cliente_final_id", "FK"), ("servicio_id", "FK"), ("inicio", ""), ("fin", ""), ("estado", ""), ("notas", ""), ("creada_en", "")])
    entidad(d, 1500, 30, w, "PAGINA_WEB", [("id", "PK"), ("negocio_id (único)", "FK"), ("contenido", ""), ("estado", ""), ("generada_en", "")])

    def rel(p1, p2, l1, l2, label, label_pos, off1=(0, 0), off2=(0, 0)):
        d.line([p1, p2], fill=INK, width=4)
        d.text((p1[0] + off1[0], p1[1] + off1[1]), l1, font=f(34, True), fill=ORANGE, anchor="mm")
        d.text((p2[0] + off2[0], p2[1] + off2[1]), l2, font=f(34, True), fill=ORANGE, anchor="mm")
        bb = d.textbbox(label_pos, label, font=f(26, italic=True), anchor="mm")
        d.rectangle([bb[0] - 8, bb[1] - 4, bb[2] + 8, bb[3] + 4], fill="white")
        d.text(label_pos, label, font=f(26, italic=True), fill=GREY, anchor="mm")

    rel((1000, 440), (1000, 336), "1", "N", "define", (1000, 388), (-30, -18), (-30, 18))
    rel((500, 600), (760, 600), "1", "N", "es propietario de", (630, 640), (28, -26), (-28, -26))
    rel((1240, 600), (1500, 600), "1", "N", "ofrece", (1370, 640), (28, -26), (-28, -26))
    rel((1240, 480), (1560, 336), "1", "1", "tiene su", (1400, 408), (28, -24), (-30, 26))
    rel((260, 792), (760, 1080), "1", "N", "reserva", (500, 960), (-28, 26), (-26, -30))
    rel((1740, 792), (1240, 1080), "1", "N", "se reserva en", (1500, 960), (28, 26), (26, -30))

    d.text((60, 1440), "PK = clave primaria · FK = clave foránea · 1 / N = cardinalidad de la relación", font=f(26, italic=True), fill=GREY, anchor="lm")
    img.save(os.path.join(OUT, "modelo_er.png"))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    casos_de_uso()
    arquitectura()
    er()
    print("diagramas ok")
