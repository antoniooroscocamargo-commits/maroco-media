import math, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

W, H, FPS, DUR = 1080, 1920, 30, 22.5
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

SRC = Image.open(U + "escaneres_lab_max_pros_intraoral.jpg").convert("RGB")
def card(box, w):
    c = SRC.crop(box); h = int(c.height * w / c.width)
    return c.resize((w, h), Image.LANCZOS)
C_ALL = card((0, 0, 1252, 596), 1000)
C_MAX = card((40, 20, 650, 520), 900)
C_PRO = card((690, 0, 1240, 510), 900)
C_IO = card((510, 360, 960, 596), 900)
P_PLACA = cover(U + "placa_impresa_maroco_2.jpg", fy=0.5)
P_FRES = cover(U + "fresadoras_maroco_linea.png", fy=0.5)
P_PUENTE = cover(U + "puente_impreso_slm.jpg")
P_SCAN = cover(U + "escaneres_lab_max_pros_intraoral.jpg")
BLUR = {k: v.filter(ImageFilter.GaussianBlur(22)) for k, v in dict(scan=P_SCAN, fres=P_FRES, placa=P_PLACA).items()}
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




S = [(0, 3.3), (3.2, 7.6), (7.5, 11.9), (11.8, 16.2), (16.1, 18.9), (18.8, 22.5)]
BEAT = 60 / 112; BAR = 4 * BEAT

def numbadge(d, n, cx, y, a, sc=1.0):
    r = int(95 * sc)
    d.ellipse([cx - r, y, cx + r, y + 2 * r], fill=GOLD + (int(245 * a),))
    f = fX(int(130 * sc)); tw = d.textlength(n, font=f); bb = f.getbbox(n)
    d.text((cx - tw / 2, y + r - (bb[3] + bb[1]) / 2), n, font=f, fill=(8, 12, 22, int(255 * a)))

