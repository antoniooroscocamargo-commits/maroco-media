import math, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

W, H, FPS, DUR = 1080, 1920, 30, 21.5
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
    im = Image.open(path).convert("RGB")
    tw, th = int(W * scale), int(H * scale)
    r = max(tw / im.width, th / im.height)
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    x = int((im.width - tw) * fx); y = int((im.height - th) * fy)
    return im.crop((x, y, x + tw, y + th))

def thumb(name, box, w=400, h=270):
    c = Image.open(U + name).convert("RGB").crop(box)
    r = max(w / c.width, h / c.height); c = c.resize((int(c.width * r) + 1, int(c.height * r) + 1), Image.LANCZOS)
    x = (c.width - w) // 2; y = (c.height - h) // 2
    c = c.crop((x, y, x + w, y + h)).convert("RGBA")
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w, h], 28, fill=255); c.putalpha(m)
    return c
T_MCUBE = thumb("flyer_mcube_oscuro.png", (370, 400, 960, 860))
T_FRES = thumb("fresadoras_maroco_linea.png", (0, 300, 1133, 1100))
T_SCAN = thumb("escaneres_lab_max_pros_intraoral.jpg", (0, 0, 1252, 596))
P_PLACA1 = cover(U + "placa_impresa_maroco_1.jpg", fy=0.5)
P_PLACA2 = cover(U + "placa_impresa_maroco_2.jpg", fy=0.5)
P_SHELF = cover(U + "estante_frascos_5kg.png")
P_FRES = cover(U + "fresadoras_maroco_linea.png")
BLUR = {k: v.filter(ImageFilter.GaussianBlur(22)) for k, v in dict(placa=P_PLACA1, fres=P_FRES, placa2=P_PLACA2).items()}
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



S = [(0, 3.4), (3.2, 7.0), (6.8, 11.2), (11.0, 14.8), (14.6, 18.0), (17.8, 22.0)]
RD_BLUE = (0, 45, 98); RD_RED = (206, 17, 38)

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

