import math, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

W, H, FPS, DUR = 1080, 1920, 30, 21.43
N = int(DUR * FPS)
OUT = sys.argv[1]
PREVIEW = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None
U = "assets/fotos/"
F = "/usr/share/fonts/opentype/inter/"
def font(w, s): return ImageFont.truetype(F + f"Inter-{w}.otf", s)
fB = lambda s: font("Bold", s); fX = lambda s: font("ExtraBold", s); fM = lambda s: font("Medium", s)
ACC = (0, 160, 255); GOLD = (240, 195, 90); WHITE = (245, 248, 252); GREY = (175, 188, 205)

def ease(t): t = max(0, min(1, t)); return 1 - (1 - t) ** 3
def win(t, a, b): return (t - a) / (b - a)
def fade(t, a, b, fi=0.5, fo=0.5): return ease(win(t, a, a + fi)) * (1 - ease(win(t, b - fo, b)))

def cover(path, scale=1.18, fx=0.5, fy=0.5):
    im = (path if isinstance(path, Image.Image) else Image.open(path)).convert("RGB")
    tw, th = int(W * scale), int(H * scale)
    r = max(tw / im.width, th / im.height)
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    x = int((im.width - tw) * fx); y = int((im.height - th) * fy)
    return im.crop((x, y, x + tw, y + th))

def card(name, box, w):
    c = Image.open(U + name).convert("RGB").crop(box); h = int(c.height * w / c.width)
    return c.resize((w, h), Image.LANCZOS)
P_PLACA2 = cover(U + "placa_impresa_maroco_2.jpg", fy=0.5)
P_PLACA1 = cover(U + "placa_impresa_maroco_1.jpg", fy=0.5)
LOGO = Image.open("assets/logo_maroco.png")
def logo(w):
    return LOGO.resize((w, int(LOGO.height * w / LOGO.width)), Image.LANCZOS)
LOGO_BIG, LOGO_SM, LOGO_MD = logo(900), logo(430), logo(760)

def kb(img, p, z0=1.0, z1=1.12, dx=0.0):
    """Ken Burns: crop from oversized base and resize to W,H."""
    z = z0 + (z1 - z0) * p
    cw, ch = int(img.width / 1.18 / z * 1.18 / 1.18 * 1.0), 0
    cw = int(W * 1.18 / z); ch = int(H * 1.18 / z)
    cw = min(cw, img.width); ch = min(ch, img.height)
    cx = (img.width - cw) / 2 + dx * p * (img.width - cw) / 2
    cy = (img.height - ch) / 2
    return img.crop((int(cx), int(cy), int(cx) + cw, int(cy) + ch)).resize((W, H), Image.BILINEAR)

def grad_overlay(top=0, bot=200, strength=230):
    g = Image.new("L", (1, H))
    for y in range(H):
        k = y / H
        g.putpixel((0, y), int(top + (bot - top) * k))
    return g.resize((W, H))
G_BOT = Image.merge("RGBA", [Image.new("L", (W, H), 6)] * 3 + [grad_overlay(40, 235)])
G_FLAT = Image.new("RGBA", (W, H), (6, 10, 20, 175))

def ctext(d, y, txt, f, fill, a=1.0, dy=0, shadow=True):
    w = d.textlength(txt, font=f); x = (W - w) / 2
    al = int(255 * max(0, min(1, a)))
    if shadow: d.text((x + 3, y + dy + 4), txt, font=f, fill=(0, 0, 0, int(al * 0.6)))
    d.text((x, y + dy), txt, font=f, fill=fill + (al,))

def paste_alpha(im, sprite, xy, a):
    if a <= 0: return
    s = sprite.copy(); s.putalpha(s.getchannel("A").point(lambda v: int(v * a)))
    im.alpha_composite(s, xy)

