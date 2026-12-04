import math, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

W, H, FPS, DUR = 1080, 1920, 30, 21.0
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

P_LINE = cover(U + "fresadoras_maroco_linea.png", fy=0.35)
P_LINE2 = cover(U + "fresadoras_maroco_linea.png", scale=1.18, fy=0.75)
P_X51 = cover(U + "fresadora_x51pro.jpg", fy=0.6)
def contain(path, top=230):
    cw, ch = int(W * 1.18), int(H * 1.18)
    base = Image.new("RGB", (cw, ch), (20, 30, 48))
    ph = Image.open(path).convert("RGB")
    s = int(cw * 0.86); ph = ph.resize((s, int(ph.height * s / ph.width)), Image.LANCZOS)
    base.paste(ph, ((cw - s) // 2, top))
    return base
P_X5 = contain(U + "fresadora_x5_blanca.jpg")
P_SCAN = cover(U + "escaneres_lab_max_pros_intraoral.jpg", fx=0.5)
BLUR = {k: v.filter(ImageFilter.GaussianBlur(18)) for k, v in dict(line=P_LINE, x51=P_X51).items()}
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


S = [(0, 3.4), (3.2, 7.2), (7.0, 11.0), (11.0, 14.6), (14.4, 17.4), (17.2, 21.0)]

def pill(d, x0, y0, w, h, txt, f, fillc, a, tc=WHITE):
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], h // 2, fill=fillc + (int(235 * a),))
    tw = d.textlength(txt, font=f); bb = f.getbbox(txt)
    d.text((x0 + (w - tw) / 2, y0 + (h - (bb[3] + bb[1])) / 2), txt, font=f, fill=tc + (int(255 * a),))

def frame(i):
    t = i / FPS
    im = Image.new("RGBA", (W, H), (8, 12, 22, 255))
    bgs = [(P_LINE, S[0], G_BOT, 1.0, 1.10, 0), (P_LINE2, S[1], G_BOT, 1.08, 1.0, 0),
           (P_X51, S[2], G_BOT, 1.0, 1.12, 0), (P_X5, S[3], G_BOT, 1.0, 1.06, 0),
           (BLUR["line"], S[4], G_FLAT, 1.0, 1.06, 0), (BLUR["x51"], S[5], G_FLAT, 1.0, 1.06, 0)]
    for img, (a, b), ov, z0, z1, dx in bgs:
        if a - 0.01 <= t <= b:
            al = ease(win(t, a, a + 0.25)) if a > 0 else 1
            frm = kb(img, win(t, a, b), z0, z1, dx).convert("RGBA")
            frm.alpha_composite(ov)
            im = frm if al >= 1 else Image.blend(im, frm, al)
    o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)

    if 3.2 <= t < 17.4:
        a = fade(t, 3.2, 17.4, 0.4, 0.3)
        pl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(pl)
        dd.rounded_rectangle([W - LOGO_SM.width - 70, 50, W - 30, 50 + LOGO_SM.height + 30], 26,
                             fill=(6, 10, 20, int(170 * a)))
        im.alpha_composite(pl)
        paste_alpha(im, LOGO_SM, (W - LOGO_SM.width - 50, 65), a)

    # 1 hook
    a, b = S[0]
    if a <= t < b:
        la = fade(t, a, b, 0.6, 0.4)
        sc = 0.85 + 0.15 * ease(win(t, 0, 0.8))
        lg = LOGO_BIG.resize((int(LOGO_BIG.width * sc), int(LOGO_BIG.height * sc)), Image.LANCZOS)
        pan = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dp = ImageDraw.Draw(pan)
        dp.rounded_rectangle([60, 200, W - 60, 480], 40, fill=(6, 10, 20, int(190 * la)))
        im.alpha_composite(pan)
        paste_alpha(im, lg, ((W - lg.width) // 2, 340 - lg.height // 2), la)
        ha = fade(t, 0.3, b, 0.4, 0.4); dy = 30 * (1 - ease(win(t, .3, .8)))
        ctext(d, 1330, "¿Tu clínica tiene", fX(84), WHITE, ha, dy)
        ctext(d, 1430, "laboratorio propio?", fX(84), GOLD, ha, dy)
        ctext(d, 1560, "Mira esto 👇".replace(" 👇", " ↓"), fB(56), WHITE, fade(t, 1.2, b, .4, .4))
    # 2 product line
    a, b = S[1]
    if a <= t < b:
        x = fade(t, a, b)
        ctext(d, 1180, "FRESADORAS DENTALES", fM(54), GREY, x)
        ctext(d, 1255, "MAROCO", fX(170), GOLD, x, 30 * (1 - ease(win(t, a, a + .5))))
        x2 = fade(t, a + .5, b)
        d.rounded_rectangle([290, 1500, 790, 1610], 55, fill=(6, 10, 20, int(200 * x2)), outline=ACC + (int(255 * x2),), width=4)
        ctext(d, 1515, "CAD / CAM", fB(66), WHITE, x2, shadow=False)
    # 3 models
    a, b = S[2]
    if a <= t < b:
        ctext(d, 1110, "Elige tu modelo", fX(84), WHITE, fade(t, a, b))
        for k, m in enumerate(["X3 PRO", "X5 PRO", "X51 PRO", "X8 PRO"]):
            st = a + .4 + k * .35; x = fade(t, st, b, .4, .4)
            if x <= 0: continue
            col, row = k % 2, k // 2
            x0 = 90 + col * 470 + int(40 * (1 - ease(win(t, st, st + .4)))); y0 = 1260 + row * 170
            pill(d, x0, y0, 430, 135, m, fX(64), ACC, x)
    # 4 Whiteth + flujo
    a, b = S[3]
    if a <= t < b:
        x = fade(t, a, b)
        ctext(d, 1250, "También tenemos", fM(54), GREY, x)
        ctext(d, 1320, "Whiteth X5", fX(110), GOLD, x, 30 * (1 - ease(win(t, a, a + .5))))
        x2 = fade(t, a + .6, b)
        d.rounded_rectangle([70, 1500, 1010, 1660], 36, fill=(6, 10, 20, int(205 * x2)), outline=ACC + (int(220 * x2),), width=3)
        ctext(d, 1540, "Escanea → Diseña → Fresa", fB(64), WHITE, x2, shadow=False)
    # 5 benefits
    a, b = S[4]
    if a <= t < b:
        ctext(d, 470, "En MAROCO te damos", fX(76), WHITE, fade(t, a, b))
        for k, txt in enumerate(["Asesoría", "Cotización", "Demostración", "Envíos a todo el Perú"]):
            st = a + .3 + k * .3; x = fade(t, st, b, .4, .4)
            y = 660 + k * 200
            if x <= 0: continue
            d.rounded_rectangle([110, y, 970, y + 150], 40, fill=(10, 18, 34, int(215 * x)), outline=ACC + (int(230 * x),), width=3)
            check(d, 200, y + 75, 42, x)
            d.text((280, y + 42), txt, font=fB(60), fill=WHITE + (int(255 * x),))
    # 6 CTA
    a, b = S[5]
    if t >= a:
        x = ease(win(t, a, a + .5))
        pan = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dp = ImageDraw.Draw(pan)
        dp.rectangle([0, 0, W, H], fill=(6, 10, 20, int(205 * x)))
        im.alpha_composite(pan)
        paste_alpha(im, LOGO_MD, ((W - LOGO_MD.width) // 2, 330), x)
        ctext(d, 680, "PIDE TU DEMO", fX(100), WHITE, x)
        x2 = ease(win(t, a + .4, a + .9))
        pulse = 1 + 0.035 * math.sin((t - a) * 5) if t > a + .9 else 1
        bw, bh = int(900 * pulse), int(250 * pulse); by = 870
        d.rounded_rectangle([(W - bw) // 2, by, (W + bw) // 2, by + bh], 60, fill=(37, 211, 102, int(255 * x2)))
        ctext(d, by + 30, "WhatsApp / Llamadas", fB(46), WHITE, x2, shadow=False)
        ctext(d, by + 95, "988 691 137", fX(108), WHITE, x2, shadow=False)
        x3 = ease(win(t, a + .8, a + 1.3))
        ctext(d, 1220, "o escríbenos por mensaje directo", fM(48), GREY, x3)
        ctext(d, 1400, "MAROCO IMPORTACIONES S.A.C.", fB(48), WHITE, x3)
        ctext(d, 1470, "Láser Fusión 3D · Lima, Perú", fM(44), GOLD, x3)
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
