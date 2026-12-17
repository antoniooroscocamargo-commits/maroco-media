"""Reel ciclo 2 · día 1 – Polvo Cro-Co (CoCrMoW) 15–45 µm, formato "del polvo a la pieza" (transformación).
Gancho con intriga ("Esto es polvo de metal… mira en qué se convierte"), corte en el beat a las piezas
reales impresas, y recién después la ficha del polvo (empezar fuerte → intriga → recompensa).
Uso: python3 tools/reel_polvo_transformacion.py salida.mp4 [frames_preview,...] [dir_preview]
Basado en tools/reel_referencia.py (fondo azul oscuro, dorado, azul #00A0FF). Nicho: labs con SLM."""
import math, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS, DUR = 1080, 1920, 30, 23.0
N = int(DUR * FPS)
OUT = sys.argv[1]
PREVIEW = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None
U = "assets/fotos/"
F = "/usr/share/fonts/opentype/inter/"
def font(w, s): return ImageFont.truetype(F + f"Inter-{w}.otf", s)
fB = lambda s: font("Bold", s); fX = lambda s: font("ExtraBold", s); fM = lambda s: font("Medium", s)
ACC = (0, 160, 255); GOLD = (240, 195, 90); WHITE = (245, 248, 252); GREY = (175, 188, 205)

def ease(t): t = max(0, min(1, t)); return 1 - (1 - t) ** 3
def ease_io(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)
def win(t, a, b): return (t - a) / (b - a)
def fade(t, a, b, fi=0.5, fo=0.5): return ease(win(t, a, a + fi)) * (1 - ease(win(t, b - fo, b)))

def cover(src, scale=1.18, fx=0.5, fy=0.5):
    im = (Image.open(src) if isinstance(src, str) else src).convert("RGB")
    tw, th = int(W * scale), int(H * scale)
    r = max(tw / im.width, th / im.height)
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    x = int((im.width - tw) * fx); y = int((im.height - th) * fy)
    return im.crop((x, y, x + tw, y + th))

def unbrand(path, boxes):
    """Difumina la marca del proveedor (etiqueta y precinto): no debe ser protagonista."""
    im = Image.open(path).convert("RGB")
    bl = im.filter(ImageFilter.GaussianBlur(18))
    m = Image.new("L", im.size, 0); dm = ImageDraw.Draw(m)
    for b in boxes: dm.rounded_rectangle(b, 30, fill=255)
    m = m.filter(ImageFilter.GaussianBlur(14))
    return Image.composite(bl, im, m)

P_SHELF = cover(U + "estante_frascos_5kg.png", fy=0.4)
RAW_CR = Image.open(U + "placa_coronas_impresas.jpg").convert("RGB")
P_BRIDGE = cover(U + "puente_impreso_slm.jpg", fy=0.55)
P_10 = cover(unbrand(U + "envase_10kg_placa.png", [(360, 525, 575, 610), (790, 150, 1040, 320)]), fx=0.45, fy=0.45)
BL_10 = P_10.filter(ImageFilter.GaussianBlur(20))
P_PLACA2 = cover(U + "placa_impresa_maroco_2.jpg", fy=0.5)
BL_SHELF = P_SHELF.filter(ImageFilter.GaussianBlur(24))
LOGO = Image.open("assets/logo_maroco.png").convert("RGBA")
def logo(w): return LOGO.resize((w, int(LOGO.height * w / LOGO.width)), Image.LANCZOS)
LOGO_BIG, LOGO_SM, LOGO_MD = logo(760), logo(400), logo(760)

def zoomwin(img, c0, w0, c1, w1, p):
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
G_TOP = Image.merge("RGBA", [Image.new("L", (W, H), 6)] * 3 + [grad(230, 120)])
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

def element(d, cx, y, sym, name, a):
    """Casilla tipo tabla periódica."""
    al = int(255 * a); s = 190
    d.rounded_rectangle([cx - s / 2, y, cx + s / 2, y + s], 26, fill=(10, 18, 34, int(230 * a)), outline=GOLD + (al,), width=5)
    w = d.textlength(sym, font=fX(96)); d.text((cx - w / 2, y + 22), sym, font=fX(96), fill=WHITE + (al,))
    w = d.textlength(name, font=fM(30)); d.text((cx - w / 2, y + 140), name, font=fM(30), fill=GOLD + (al,))

