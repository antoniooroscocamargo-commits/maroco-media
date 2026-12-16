"""Reel día 14 – 🇩🇴 RD: trabajos reales impresos en SLM (formato "zoom al detalle").
Uso: python3 tools/reel_rd_resultados.py salida.mp4 [frames_preview,...] [dir_preview]
Basado en tools/reel_referencia.py / reel_rd.py (mismo estilo). WhatsApp con +51 (post para RD)."""
import math, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS, DUR = 1080, 1920, 30, 22.0
N = int(DUR * FPS)
OUT = sys.argv[1]
PREVIEW = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None
U = "assets/fotos/"
F = "/usr/share/fonts/opentype/inter/"
def font(w, s): return ImageFont.truetype(F + f"Inter-{w}.otf", s)
fB = lambda s: font("Bold", s); fX = lambda s: font("ExtraBold", s); fM = lambda s: font("Medium", s)
ACC = (0, 160, 255); GOLD = (240, 195, 90); WHITE = (245, 248, 252); GREY = (175, 188, 205)
RD_BLUE = (0, 45, 98); RD_RED = (206, 17, 38)

def ease(t): t = max(0, min(1, t)); return 1 - (1 - t) ** 3
def ease_io(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)
def win(t, a, b): return (t - a) / (b - a)
def fade(t, a, b, fi=0.5, fo=0.5): return ease(win(t, a, a + fi)) * (1 - ease(win(t, b - fo, b)))

def cover(path, scale=1.18, fx=0.5, fy=0.5):
    im = Image.open(path).convert("RGB")
    tw, th = int(W * scale), int(H * scale)
    r = max(tw / im.width, th / im.height)
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    x = int((im.width - tw) * fx); y = int((im.height - th) * fy)
    return im.crop((x, y, x + tw, y + th))

# Fotos originales para "zoom al detalle" (ventana 9:16 que viaja de vista completa a un detalle)
RAW1 = Image.open(U + "placa_impresa_maroco_1.jpg").convert("RGB")      # 1659x2212
RAW_CR = Image.open(U + "placa_coronas_impresas.jpg").convert("RGB")    # 1659x2212
P_BRIDGE = cover(U + "puente_impreso_slm.jpg", fy=0.55)
P_PLATE2 = cover(U + "placa_impresa_maroco_2.jpg")
BLUR2 = P_PLATE2.filter(ImageFilter.GaussianBlur(22))
LOGO = Image.open("assets/logo_maroco.png").convert("RGBA")
def logo(w): return LOGO.resize((w, int(LOGO.height * w / LOGO.width)), Image.LANCZOS)
LOGO_BIG, LOGO_SM, LOGO_MD = logo(860), logo(400), logo(760)

def zoomwin(img, c0, w0, c1, w1, p):
    """Ventana 9:16 centrada en c (x,y) de ancho w, interpolada entre 0 y 1."""
    p = ease_io(p)
    cx = c0[0] + (c1[0] - c0[0]) * p; cy = c0[1] + (c1[1] - c0[1]) * p
    w = w0 * (w1 / w0) ** p; h = w * H / W
    w = min(w, img.width, img.height * W / H); h = w * H / W
    x = min(max(cx - w / 2, 0), img.width - w); y = min(max(cy - h / 2, 0), img.height - h)
    return img.resize((W, H), Image.BILINEAR, box=(x, y, x + w, y + h))

def kb(img, p, z0=1.0, z1=1.12):
    z = z0 + (z1 - z0) * p
    cw = min(int(W * 1.18 / z), img.width); ch = min(int(H * 1.18 / z), img.height)
    cx = (img.width - cw) / 2; cy = (img.height - ch) / 2
    return img.crop((int(cx), int(cy), int(cx) + cw, int(cy) + ch)).resize((W, H), Image.BILINEAR)

def grad(top, bot):
    g = Image.new("L", (1, H))
    for y in range(H):
        k = y / H
        v = top * max(0, 1 - k / 0.22) + bot * max(0, (k - 0.55) / 0.45)
        g.putpixel((0, y), int(min(240, 25 + v)))
    return g.resize((W, H))
