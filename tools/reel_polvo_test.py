"""Ciclo 2 · Día 5 — Lista rápida: 3 cosas que revisar en un polvo para SLM.
Formato: "¿Tu polvo pasa el test?" — 3 preguntas con casillas que se marcan en el beat,
marcador 0/3 → 3/3 arriba y cierre "Comenta POLVO" (interacción directa con la marca).
Uso: python3 tools/reel_polvo_test.py salida.mp4 [frames,coma] [dir_preview]
"""
import math, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS, DUR = 1080, 1920, 30, 22.5
N = int(DUR * FPS)
OUT = sys.argv[1]
PREVIEW = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None
U = "assets/fotos/"
F = "/usr/share/fonts/opentype/inter/"
def font(w, s): return ImageFont.truetype(F + f"Inter-{w}.otf", s)
fB = lambda s: font("Bold", s); fX = lambda s: font("ExtraBold", s); fM = lambda s: font("Medium", s)
ACC = (0, 160, 255); GOLD = (240, 195, 90); WHITE = (245, 248, 252); GREY = (175, 188, 205)
GREEN = (30, 200, 110); NAVY = (6, 10, 20)
BEAT = 60 / 112

def ease(t): t = max(0, min(1, t)); return 1 - (1 - t) ** 3
def ease_io(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)
def back(t):
    t = max(0, min(1, t)); c = 1.9; return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2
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
P_10 = cover(unbrand(U + "envase_10kg_placa.png", [(360, 525, 575, 610), (790, 150, 1040, 320)]), fx=0.45, fy=0.45)
P_CR = cover(U + "placa_coronas_impresas.jpg", fy=0.5)
P_PL1 = cover(U + "placa_impresa_maroco_1.jpg", fy=0.45)
P_VIT = cover(unbrand(U + "envases_vitrina.png", [(430, 320, 600, 400), (750, 0, 950, 140)]))
BL_VIT = P_VIT.filter(ImageFilter.GaussianBlur(24))
BL_PL = cover(U + "placa_impresa_maroco_2.jpg", fy=0.5).filter(ImageFilter.GaussianBlur(24))
LOGO = Image.open("assets/logo_maroco.png").convert("RGBA")
def logo(w): return LOGO.resize((w, int(LOGO.height * w / LOGO.width)), Image.LANCZOS)
LOGO_BIG, LOGO_SM, LOGO_MD = logo(820), logo(400), logo(760)

def kb(img, p, z0=1.0, z1=1.12, dx=0.0):
    z = z0 + (z1 - z0) * p
    cw = min(int(W * 1.18 / z), img.width); ch = min(int(H * 1.18 / z), img.height)
    cx = (img.width - cw) / 2 + dx * p * (img.width - cw) / 2; cy = (img.height - ch) / 2
    return img.crop((int(cx), int(cy), int(cx) + cw, int(cy) + ch)).resize((W, H), Image.BILINEAR)

def grad(top, bot):
    g = Image.new("L", (1, H))
    for y in range(H): g.putpixel((0, y), int(top + (bot - top) * y / H))
    return g.resize((W, H))
G_BOT = Image.merge("RGBA", [Image.new("L", (W, H), 6)] * 3 + [grad(70, 235)])
G_FLAT = Image.new("RGBA", (W, H), NAVY + (180,))

def ctext(d, y, txt, f, fill, a=1.0, dy=0, shadow=True, cx=W / 2):
    w = d.textlength(txt, font=f); x = cx - w / 2
    al = int(255 * max(0, min(1, a)))
    if shadow: d.text((x + 3, y + dy + 4), txt, font=f, fill=(0, 0, 0, int(al * 0.6)))
    d.text((x, y + dy), txt, font=f, fill=fill + (al,))

def paste_alpha(im, sprite, xy, a):
    if a <= 0: return
    s = sprite.copy(); s.putalpha(s.getchannel("A").point(lambda v: int(v * a)))
    im.alpha_composite(s, xy)