BEAT = 60 / 112
CUT = 5 * BEAT  # corte en el beat (≈2.68 s)
S = [(0, CUT), (CUT, 7.0), (7.0, 10.6), (10.6, 15.4), (15.4, 18.4), (18.4, DUR)]

def layer(im, frm, t, a0, dur=0.25):
    al = ease(win(t, a0, a0 + dur))
    return frm if al >= 1 else Image.blend(im, frm, al)

def frame(i):
    t = i / FPS
    im = Image.new("RGBA", (W, H), (8, 12, 22, 255))
    if t < S[0][1]:
        frm = kb(P_SHELF, win(t, *S[0]), 1.0, 1.10).convert("RGBA"); frm.alpha_composite(G_BOT); im = frm
    if S[1][0] - 0.01 <= t < S[1][1]:
        frm = zoomwin(RAW_CR, (830, 1150), 1244, (760, 1100), 820, win(t, *S[1])).convert("RGBA")
        frm.alpha_composite(G_BOT); im = frm
    if S[2][0] - 0.01 <= t < S[2][1]:
        frm = kb(P_BRIDGE, win(t, *S[2]), 1.0, 1.12).convert("RGBA"); frm.alpha_composite(G_TOP)
        im = layer(im, frm, t, S[2][0])
    if S[3][0] - 0.01 <= t < S[3][1]:
        frm = kb(BL_10, win(t, *S[3]), 1.0, 1.06).convert("RGBA"); frm.alpha_composite(G_FLAT)
        im = layer(im, frm, t, S[3][0])
    if S[4][0] - 0.01 <= t < S[4][1]:
        frm = kb(P_PLACA2, win(t, *S[4]), 1.0, 1.10).convert("RGBA"); frm.alpha_composite(G_TOP)
        im = layer(im, frm, t, S[4][0])
    if t >= S[5][0] - 0.01:
        frm = kb(BL_SHELF, win(t, *S[5]), 1.0, 1.06).convert("RGBA"); frm.alpha_composite(G_FLAT)
        im = layer(im, frm, t, S[5][0], 0.3)
    # destello blanco en el corte del beat
    fl = max(0, 1 - abs(t - CUT) / 0.12)
    if fl > 0: im = Image.blend(im, Image.new("RGBA", (W, H), (255, 255, 255, 255)), 0.75 * fl)

    o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)

    # logo en esquina (escenas intermedias)
    if S[1][0] <= t < S[5][0]:
        a = fade(t, S[1][0], S[5][0], 0.4, 0.3)
        pl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(pl)
        dd.rounded_rectangle([W - LOGO_SM.width - 70, 50, W - 30, 50 + LOGO_SM.height + 30], 26,
                             fill=(6, 10, 20, int(170 * a)))
        im.alpha_composite(pl)
        paste_alpha(im, LOGO_SM, (W - LOGO_SM.width - 50, 65), a)

    # 1 gancho
    a, b = S[0]
    if a <= t < b:
        la = fade(t, a, b, 0.3, 0.15)
        pan = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(pan).rounded_rectangle(
            [110, 120, W - 110, 340], 40, fill=(6, 10, 20, int(190 * la)))
        im.alpha_composite(pan)
        paste_alpha(im, LOGO_BIG, ((W - LOGO_BIG.width) // 2, 230 - LOGO_BIG.height // 2), la)
        ha = fade(t, 0.05, b, 0.25, 0.15); dy = 30 * (1 - ease(win(t, .05, .4)))
        ctext(d, 1150, "Esto es", fX(96), WHITE, ha, dy)
        ctext(d, 1260, "POLVO DE METAL", fX(112), GOLD, ha, dy)
        x2 = fade(t, 1.1, b, .3, .15)
        ctext(d, 1440, "…mira en qué", fX(90), WHITE, x2, 20 * (1 - ease(win(t, 1.1, 1.4))))
        ctext(d, 1545, "se convierte ↓", fX(90), WHITE, x2, 20 * (1 - ease(win(t, 1.1, 1.4))))

    # 2 coronas (recompensa)
    a, b = S[1]
    if a <= t < b:
        x = fade(t, a + .1, b, .35, .35); dy = 30 * (1 - ease(win(t, a + .1, a + .5)))
        ctext(d, 1280, "Coronas y puentes", fX(96), WHITE, x, dy)
        ctext(d, 1395, "en CoCrMoW", fX(96), GOLD, x, dy)
        pill(d, 1560, "Impresos en SLM", fade(t, a + .7, b, .35, .35), solid=True, f=fB(58))

    # 3 aplicaciones (texto arriba para no tapar el puente)
    a, b = S[2]
    if a <= t < b:
        x = fade(t, a, b)
        ctext(d, 300, "Estructuras", fX(84), WHITE, x)
        ctext(d, 400, "metal-cerámica", fX(104), GOLD, x, 30 * (1 - ease(win(t, a, a + .5))))
        for j, txt in enumerate(["Esqueléticos (PPR)", "Barras sobre implantes"]):
            st = a + .5 + j * .35
            pill(d, 580 + j * 145, txt, fade(t, st, b, .4, .4), solid=True, f=fB(54))

    # 4 el secreto: el polvo
    a, b = S[3]
    if a <= t < b:
        x = fade(t, a, b, .4, .35)
        ctext(d, 300, "El origen de todo:", fM(58), GREY, x)
        ctext(d, 390, "Polvo Cro-Co", fX(124), GOLD, x, 30 * (1 - ease(win(t, a, a + .5))))
        for j, (sym, nm) in enumerate([("Co", "Cobalto"), ("Cr", "Cromo"), ("Mo", "Molibdeno"), ("W", "Tungsteno")]):
            st = a + .4 + j * .2
            element(d, 195 + j * 230, 640 + 30 * (1 - ease(win(t, st, st + .4))), sym, nm, fade(t, st, b, .35, .35))
        x2 = fade(t, a + 1.4, b, .4, .35)
        d.rounded_rectangle([110, 960, W - 110, 1230], 40, fill=(10, 18, 34, int(225 * x2)), outline=ACC + (int(230 * x2),), width=4)
        ctext(d, 990, "Tamaño de partícula", fM(50), GREY, x2, shadow=False)
        ctext(d, 1060, "15–45 µm", fX(128), WHITE, x2, shadow=False)
        x3 = fade(t, a + 2.0, b, .4, .35)
        ctext(d, 1300, "Alta resistencia", fX(70), WHITE, x3)
        ctext(d, 1385, "y biocompatibilidad", fX(70), GOLD, x3)

    # 5 compatibilidad + presentaciones
    a, b = S[4]
    if a <= t < b:
        x = fade(t, a, b, .4, .35); dy = 30 * (1 - ease(win(t, a, a + .5)))
        ctext(d, 270, "Compatible con las", fX(76), WHITE, x, dy)
        ctext(d, 365, "impresoras SLM dentales", fX(76), WHITE, x, dy)
        ctext(d, 460, "del mercado", fX(76), GOLD, x, dy)
        pill(d, 610, "Frascos de 5 kg y 10 kg", fade(t, a + .6, b, .35, .35), col=GOLD, f=fX(60))

    # 6 CTA
    a, b = S[5]
    if t >= a:
        x = ease(win(t, a, a + .5))
        paste_alpha(im, LOGO_MD, ((W - LOGO_MD.width) // 2, 230), x)
        ctext(d, 540, "Polvo Cro-Co para SLM", fX(74), WHITE, x)
        ctext(d, 635, "CoCrMoW · 15–45 µm", fB(60), GOLD, x)
        x2 = ease(win(t, a + .3, a + .8))
        pulse = 1 + 0.035 * math.sin((t - a) * 5) if t > a + .8 else 1
        bw, bh = int(900 * pulse), int(250 * pulse); by = 820
        d.rounded_rectangle([(W - bw) // 2, by, (W + bw) // 2, by + bh], 60, fill=(37, 211, 102, int(255 * x2)))
        ctext(d, by + 30, "Cotiza por WhatsApp", fB(48), WHITE, x2, shadow=False)
        ctext(d, by + 95, "988 691 137", fX(112), WHITE, x2, shadow=False)
        x3 = ease(win(t, a + .7, a + 1.2))
        ctext(d, 1150, "Envíos a todo el Perú", fB(56), WHITE, x3)
        ctext(d, 1230, "Asesoría, cotización y demostración", fM(44), GREY, x3)
        ctext(d, 1420, "MAROCO IMPORTACIONES S.A.C.", fB(48), WHITE, x3)
        ctext(d, 1490, "Láser Fusión 3D · Lima, Perú", fM(44), GOLD, x3)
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