G_BOT = Image.merge("RGBA", [Image.new("L", (W, H), 6)] * 3 + [grad(130, 215)])
G_FLAT = Image.new("RGBA", (W, H), (6, 10, 20, 190))

def ctext(d, y, txt, f, fill, a=1.0, dy=0, shadow=True):
    w = d.textlength(txt, font=f); x = (W - w) / 2
    al = int(255 * max(0, min(1, a)))
    if shadow: d.text((x + 3, y + dy + 4), txt, font=f, fill=(0, 0, 0, int(al * 0.6)))
    d.text((x, y + dy), txt, font=f, fill=fill + (al,))

def paste_alpha(im, sprite, xy, a):
    if a <= 0: return
    s = sprite.copy(); s.putalpha(s.getchannel("A").point(lambda v: int(v * a)))
    im.alpha_composite(s, xy)

def pill(d, y, txt, a, col=ACC, f=None, solid=False):
    f = f or fB(58)
    w = d.textlength(txt, font=f); x0 = (W - w) / 2 - 50
    fill = col + (int(235 * a),) if solid else (6, 10, 20, int(215 * a))
    d.rounded_rectangle([x0, y, x0 + w + 100, y + 112], 56, fill=fill, outline=col + (int(255 * a),), width=4)
    d.text((x0 + 50, y + 22), txt, font=f, fill=WHITE + (int(255 * a),))