def check(d, cx, cy, r, a):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(30, 200, 110, int(255 * a)))
    d.line([(cx - r * .45, cy), (cx - r * .1, cy + r * .38), (cx + r * .5, cy - r * .35)],
           fill=(255, 255, 255, int(255 * a)), width=max(4, r // 5), joint="curve")

def numdot(d, cx, cy, r, n, a, col):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col + (int(255 * a),))
    f = fX(int(r * 1.1)); tw = d.textlength(n, font=f); bb = f.getbbox(n)
    d.text((cx - tw / 2, cy - (bb[3] + bb[1]) / 2), n, font=f, fill=(10, 14, 22, int(255 * a)))

def tag(d, txt, y, col, a, fcol=(10, 14, 22)):
    f = fX(58); tw = d.textlength(txt, font=f)
    d.rounded_rectangle([(W - tw) / 2 - 40, y, (W + tw) / 2 + 40, y + 96], 48, fill=col + (int(245 * a),))
    ctext(d, y + 14, txt, f, fcol, a, shadow=False)




RED = (235, 70, 70)
def chip(d, x0, y, txt, a, col=GOLD, fcol=(10, 14, 22), fs=64):
    f = fX(fs); tw = d.textlength(txt, font=f)
    d.rounded_rectangle([x0, y, x0 + tw + 70, y + fs + 50], (fs + 50) // 2, fill=col + (int(245 * a),))
    d.text((x0 + 35, y + 22), txt, font=f, fill=fcol + (int(255 * a),))

def cad(d, t, a, b):
    """Dibujo vectorial animado de una arcada (estilo pantalla de diseño CAD)."""
    x = fade(t, a, b, .35, .3)
    if x <= 0: return
    cx, cy, R = W // 2, 1180, 330
    d.rounded_rectangle([110, 760, W - 110, 1600], 36, fill=(6, 14, 30, int(215 * x)), outline=ACC + (int(220 * x),), width=4)
    for gx in range(150, W - 110, 60): d.line([(gx, 780), (gx, 1580)], fill=(0, 160, 255, int(35 * x)), width=1)
    for gy in range(800, 1600, 60): d.line([(130, gy), (W - 130, gy)], fill=(0, 160, 255, int(35 * x)), width=1)
    p = ease(win(t, a + .2, a + 2.2)); nt = 12
    for k in range(nt):
        if k / nt > p: break
        ang = math.pi * (0.08 + 0.84 * k / (nt - 1))
        tx = cx - R * math.cos(ang); ty = cy - 0.9 * R * math.sin(ang) + 120
        r = 44 if k in (0, 1, 10, 11) else 36 if k in (2, 3, 8, 9) else 30
        d.ellipse([tx - r, ty - r * 1.1, tx + r, ty + r * 1.1], outline=GOLD + (int(255 * x),), width=5)
        d.ellipse([tx - r * .45, ty - r * .5, tx + r * .45, ty + r * .5], outline=ACC + (int(200 * x),), width=3)
    if p > 0.95:
        xa = fade(t, a + 2.2, b, .3, .3)
        for k in range(1, nt - 1, 3):
            ang = math.pi * (0.08 + 0.84 * k / (nt - 1))
            tx = cx - R * math.cos(ang); ty = cy - 0.9 * R * math.sin(ang) + 120
            check(d, int(tx), int(ty - 70), 22, xa)


BEAT = 60 / 112; BAR = 4 * BEAT
S = [(0, BAR), (BAR, 3 * BAR), (3 * BAR, 5 * BAR), (5 * BAR, 7 * BAR), (7 * BAR, 8 * BAR), (8 * BAR, DUR)]
P_HOOK = cover(U + "placa_coronas_impresas.jpg", fy=0.45)
P_SCAN = cover(U + "escaneres_lab_max_pros_intraoral.jpg")
P_FRES = cover(U + "fresadoras_maroco_linea.png", fy=0.4)
P_PUENTE = cover(U + "puente_impreso_slm.jpg")
BL = {k: v.filter(ImageFilter.GaussianBlur(26)) for k, v in dict(scan=P_SCAN, placa=P_PLACA1, fres=P_FRES, ten=P_PLACA2).items()}
def rcard(c, r=34):
    m = Image.new("L", c.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, c.width - 1, c.height - 1], r, fill=255)
    s = c.convert("RGBA"); s.putalpha(m); return s
C_SCAN = rcard(card("escaneres_lab_max_pros_intraoral.jpg", (0, 0, 1252, 596), 980))
C_FRES = rcard(card("fresadoras_maroco_linea.png", (0, 90, 1133, 1300), 680))

def punch(t):
    """zoom de golpe al inicio de cada compás (corte en el beat)"""
    k = (t % BAR) / 0.28
    return 1.0 + 0.07 * (1 - ease(k)) if k < 1 and t < 8 * BAR else 1.0

def zoomed(img, sc):
    if sc <= 1.001: return img
    w, h = int(W / sc), int(H / sc)
    return img.crop(((W - w) // 2, (H - h) // 2, (W - w) // 2 + w, (H - h) // 2 + h)).resize((W, H), Image.BILINEAR)

def showcard(im, c, t, a, b, cx, y, d0=0.0):
    x = fade(t, a + d0, b, .35, .3)
    if x <= 0: return
    z = 0.9 + 0.1 * ease(win(t, a + d0, a + d0 + .45)) + 0.03 * win(t, a, b)
    s = c.resize((int(c.width * z), int(c.height * z)), Image.BILINEAR)
    fr = Image.new("RGBA", (s.width + 16, s.height + 16), (0, 0, 0, 0))
    ImageDraw.Draw(fr).rounded_rectangle([0, 0, fr.width - 1, fr.height - 1], 40, fill=ACC + (255,))
    fr.alpha_composite(s, (8, 8))
    paste_alpha(im, fr, (int(cx - fr.width / 2), int(y)), x)

NODES = ["ESCANEA", "DISEÑA", "FRESA / IMPRIME"]
NX = [200, 540, 855]
def pipeline(d, t):
    a0, b0 = S[1][0], S[4][1]
    if not (a0 <= t < b0): return
    a = fade(t, a0, b0, .3, .3); y = 1745
    # posición del "diente" viajero: 0..2 por etapa, salta en el beat
    k = min(2.0, max(0.0, (t - S[1][0]) / (2 * BAR)))
    stage = min(2, int(k)) if t < S[4][0] else 3
    seg = k - int(k)
    pos = NX[0] + (NX[2] - NX[0]) * min(1, (int(k) + ease(min(1, max(0, (seg - .82) / .18)))) / 2) if stage < 3 else NX[2]
    d.rounded_rectangle([40, y - 95, W - 40, y + 120], 40, fill=(6, 10, 20, int(200 * a)))
    d.line([(NX[0], y), (NX[2], y)], fill=(255, 255, 255, int(70 * a)), width=8)
    d.line([(NX[0], y), (pos, y)], fill=GOLD + (int(255 * a),), width=8)
    for n, (nx, lab) in enumerate(zip(NX, NODES)):
        done = n < stage or stage == 3; act = n == stage
        col = (30, 200, 110) if done else GOLD if act else (60, 72, 92)
        r = 34 if act else 28
        d.ellipse([nx - r, y - r, nx + r, y + r], fill=col + (int(255 * a),))
        if done: check(d, nx, y, r, a)
        else: numdot(d, nx, y, r, str(n + 1), a, col)
        f = fX(34) if act else fB(31); tw = d.textlength(lab, font=f)
        d.text((nx - tw / 2, y + 50), lab, font=f, fill=(WHITE if act or done else GREY) + (int(255 * a),))
    # diente viajero
    if stage < 3:
        pr = 18 + 4 * math.sin(t * 9)
        d.ellipse([pos - pr, y - 70 - pr, pos + pr, y - 70 + pr], fill=ACC + (int(255 * a),), outline=WHITE + (int(255 * a),), width=4)
        d.polygon([(pos - 12, y - 52), (pos + 12, y - 52), (pos, y - 38)], fill=WHITE + (int(255 * a),))

def head2(d, t, a, b, small, big, col=GOLD):
    x = fade(t, a, b, .3, .3); sc = 1.3 - .3 * ease(win(t, a, a + .35))
    d.text((70, 300), small, font=fB(48), fill=GREY + (int(255 * x),))
    f = fX(int(124 * sc)); d.text((73, 365), big, font=f, fill=(0, 0, 0, int(150 * x)))
    d.text((70, 360), big, font=f, fill=col + (int(255 * x),))

def frame(i):
    t = i / FPS
    im = Image.new("RGBA", (W, H), (8, 12, 22, 255))
    bgs = [(P_HOOK, S[0], G_BOT, 1.0, 1.12), (BL["scan"], S[1], G_FLAT, 1.0, 1.06),
           (BL["placa"], S[2], G_FLAT, 1.0, 1.06), (BL["fres"], (S[3][0], S[3][0] + BAR), G_FLAT, 1.0, 1.06),
           (P_PLACA2, (S[3][0] + BAR, S[3][1]), G_BOT, 1.0, 1.12), (P_PUENTE, S[4], G_BOT, 1.0, 1.12), (BL["ten"], S[5], G_FLAT, 1.0, 1.06)]
    for img, (a, b), ov, z0, z1 in bgs:
        if a - 0.01 <= t <= b:
            frm = kb(img, win(t, a, b), z0, z1).convert("RGBA"); frm.alpha_composite(ov); im = frm
    im = zoomed(im, punch(t))
    a, b = S[1]; showcard(im, C_SCAN, t, a, b, W / 2, 820)
    a = S[3][0]; showcard(im, C_FRES, t, a, a + BAR, W / 2, 590)

    o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    # flash blanco en el corte
    k = (t % BAR)
    if 0 < t < 8 * BAR and k < 0.12: d.rectangle([0, 0, W, H], fill=(255, 255, 255, int(110 * (1 - k / 0.12))))
    if BAR <= t < S[5][0]:
        a = fade(t, BAR, S[5][0], 0.3, 0.3)
        pl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(pl)
        dd.rounded_rectangle([W - LOGO_SM.width - 70, 50, W - 30, 50 + LOGO_SM.height + 30], 26, fill=(6, 10, 20, int(170 * a)))
        im.alpha_composite(pl); paste_alpha(im, LOGO_SM, (W - LOGO_SM.width - 50, 65), a)
    pipeline(d, t)

    # 0 gancho
    a, b = S[0]
    if a <= t < b:
        la = fade(t, a, b, 0.25, 0.25)
        pan = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dp = ImageDraw.Draw(pan)
        dp.rounded_rectangle([60, 170, W - 60, 430], 40, fill=(6, 10, 20, int(190 * la)))
        im.alpha_composite(pan); paste_alpha(im, LOGO_BIG, ((W - LOGO_BIG.width) // 2, 300 - LOGO_BIG.height // 2), la)
        ha = fade(t, 0.05, b, 0.2, 0.25); dy = 30 * (1 - ease(win(t, .05, .4)))
        ctext(d, 1000, "¿Y si TODO el trabajo", fX(86), WHITE, ha, dy)
        ctext(d, 1105, "se quedara en", fX(86), WHITE, ha, dy)
        x2 = fade(t, BEAT * 1.0, b, .2, .25); s2 = 1.3 - .3 * ease(win(t, BEAT, BEAT + .3))
        ctext(d, 1240, "TU CLÍNICA?", fX(int(140 * s2)), GOLD, x2)
        ctext(d, 1480, "Sigue la pieza  →", fB(58), WHITE, fade(t, BEAT * 2.5, b, .2, .25))

    # 1 escanea
    a, b = S[1]
    if a <= t < b:
        head2(d, t, a, b, "1 · Entra el caso", "ESCANEA")
        x3 = fade(t, a + BEAT * 2, b)
        ctext(d, 1345, "Escáneres de laboratorio QScan", fB(54), WHITE, x3)
        ctext(d, 1425, "MAX 5.0 MP · PRO S 3.7 MP", fX(64), GOLD, x3)
        ctext(d, 1525, "+ escáner intraoral", fB(54), WHITE, fade(t, a + BEAT * 4, b))

    # 2 diseña
    a, b = S[2]
    if a <= t < b:
        head2(d, t, a, b, "2 · En pantalla", "DISEÑA")
        cad(d, t, a + .1, b)

    # 3 fresa o imprime
    a, b = S[3]
    if a <= t < b:
        if t < a + BAR:
            head2(d, t, a, a + BAR, "3 · A la máquina", "FRESA")
            x = fade(t, a + BEAT, a + BAR)
            ctext(d, 1400, "Fresadoras dentales MAROCO", fB(54), WHITE, x)
            ctext(d, 1480, "X3 · X5 · X51 · X8 PRO", fX(66), GOLD, x)
        else:
            head2(d, t, a + BAR, b, "...o en metal", "IMPRIME", ACC)
            x = fade(t, a + BAR + BEAT, b)
            ctext(d, 1300, "Impresión SLM de escritorio", fB(56), WHITE, x)
            ctext(d, 1385, "Polvo CoCrMoW 15–45 µm", fX(66), GOLD, x)

    # 4 resultado
    a, b = S[4]
    if a <= t < b:
        x = fade(t, a, b, .25, .3)
        tag(d, "SALE ASÍ  ·  TRABAJO REAL", 300, GOLD, x)
        items = ["Coronas y puentes", "Estructuras metal-cerámica", "Esqueléticos y barras"]
        for k, txt in enumerate(items):
            st = a + k * BEAT; xx = fade(t, st, b, .25, .3)
            if xx <= 0: continue
            y = 1080 + k * 165; x0 = 90 + int(80 * (1 - ease(win(t, st, st + .3))))
            d.rounded_rectangle([x0, y, x0 + 900, y + 140], 40, fill=(10, 18, 34, int(225 * xx)), outline=ACC + (int(230 * xx),), width=3)
            check(d, x0 + 75, y + 70, 38, xx)
            d.text((x0 + 140, y + 40), txt, font=fB(54), fill=WHITE + (int(255 * xx),))

    # 5 CTA
    a, b = S[5]
    if t >= a:
        x = ease(win(t, a, a + .4))
        pan = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dp = ImageDraw.Draw(pan)
        dp.rectangle([0, 0, W, H], fill=(6, 10, 20, int(205 * x))); im.alpha_composite(pan)
        paste_alpha(im, LOGO_MD, ((W - LOGO_MD.width) // 2, 280), x)
        ctext(d, 580, "Todo el flujo, en casa", fX(84), WHITE, x)
        ctext(d, 690, "Escanea · Diseña · Fresa o imprime", fB(54), GOLD, x)
        x2 = ease(win(t, a + BEAT, a + BEAT * 2))
        pulse = 1 + 0.035 * math.sin((t - a) * 5) if t > a + BEAT * 2 else 1
        bw, bh = int(900 * pulse), int(250 * pulse); by = 880
        d.rounded_rectangle([(W - bw) // 2, by, (W + bw) // 2, by + bh], 60, fill=(37, 211, 102, int(255 * x2)))
        ctext(d, by + 30, "Cotiza por WhatsApp", fB(48), WHITE, x2, shadow=False)
        ctext(d, by + 95, "988 691 137", fX(108), WHITE, x2, shadow=False)
        x3 = ease(win(t, a + BEAT * 2, a + BEAT * 3))
        chip_w = d.textlength("Comenta FLUJO", font=fX(60))
        chip(d, (W - chip_w - 70) / 2, 1200, "Comenta FLUJO", x3, GOLD, fs=60)
        x4 = ease(win(t, a + BEAT * 3, a + BEAT * 4))
        ctext(d, 1380, "Asesoría, cotización y demostración", fM(44), GREY, x4)
        ctext(d, 1510, "MAROCO IMPORTACIONES S.A.C.", fB(48), WHITE, x4)
        ctext(d, 1580, "Láser Fusión 3D · Envíos a todo el Perú", fM(42), GOLD, x4)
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