def frame(i):
    t = i / FPS
    im = Image.new("RGBA", (W, H), (8, 12, 22, 255))
    bgs = [(P_PLACA1, S[0], G_BOT, 1.0, 1.10), (BLUR["placa"], S[1], G_FLAT, 1.0, 1.06),
           (BLUR["fres"], S[2], G_FLAT, 1.06, 1.0), (P_SHELF, S[3], G_BOT, 1.0, 1.10),
           (P_PLACA2, S[4], G_BOT, 1.0, 1.12), (BLUR["placa2"], S[5], G_FLAT, 1.0, 1.06)]
    for img, (a, b), ov, z0, z1 in bgs:
        if a - 0.01 <= t <= b:
            al = ease(win(t, a, a + 0.25)) if a > 0 else 1
            frm = kb(img, win(t, a, b), z0, z1).convert("RGBA")
            frm.alpha_composite(ov)
            im = frm if al >= 1 else Image.blend(im, frm, al)
    o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)

    if 3.2 <= t < 18.0:
        a = fade(t, 3.2, 18.0, 0.4, 0.3)
        pl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(pl)
        dd.rounded_rectangle([W - LOGO_SM.width - 70, 50, W - 30, 50 + LOGO_SM.height + 30], 26,
                             fill=(6, 10, 20, int(170 * a)))
        im.alpha_composite(pl)
        paste_alpha(im, LOGO_SM, (W - LOGO_SM.width - 50, 65), a)

    # 1 gancho
    a, b = S[0]
    if a <= t < b:
        la = fade(t, a, b, 0.6, 0.4)
        sc = 0.85 + 0.15 * ease(win(t, 0, 0.8))
        lg = LOGO_BIG.resize((int(LOGO_BIG.width * sc), int(LOGO_BIG.height * sc)), Image.LANCZOS)
        pan = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dp = ImageDraw.Draw(pan)
        dp.rounded_rectangle([60, 200, W - 60, 480], 40, fill=(6, 10, 20, int(190 * la)))
        im.alpha_composite(pan)
        paste_alpha(im, lg, ((W - lg.width) // 2, 340 - lg.height // 2), la)
        ha = fade(t, 0.15, b, 0.3, 0.4); dy = 30 * (1 - ease(win(t, .15, .6)))
        flag(im, W // 2, 1110, int(230 * (0.7 + 0.3 * ease(win(t, .1, .6)))), ha)
        ctext(d, 1240, "¿Laboratorio dental", fX(96), WHITE, ha, dy)
        ctext(d, 1350, "en República", fX(96), GOLD, ha, dy)
        ctext(d, 1460, "Dominicana?", fX(96), GOLD, ha, dy)
        x2 = fade(t, 0.9, b, .4, .4)
        d.rounded_rectangle([170, 1630, 910, 1750], 60, fill=ACC + (int(235 * x2),))
        ctext(d, 1650, "Esto es para ti ↓", fB(62), WHITE, x2, shadow=False)

    # 2 expansión
    a, b = S[1]
    if a <= t < b:
        x = fade(t, a, b)
        ctext(d, 420, "DESDE LIMA, PERÚ", fM(52), GREY, x)
        ctext(d, 520, "Ahora también", fX(100), WHITE, x, 30 * (1 - ease(win(t, a, a + .5))))
        x1 = fade(t, a + .3, b)
        flag(im, W // 2, 820, 300, x1)
        ctext(d, 990, "en RD", fX(170), GOLD, x1, 30 * (1 - ease(win(t, a + .3, a + .8))))
        x2 = fade(t, a + .8, b)
        d.rounded_rectangle([80, 1300, 1000, 1560], 36, fill=(6, 10, 20, int(205 * x2)), outline=ACC + (int(220 * x2),), width=3)
        ctext(d, 1335, "Equipos e insumos", fB(66), WHITE, x2, shadow=False)
        ctext(d, 1435, "para laboratorio dental", fB(60), WHITE, x2, shadow=False)

    # 3 equipos
    a, b = S[2]
    if a <= t < b:
        pan = Image.new("RGBA", (W, H), (6, 10, 20, int(150 * fade(t, a, b)))); im.alpha_composite(pan)
        ctext(d, 320, "EQUIPOS", fX(110), GOLD, fade(t, a, b))
        rows = [(T_MCUBE, "Impresora SLM", "MCUBE de escritorio"),
                (T_FRES, "Fresadoras", "MAROCO X3 · X5 · X51 · X8"),
                (T_SCAN, "Escáneres QScan", "Laboratorio + intraoral")]
        for k, (th, t1, t2) in enumerate(rows):
            st = a + .3 + k * .45; x = fade(t, st, b, .45, .4)
            if x <= 0: continue
            x0 = 50 + int(80 * (1 - ease(win(t, st, st + .45)))); y0 = 520 + k * 360
            fr = Image.new("RGBA", (W, H), (0, 0, 0, 0)); df = ImageDraw.Draw(fr)
            df.rounded_rectangle([x0, y0, x0 + 980, y0 + 310], 34, fill=(10, 18, 34, int(225 * x)), outline=ACC + (int(230 * x),), width=3)
            im.alpha_composite(fr)
            paste_alpha(im, th, (x0 + 20, y0 + 20), x)
            d.text((x0 + 450, y0 + 85), t1, font=fB(54), fill=WHITE + (int(255 * x),))
            d.text((x0 + 450, y0 + 160), t2, font=fM(36), fill=GOLD + (int(255 * x),))

    # 4 insumos
    a, b = S[3]
    if a <= t < b:
        x = fade(t, a, b)
        pan = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(pan).rounded_rectangle(
            [50, 1040, W - 50, 1660], 40, fill=(6, 10, 20, int(200 * x))); im.alpha_composite(pan)
        ctext(d, 1080, "INSUMOS", fM(54), GREY, x)
        ctext(d, 1150, "Polvo Cro-Co", fX(130), GOLD, x, 30 * (1 - ease(win(t, a, a + .5))))
        x2 = fade(t, a + .5, b)
        d.rounded_rectangle([150, 1350, 930, 1460], 55, fill=(6, 10, 20, int(210 * x2)), outline=GOLD + (int(255 * x2),), width=4)
        ctext(d, 1365, "CoCrMoW · 15–45 µm", fB(60), WHITE, x2, shadow=False)
        x3 = fade(t, a + 1.0, b)
        ctext(d, 1530, "Frascos de 5 kg y 10 kg", fB(62), WHITE, x3)

    # 5 resultado real
    a, b = S[4]
    if a <= t < b:
        x = fade(t, a, b)
        ctext(d, 1180, "Trabajos reales", fX(104), WHITE, x, 30 * (1 - ease(win(t, a, a + .5))))
        ctext(d, 1300, "impresos en SLM", fX(92), GOLD, x, 30 * (1 - ease(win(t, a, a + .5))))
        for k, txt in enumerate(["Coronas y puentes", "Barras · Esqueléticos"]):
            st = a + .5 + k * .35; x2 = fade(t, st, b, .4, .4)
            y = 1470 + k * 150
            d.rounded_rectangle([140, y, 940, y + 120], 60, fill=ACC + (int(235 * x2),))
            ctext(d, y + 26, txt, fB(56), WHITE, x2, shadow=False)

    # 6 CTA (RD: +51)
    a, b = S[5]
    if t >= a:
        x = ease(win(t, a, a + .5))
        pan = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dp = ImageDraw.Draw(pan)
        dp.rectangle([0, 0, W, H], fill=(6, 10, 20, int(205 * x)))
        im.alpha_composite(pan)
        paste_alpha(im, LOGO_MD, ((W - LOGO_MD.width) // 2, 300), x)
        ctext(d, 620, "ESCRÍBENOS DESDE RD", fX(84), WHITE, x)
        flag(im, W // 2, 790, 150, x)
        x2 = ease(win(t, a + .4, a + .9))
        pulse = 1 + 0.035 * math.sin((t - a) * 5) if t > a + .9 else 1
        bw, bh = int(940 * pulse), int(250 * pulse); by = 900
        d.rounded_rectangle([(W - bw) // 2, by, (W + bw) // 2, by + bh], 60, fill=(37, 211, 102, int(255 * x2)))
        ctext(d, by + 30, "WhatsApp / Llamadas", fB(46), WHITE, x2, shadow=False)
        ctext(d, by + 95, "+51 988 691 137", fX(100), WHITE, x2, shadow=False)
        x3 = ease(win(t, a + .8, a + 1.3))
        ctext(d, 1240, "Asesoría, cotización y demostración", fM(44), GREY, x3)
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