def flag(im, cx, cy, w, a):
    """Bandera RD simplificada (cuarteles azul/rojo + cruz blanca)."""
    if a <= 0: return
    h = int(w * 0.64); s = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(s)
    cw = int(w * 0.14); x0 = (w - cw) // 2; y0 = (h - cw) // 2
    d.rectangle([0, 0, w, h], fill=WHITE + (255,))
    d.rectangle([0, 0, x0, y0], fill=RD_BLUE + (255,)); d.rectangle([x0 + cw, y0 + cw, w, h], fill=RD_BLUE + (255,))
    d.rectangle([x0 + cw, 0, w, y0], fill=RD_RED + (255,)); d.rectangle([0, y0 + cw, x0, h], fill=RD_RED + (255,))
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w, h], max(6, w // 18), fill=255)
    s.putalpha(m)
    paste_alpha(im, s, (int(cx - w / 2), int(cy - h / 2)), a)

def zoom_badge(d, x, y, a):
    """Lupa + 'ZOOM' (indicador de acercamiento al detalle)."""
    al = int(255 * a)
    d.rounded_rectangle([x, y, x + 250, y + 84], 42, fill=(6, 10, 20, int(200 * a)), outline=GOLD + (al,), width=3)
    d.ellipse([x + 26, y + 18, x + 66, y + 58], outline=GOLD + (al,), width=6)
    d.line([(x + 61, y + 53), (x + 80, y + 72)], fill=GOLD + (al,), width=8)
    d.text((x + 100, y + 16), "ZOOM", font=fX(44), fill=WHITE + (al,))

# Escenas
S = [(0, 3.0), (3.0, 9.6), (9.6, 13.4), (13.4, 16.8), (16.8, 22.0)]
C_FULL = (830, 1150); W_FULL = 1244
# detalles en placa_impresa_maroco_1 (coordenadas de la foto original)
Z1 = [((330, 950), 640, "Estructuras reticulares"),   # rejilla izquierda
      ((790, 1330), 620, "Coronas"),                    # coronas al centro
      ((1130, 860), 700, "Barras sobre implantes"),     # barra derecha
      ((1060, 1720), 900, "Impreso por MAROCO")]           # logo impreso

def scene2_bg(t):
    a, b = S[1]
    seg = (b - a) / len(Z1); k = min(int((t - a) / seg), len(Z1) - 1)
    p = (t - a - k * seg) / seg
    prev = (C_FULL, W_FULL) if k == 0 else Z1[k - 1][:2]
    cur = Z1[k][:2]
    return zoomwin(RAW1, prev[0], prev[1], cur[0], cur[1], min(1, p / 0.55)), k, p

def frame(i):
    t = i / FPS
    im = Image.new("RGBA", (W, H), (8, 12, 22, 255))
    # fondos
    if t < S[0][1]:
        frm = zoomwin(RAW_CR, (830, 1250), 1100, (820, 1150), 860, win(t, 0, S[0][1])).convert("RGBA")
        frm.alpha_composite(G_BOT); im = frm
    if S[1][0] - 0.01 <= t < S[1][1]:
        bg, k, p = scene2_bg(t)
        frm = bg.convert("RGBA"); frm.alpha_composite(G_BOT)
        al = ease(win(t, S[1][0], S[1][0] + 0.25))
        im = frm if al >= 1 else Image.blend(im, frm, al)
    if S[2][0] - 0.01 <= t < S[2][1]:
        frm = zoomwin(RAW_CR, (830, 1150), 1244, (700, 1000), 760, win(t, *S[2])).convert("RGBA")
        frm.alpha_composite(G_BOT)
        al = ease(win(t, S[2][0], S[2][0] + 0.25)); im = frm if al >= 1 else Image.blend(im, frm, al)
    if S[3][0] - 0.01 <= t < S[3][1]:
        frm = kb(P_BRIDGE, win(t, *S[3]), 1.0, 1.12).convert("RGBA"); frm.alpha_composite(G_BOT)
        al = ease(win(t, S[3][0], S[3][0] + 0.25)); im = frm if al >= 1 else Image.blend(im, frm, al)
    if t >= S[4][0] - 0.01:
        frm = kb(BLUR2, win(t, *S[4]), 1.0, 1.06).convert("RGBA"); frm.alpha_composite(G_FLAT)
        al = ease(win(t, S[4][0], S[4][0] + 0.3)); im = frm if al >= 1 else Image.blend(im, frm, al)

    o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)

    # logo en esquina (escenas intermedias)
    if 3.0 <= t < 16.8:
        a = fade(t, 3.0, 16.8, 0.4, 0.3)
        pl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(pl)
        dd.rounded_rectangle([W - LOGO_SM.width - 70, 50, W - 30, 50 + LOGO_SM.height + 30], 26,
                             fill=(6, 10, 20, int(170 * a)))
        im.alpha_composite(pl)
        paste_alpha(im, LOGO_SM, (W - LOGO_SM.width - 50, 65), a)

    # 1 gancho (0–3 s)
    a, b = S[0]
    if a <= t < b:
        la = fade(t, a, b, 0.4, 0.35)
        sc = 0.88 + 0.12 * ease(win(t, 0, 0.7))
        lg = LOGO_BIG.resize((int(LOGO_BIG.width * sc), int(LOGO_BIG.height * sc)), Image.LANCZOS)
        pan = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(pan).rounded_rectangle(
            [70, 120, W - 70, 380], 40, fill=(6, 10, 20, int(190 * la)))
        im.alpha_composite(pan)
        paste_alpha(im, lg, ((W - lg.width) // 2, 250 - lg.height // 2), la)
        ha = fade(t, 0.1, b, 0.3, 0.35); dy = 30 * (1 - ease(win(t, .1, .5)))
        flag(im, W // 2, 1150, int(200 * (0.7 + 0.3 * ease(win(t, .1, .5)))), ha)
        ctext(d, 1270, "Labs de RD:", fX(100), GOLD, ha, dy)
        ctext(d, 1385, "mira lo que sale", fX(96), WHITE, ha, dy)
        ctext(d, 1495, "de UNA impresión", fX(96), WHITE, ha, dy)
        x2 = fade(t, 0.8, b, .35, .35)
        pill(d, 1660, "Metal impreso en SLM ↓", x2, solid=True, f=fB(56))

    # 2 zoom al detalle (placa completa)
    a, b = S[1]
    if a <= t < b:
        _, k, p = scene2_bg(t)
        x0 = fade(t, a, b, .4, .3)
        zoom_badge(d, 50, 70, x0)
        last = k == len(Z1) - 1
        if not last: ctext(d, 1300, "Una sola placa", fM(56), GREY, x0)
        lab = Z1[k][2]
        la = ease(win(p, 0.35, 0.55)) * (1 - ease(win(p, 0.9, 1.0)) if k < len(Z1) - 1 else 1)
        if k == len(Z1) - 1: la *= fade(t, a, b, .01, .3)
        pill(d, 1640 if last else 1390, lab, la, col=GOLD, f=fX(68))
        # barra de progreso de detalles
        for j in range(len(Z1)):
            c = ACC if j <= k else (60, 70, 90)
            yb = 1790 if last else 1580
            d.rounded_rectangle([190 + j * 180, yb, 190 + j * 180 + 160, yb + 14], 7, fill=c + (int(255 * x0),))

    # 3 coronas y puentes
    a, b = S[2]
    if a <= t < b:
        x = fade(t, a, b)
        ctext(d, 1240, "Coronas y puentes", fX(92), WHITE, x, 30 * (1 - ease(win(t, a, a + .5))))
        ctext(d, 1350, "en CoCrMoW", fX(92), GOLD, x, 30 * (1 - ease(win(t, a, a + .5))))
        x2 = fade(t, a + .5, b)
        pill(d, 1510, "Polvo Cro-Co · 15–45 µm", x2, f=fB(56))

    # 4 puente: aplicaciones (texto arriba para no tapar el puente)
    a, b = S[3]
    if a <= t < b:
        x = fade(t, a, b)
        ctext(d, 300, "Estructuras", fX(84), WHITE, x)
        ctext(d, 400, "metal-cerámica", fX(104), GOLD, x, 30 * (1 - ease(win(t, a, a + .5))))
        for j, txt in enumerate(["Esqueléticos (PPR)", "Barras sobre implantes"]):
            st = a + .5 + j * .35; x2 = fade(t, st, b, .4, .4)
            pill(d, 580 + j * 145, txt, x2, solid=True, f=fB(54))

    # 5 CTA RD (+51)
    a, b = S[4]
    if t >= a:
        x = ease(win(t, a, a + .5))
        paste_alpha(im, LOGO_MD, ((W - LOGO_MD.width) // 2, 230), x)
        ctext(d, 530, "Impresora SLM MCUBE", fB(62), WHITE, x)
        ctext(d, 610, "+ Polvo Cro-Co para tu lab", fB(62), GOLD, x)
        flag(im, W // 2, 790, 150, ease(win(t, a + .2, a + .7)))
        ctext(d, 880, "COTIZA DESDE RD", fX(86), WHITE, ease(win(t, a + .2, a + .7)))
        x2 = ease(win(t, a + .4, a + .9))
        pulse = 1 + 0.035 * math.sin((t - a) * 5) if t > a + .9 else 1
        bw, bh = int(940 * pulse), int(250 * pulse); by = 1010
        d.rounded_rectangle([(W - bw) // 2, by, (W + bw) // 2, by + bh], 60, fill=(37, 211, 102, int(255 * x2)))
        ctext(d, by + 30, "WhatsApp / Llamadas", fB(46), WHITE, x2, shadow=False)
        ctext(d, by + 95, "+51 988 691 137", fX(100), WHITE, x2, shadow=False)
        x3 = ease(win(t, a + .8, a + 1.3))
        ctext(d, 1340, "Asesoría, cotización y demostración", fM(44), GREY, x3)
        ctext(d, 1500, "MAROCO IMPORTACIONES S.A.C.", fB(48), WHITE, x3)
        ctext(d, 1570, "Láser Fusión 3D · Lima, Perú", fM(44), GOLD, x3)
    im.alpha_composite(o)
    return im.convert("RGB")

if PREVIEW:
    for i in PREVIEW: frame(i).save(f"{sys.argv[3] if len(sys.argv) > 3 else '.'}/p_{i}.jpg", quality=85)
    sys.exit()
p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                      "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                      "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
for i in range(N): p.stdin.write(frame(i).tobytes())
p.stdin.close(); sys.exit(p.wait())