def frame(i):
    t = i / FPS
    im = Image.new("RGBA", (W, H), (8, 12, 22, 255))
    bgs = [(P_PLACA, S[0], G_BOT, 1.0, 1.10), (BLUR["scan"], S[1], G_FLAT, 1.0, 1.06),
           (BLUR["scan"], S[2], G_FLAT, 1.06, 1.0), (BLUR["scan"], S[3], G_FLAT, 1.0, 1.06),
           (P_FRES, S[4], G_FLAT, 1.0, 1.08), (BLUR["placa"], S[5], G_FLAT, 1.0, 1.06)]
    for img, (a, b), ov, z0, z1 in bgs:
        if a - 0.01 <= t <= b:
            al = ease(win(t, a, a + 0.25)) if a > 0 else 1
            frm = kb(img, win(t, a, b), z0, z1).convert("RGBA")
            frm.alpha_composite(ov)
            im = frm if al >= 1 else Image.blend(im, frm, al)
    o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)

    # corner logo
    if 3.2 <= t < 18.9:
        a = fade(t, 3.2, 18.9, 0.4, 0.3)
        pl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(pl)
        dd.rounded_rectangle([W - LOGO_SM.width - 70, 50, W - 30, 50 + LOGO_SM.height + 30], 26,
                             fill=(6, 10, 20, int(170 * a)))
        im.alpha_composite(pl)
        paste_alpha(im, LOGO_SM, (W - LOGO_SM.width - 50, 65), a)

    def showcard(c, a, b, y, z0=1.0, z1=1.07):
        x = fade(t, a, b, .45, .35); p = win(t, a, b); z = z0 + (z1 - z0) * p
        cc = c.resize((int(c.width * z), int(c.height * z)), Image.BILINEAR).convert("RGBA")
        m = Image.new("L", cc.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, cc.width, cc.height], 40, fill=255)
        cc.putalpha(m)
        fr = Image.new("RGBA", (W, H), (0, 0, 0, 0)); df = ImageDraw.Draw(fr)
        X = (W - cc.width) // 2; Y = y - cc.height // 2 + int(30 * (1 - ease(win(t, a, a + .5))))
        df.rounded_rectangle([X - 8, Y - 8, X + cc.width + 8, Y + cc.height + 8], 46, fill=ACC + (int(230 * x),))
        im.alpha_composite(fr)
        paste_alpha(im, cc, (X, Y), x)

    # 1 hook
    a, b = S[0]
    if a <= t < b:
        la = fade(t, a, b, 0.5, 0.4)
        sc = 0.85 + 0.15 * ease(win(t, 0, 0.8))
        lg = LOGO_BIG.resize((int(LOGO_BIG.width * sc), int(LOGO_BIG.height * sc)), Image.LANCZOS)
        pan = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dp = ImageDraw.Draw(pan)
        dp.rounded_rectangle([60, 200, W - 60, 480], 40, fill=(6, 10, 20, int(190 * la)))
        im.alpha_composite(pan)
        paste_alpha(im, lg, ((W - lg.width) // 2, 340 - lg.height // 2), la)
        ha = fade(t, 0.1, b, 0.3, 0.4); dy = 30 * (1 - ease(win(t, .1, .5)))
        ctext(d, 1150, "Sin escaneo", fX(110), WHITE, ha, dy)
        pop = 1 + 0.25 * (1 - ease(win(t, 0.5, 0.9))) if t >= 0.5 else 0
        if pop:
            ctext(d, 1290, "NO HAY", fX(int(120 * pop)), GOLD, fade(t, 0.5, b, .2, .4))
            ctext(d, 1430, "CAD/CAM", fX(int(150 * pop)), GOLD, fade(t, 0.5, b, .2, .4))
        x2 = fade(t, BAR, b, .3, .4)
        d.rounded_rectangle([120, 1660, 960, 1780], 60, fill=ACC + (int(235 * x2),))
        ctext(d, 1680, "3 · 2 · 1 escáneres ↓", fB(60), WHITE, x2, shadow=False)

    def model(c, n, name, big, sub, a, b, rv):
        x = fade(t, a, b)
        pop = 1 + 0.3 * (1 - ease(win(t, a, a + .35)))
        numbadge(d, n, W // 2 - 300, 250, x, pop)
        d.text((W // 2 - 170, 300), name, font=fX(84 if len(name) < 11 else 74), fill=WHITE + (int(255 * x),))
        showcard(c, a, b, 860)
        x2 = fade(t, rv, b, .3, .35)
        sc = 1 + 0.2 * (1 - ease(win(t, rv, rv + .3)))
        ctext(d, 1290, big, fX(int(170 * sc)), GOLD, x2)
        ctext(d, 1530, sub, fB(60), WHITE, fade(t, rv + .3, b))

    a, b = S[1]
    if a <= t < b: model(C_IO, "3", "Intraoral", "EN BOCA", "Escáner intraoral", a, b, 2 * BAR)
    a, b = S[2]
    if a <= t < b: model(C_PRO, "2", "QSCAN PRO S", "3.7 MP", "Escáner de laboratorio", a, b, 4 * BAR)
    a, b = S[3]
    if a <= t < b: model(C_MAX, "1", "QSCAN MAX", "5.0 MP", "Escáner de laboratorio", a, b, 6 * BAR)

    a, b = S[4]
    if a <= t < b:
        pan = Image.new("RGBA", (W, H), (6, 10, 20, int(185 * fade(t, a, b)))); im.alpha_composite(pan)
        ctext(d, 330, "El escaneo es", fX(92), WHITE, fade(t, a, b))
        ctext(d, 440, "el paso 1", fX(110), GOLD, fade(t, a, b))
        for k, txt in enumerate(["Escanea", "Diseña", "Fresa o imprime en SLM"]):
            st = a + .3 + k * .35; x = fade(t, st, b, .4, .4)
            y = 700 + k * 200
            if x <= 0: continue
            d.rounded_rectangle([90, y, 990, y + 150], 40, fill=(10, 18, 34, int(225 * x)), outline=ACC + (int(230 * x),), width=3)
            check(d, 180, y + 75, 42, x)
            d.text((260, y + 40), txt, font=fB(62), fill=WHITE + (int(255 * x),))
        x3 = fade(t, a + 1.4, b)
        d.rounded_rectangle([90, 1380, 990, 1600], 36, fill=GOLD + (int(235 * x3),))
        ctext(d, 1405, "¿Cuál va en tu lab?", fX(70), (8, 12, 22), x3, shadow=False)
        ctext(d, 1505, "Comenta 1, 2 o 3", fB(58), (8, 12, 22), x3, shadow=False)

    a, b = S[5]
    if t >= a:
        x = ease(win(t, a, a + .5))
        pan = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dp = ImageDraw.Draw(pan)
        dp.rectangle([0, 0, W, H], fill=(6, 10, 20, int(205 * x)))
        im.alpha_composite(pan)
        paste_alpha(im, LOGO_MD, ((W - LOGO_MD.width) // 2, 330), x)
        ctext(d, 680, "COTIZA TU ESCÁNER", fX(92), WHITE, x)
        x2 = ease(win(t, a + .4, a + .9))
        pulse = 1 + 0.035 * math.sin((t - a) * 5) if t > a + .9 else 1
        bw, bh = int(900 * pulse), int(250 * pulse); by = 870
        d.rounded_rectangle([(W - bw) // 2, by, (W + bw) // 2, by + bh], 60, fill=(37, 211, 102, int(255 * x2)))
        ctext(d, by + 30, "WhatsApp / Llamadas", fB(46), WHITE, x2, shadow=False)
        ctext(d, by + 95, "988 691 137", fX(108), WHITE, x2, shadow=False)
        x3 = ease(win(t, a + .8, a + 1.3))
        ctext(d, 1220, "Asesoría, cotización y demostración", fM(44), GREY, x3)
        ctext(d, 1400, "MAROCO IMPORTACIONES S.A.C.", fB(48), WHITE, x3)
        ctext(d, 1470, "Láser Fusión 3D · Envíos a todo el Perú", fM(42), GOLD, x3)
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