def tick(d, cx, cy, r, a, col=WHITE):
    d.line([(cx - r * .55, cy + r * .02), (cx - r * .12, cy + r * .45), (cx + r * .6, cy - r * .45)],
           fill=col + (int(255 * a),), width=max(5, int(r / 3.2)), joint="curve")

def box(d, cx, cy, r, a, done):
    """Casilla: vacía (borde) o marcada (verde con check)."""
    if a <= 0: return
    if done > 0:
        s = r * (0.6 + 0.4 * back(done))
        d.rounded_rectangle([cx - s, cy - s, cx + s, cy + s], int(s * .3), fill=GREEN + (int(255 * a),))
        tick(d, cx, cy, s * 0.95, a * min(1, done * 2))
    else:
        d.rounded_rectangle([cx - r, cy - r, cx + r, cy + r], int(r * .3), fill=NAVY + (int(150 * a),),
                            outline=WHITE + (int(230 * a),), width=max(4, r // 9))

# Escenas (s). Las marcas caen en el beat (múltiplos de BEAT ≈ 0.536 s).
S0 = (0, 2.8)          # gancho
QS = [(2.8, 7.2), (7.2, 11.6), (11.6, 16.0)]
S4 = (16.0, 18.8)      # resultado 3/3
S5 = (18.8, DUR)       # CTA
def mark_t(a): return a + 4 * BEAT   # check ~2.1 s después de la pregunta

QUESTIONS = [
    ("¿Qué aleación es?", "Co·Cr·Mo·W", ["Alta resistencia", "y biocompatibilidad"], 140),
    ("¿Tamaño de partícula?", "15–45 µm", ["Polvo para impresión", "3D láser fusión (SLM)"], 170),
    ("¿Sirve en tu impresora?", "Compatible", ["con las impresoras SLM", "dentales del mercado"], 140),
]

def frame(i):
    t = i / FPS
    im = Image.new("RGBA", (W, H), (8, 12, 22, 255))
    bgs = [(P_SHELF, S0, G_BOT, 1.0, 1.10, 0), (P_10, QS[0], G_BOT, 1.10, 1.0, 0),
           (P_CR, QS[1], G_BOT, 1.0, 1.12, 0), (P_PL1, QS[2], G_BOT, 1.12, 1.0, 0),
           (BL_VIT, S4, G_FLAT, 1.0, 1.06, 0), (BL_PL, S5, G_FLAT, 1.0, 1.06, 0)]
    for img, (a, b), ov, z0, z1, dx in bgs:
        if a - 0.01 <= t <= b + 0.01:
            al = ease(win(t, a, a + 0.25)) if a > 0 else 1
            frm = kb(img, win(t, a, b), z0, z1, dx).convert("RGBA")
            frm.alpha_composite(ov)
            im = frm if al >= 1 else Image.blend(im, frm, al)
    o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)

    # logo en esquina (durante las preguntas y resultado)
    if QS[0][0] <= t < S4[1]:
        a = fade(t, QS[0][0], S4[1], 0.4, 0.3)
        pl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(pl)
        dd.rounded_rectangle([W - LOGO_SM.width - 70, 50, W - 30, 50 + LOGO_SM.height + 30], 26, fill=NAVY + (int(170 * a),))
        im.alpha_composite(pl)
        paste_alpha(im, LOGO_SM, (W - LOGO_SM.width - 50, 65), a)

    # marcador superior: TEST DEL POLVO  [ ][ ][ ]  n/3
    if QS[0][0] <= t < S4[0]:
        a = fade(t, QS[0][0], S4[0], 0.4, 0.3)
        d.rounded_rectangle([40, 55, 560, 225], 30, fill=NAVY + (int(190 * a),), outline=ACC + (int(200 * a),), width=3)
        d.text((70, 72), "TEST DEL POLVO", font=fB(36), fill=GOLD + (int(255 * a),))
        n = sum(1 for (qa, qb) in QS if t >= mark_t(qa))
        for k, (qa, qb) in enumerate(QS):
            box(d, 105 + k * 100, 167, 32, a, ease(win(t, mark_t(qa), mark_t(qa) + 0.35)) if t >= mark_t(qa) else 0)
        d.text((410, 135), f"{n}/3", font=fX(60), fill=WHITE + (int(255 * a),))

    # 0 gancho
    a, b = S0
    if a <= t < b:
        la = fade(t, a, b, 0.5, 0.35)
        sc = 0.88 + 0.12 * ease(win(t, 0, 0.8))
        lg = LOGO_BIG.resize((int(LOGO_BIG.width * sc), int(LOGO_BIG.height * sc)), Image.LANCZOS)
        pan = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dp = ImageDraw.Draw(pan)
        dp.rounded_rectangle([60, 180, W - 60, 460], 40, fill=NAVY + (int(190 * la),))
        im.alpha_composite(pan)
        paste_alpha(im, lg, ((W - lg.width) // 2, 320 - lg.height // 2), la)
        ha = fade(t, 0.1, b, 0.3, 0.35); dy = 30 * (1 - ease(win(t, .1, .55)))
        ctext(d, 1010, "Antes de comprar", fX(84), WHITE, ha, dy)
        ctext(d, 1110, "polvo para SLM:", fX(84), WHITE, ha, dy)
        p = back(win(t, 0.6, 1.1)); x2 = fade(t, 0.6, b, .25, .35)
        if x2 > 0:
            f = fX(int(100 * max(0.3, p))); txt = "¿PASA EL TEST?"
            tw = d.textlength(txt, font=f)
            d.rounded_rectangle([(W - tw) / 2 - 40, 1260, (W + tw) / 2 + 40, 1260 + f.size + 60], 40, fill=GOLD + (int(245 * x2),))
            ctext(d, 1280, txt, f, (10, 14, 22), x2, shadow=False)
        x3 = fade(t, 1.3, b, .3, .35)
        for k in range(3):
            box(d, W / 2 - 150 + k * 150, 1580, 48, x3, 0)
        ctext(d, 1665, "3 preguntas · 15 segundos", fM(44), GREY, x3)

    # 1-3 preguntas
    for k, ((a, b), (q, ans, sub, asz)) in enumerate(zip(QS, QUESTIONS)):
        if not (a <= t < b): continue
        x = fade(t, a, b, 0.4, 0.35)
        mt = mark_t(a)
        # tarjeta de pregunta
        d.rounded_rectangle([60, 880, 1020, 1100], 40, fill=NAVY + (int(215 * x),), outline=ACC + (int(230 * x),), width=4)
        d.ellipse([95, 935, 205, 1045], fill=GOLD + (int(250 * x),))
        f = fX(80); s = str(k + 1); bb = f.getbbox(s)
        d.text((150 - d.textlength(s, font=f) / 2, 990 - (bb[1] + bb[3]) / 2), s, font=f, fill=(10, 14, 22, int(255 * x)))
        fq = fX(64) if d.textlength(q, font=fX(64)) < 740 else fX(56)
        d.text((235, 990 - fq.size * 0.62), q, font=fq, fill=WHITE + (int(255 * x),))
        # casilla grande: vacía → marcada en el beat
        done = ease(win(t, mt, mt + 0.35)) if t >= mt else 0
        if t < mt:
            # "pensando": casilla vacía con pulso
            pr = 1 + 0.06 * math.sin((t - a) * 9)
            box(d, W / 2, 1270, int(70 * pr), fade(t, a + .5, b, .3, .3), 0)
        else:
            sz = asz
            while d.textlength(ans, font=fX(sz)) > 760: sz -= 4
            fa = fX(sz); aw = d.textlength(ans, font=fa); x0 = (W - (124 + 40 + aw)) / 2
            box(d, x0 + 62, 1300, 62, x, done)
            dy = 30 * (1 - ease(win(t, mt, mt + .4)))
            xa = x * ease(win(t, mt, mt + .3))
            bb = fa.getbbox(ans)
            d.text((x0 + 164, 1300 - (bb[1] + bb[3]) / 2 + dy), ans, font=fa, fill=GOLD + (int(255 * xa),))
            x2 = x * ease(win(t, mt + .35, mt + .75))
            d.rounded_rectangle([60, 1470, 1020, 1470 + 120 * len(sub) + 30], 36, fill=NAVY + (int(210 * x2),),
                                outline=ACC + (int(220 * x2),), width=3)
            for j, sline in enumerate(sub):
                ctext(d, 1495 + 120 * j, sline, fB(58), WHITE, x2, shadow=False)

    # 4 resultado
    a, b = S4
    if a <= t < b:
        x = fade(t, a, b, 0.35, 0.3)
        p = back(win(t, a, a + 0.5))
        f = fX(int(230 * max(0.3, p)))
        ctext(d, 330, "3/3", f, GREEN, x)
        ctext(d, 600, "¡PASA EL TEST!", fX(96), WHITE, x)
        ctext(d, 760, "Polvo Cro-Co de MAROCO", fB(64), GOLD, x)
        for k, txt in enumerate(["Aleación CoCrMoW", "Partícula 15–45 µm", "Frascos de 5 kg y 10 kg", "Envíos a todo el Perú"]):
            st = a + .25 + k * BEAT / 2; xx = fade(t, st, b, .3, .3)
            if xx <= 0: continue
            y = 920 + k * 185
            d.rounded_rectangle([110, y, 970, y + 145], 40, fill=(10, 18, 34, int(215 * xx)), outline=ACC + (int(230 * xx),), width=3)
            box(d, 195, y + 72, 40, xx, 1)
            d.text((270, y + 42), txt, font=fB(56), fill=WHITE + (int(255 * xx),))

    # 5 CTA
    a, b = S5
    if t >= a:
        x = ease(win(t, a, a + .45))
        pan = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dp = ImageDraw.Draw(pan)
        dp.rectangle([0, 0, W, H], fill=NAVY + (int(200 * x),))
        im.alpha_composite(pan)
        paste_alpha(im, LOGO_MD, ((W - LOGO_MD.width) // 2, 260), x)
        ctext(d, 600, "¿Quieres cotizar?", fX(84), WHITE, x)
        xc = ease(win(t, a + .3, a + .7))
        txt = "Comenta POLVO"; f = fX(92); tw = d.textlength(txt, font=f)
        d.rounded_rectangle([(W - tw) / 2 - 45, 720, (W + tw) / 2 + 45, 850], 65, fill=GOLD + (int(245 * xc),))
        ctext(d, 735, txt, f, (10, 14, 22), xc, shadow=False)
        ctext(d, 890, "o escríbenos directo", fM(48), GREY, xc)
        x2 = ease(win(t, a + .6, a + 1.1))
        pulse = 1 + 0.035 * math.sin((t - a) * 5) if t > a + 1.1 else 1
        bw, bh = int(900 * pulse), int(250 * pulse); by = 1000
        d.rounded_rectangle([(W - bw) // 2, by, (W + bw) // 2, by + bh], 60, fill=(37, 211, 102, int(255 * x2)))
        ctext(d, by + 30, "WhatsApp / Llamadas", fB(46), WHITE, x2, shadow=False)
        ctext(d, by + 95, "988 691 137", fX(108), WHITE, x2, shadow=False)
        x3 = ease(win(t, a + 1.0, a + 1.5))
        ctext(d, 1340, "Guarda este test para tu próxima compra", fM(42), GREY, x3)
        ctext(d, 1480, "MAROCO IMPORTACIONES S.A.C.", fB(48), WHITE, x3)
        ctext(d, 1550, "Láser Fusión 3D · Lima, Perú", fM(44), GOLD, x3)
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
