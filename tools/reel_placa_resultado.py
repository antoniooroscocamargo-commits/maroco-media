"""Reel día 3 – Resultado real: placa impresa MAROCO (nicho: técnicos y estudiantes).
Uso: python3 tools/reel_placa_resultado.py salida.mp4 [frames_preview,...]
Basado en tools/reel_referencia.py (mismo estilo)."""
import subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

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

def fit_on_blur(path):
    """Foto completa (sin recorte) sobre su propia versión desenfocada: muestra la placa entera."""
    src = Image.open(path).convert("RGB")
    bg = cover(path).filter(ImageFilter.GaussianBlur(28))
    bw, bh = bg.size
    r = bw * 0.98 / src.width
    fg = src.resize((int(src.width * r), int(src.height * r)), Image.LANCZOS)
    m = Image.new("L", (1, fg.height))
    for y in range(fg.height):
        k = y / fg.height
        m.putpixel((0, y), int(255 * min(1, k / 0.06, (1 - k) / 0.22)))
    m = m.resize(fg.size)
    bg.paste(fg, ((bw - fg.width) // 2, int(bh * 0.40 - fg.height / 2)), m)
    return bg

P_CROWNS = fit_on_blur(U + "placa_coronas_impresas.jpg")
P_PLATE1 = fit_on_blur(U + "placa_impresa_maroco_1.jpg")
P_PLATE2 = fit_on_blur(U + "placa_impresa_maroco_2.jpg")
P_BRIDGE = cover(U + "puente_impreso_slm.jpg", fy=0.55)
P_OUT = cover(U + "placa_impresa_maroco_2.jpg").filter(ImageFilter.GaussianBlur(20))
LOGO = Image.open("assets/logo_maroco.png").convert("RGBA")
def logo(w): return LOGO.resize((w, int(LOGO.height * w / LOGO.width)), Image.LANCZOS)
LOGO_BIG, LOGO_SM, LOGO_MD = logo(860), logo(400), logo(760)

def kb(img, p, z0=1.0, z1=1.12, dx=0.0, dy=0.0):
    z = z0 + (z1 - z0) * p
    cw = min(int(W * 1.18 / z), img.width); ch = min(int(H * 1.18 / z), img.height)
    cx = (img.width - cw) / 2 + dx * p * (img.width - cw) / 2
    cy = (img.height - ch) / 2 + dy * p * (img.height - ch) / 2
    return img.crop((int(cx), int(cy), int(cx) + cw, int(cy) + ch)).resize((W, H), Image.BILINEAR)

def grad(top, bot):
    g = Image.new("L", (1, H))
    for y in range(H):
        k = y / H
        # oscuro arriba y abajo, foto visible al centro
        v = top * max(0, 1 - k / 0.25) + bot * max(0, (k - 0.55) / 0.45)
        g.putpixel((0, y), int(min(240, 40 + v)))
    return g.resize((W, H))
G_BOT = Image.merge("RGBA", [Image.new("L", (W, H), 6)] * 3 + [grad(120, 210)])
G_FLAT = Image.new("RGBA", (W, H), (6, 10, 20, 185))

def ctext(d, y, txt, f, fill, a=1.0, dy=0, shadow=True):
    w = d.textlength(txt, font=f); x = (W - w) / 2
    al = int(255 * max(0, min(1, a)))
    if shadow: d.text((x + 3, y + dy + 4), txt, font=f, fill=(0, 0, 0, int(al * 0.6)))
    d.text((x, y + dy), txt, font=f, fill=fill + (al,))

def paste_alpha(im, sprite, xy, a):
    if a <= 0: return
    s = sprite.copy(); s.putalpha(s.getchannel("A").point(lambda v: int(v * a)))
    im.alpha_composite(s, xy)

def pill(d, y, txt, a, col=ACC, f=None):
    f = f or fB(58)
    w = d.textlength(txt, font=f); x0 = (W - w) / 2 - 50
    d.rounded_rectangle([x0, y, x0 + w + 100, y + 110], 55, fill=(6, 10, 20, int(215 * a)),
                        outline=col + (int(255 * a),), width=4)
    d.text((x0 + 50, y + 22), txt, font=f, fill=WHITE + (int(255 * a),))

S = [(0, 3.2), (3.0, 7.4), (7.2, 11.4), (11.2, 15.0), (14.8, 17.8), (17.6, 21.0)]

def frame(i):
    t = i / FPS
    im = Image.new("RGBA", (W, H), (8, 12, 22, 255))
    bgs = [(P_CROWNS, S[0], G_BOT, 1.10, 1.0, 0, 0), (P_PLATE1, S[1], G_BOT, 1.0, 1.10, 0, -0.3),
           (P_CROWNS, S[2], G_BOT, 1.02, 1.14, 0.3, 0), (P_PLATE2, S[3], G_BOT, 1.06, 1.0, -0.2, 0),
           (P_BRIDGE, S[4], G_BOT, 1.0, 1.10, 0, 0), (P_OUT, S[5], G_FLAT, 1.0, 1.06, 0, 0)]
    for img, (a, b), ov, z0, z1, dx, dy in bgs:
        if a - 0.01 <= t <= b:
            al = ease(win(t, a, a + 0.25)) if a > 0 else 1
            frm = kb(img, win(t, a, b), z0, z1, dx, dy).convert("RGBA")
            frm.alpha_composite(ov)
            im = frm if al >= 1 else Image.blend(im, frm, al)
    o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)

    # logo en esquina (escenas intermedias)
    if 3.0 <= t < 17.8:
        a = fade(t, 3.0, 17.8, 0.4, 0.3)
        pl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(pl)
        dd.rounded_rectangle([W - LOGO_SM.width - 70, 50, W - 30, 50 + LOGO_SM.height + 30], 26,
                             fill=(6, 10, 20, int(170 * a)))
        im.alpha_composite(pl)
        paste_alpha(im, LOGO_SM, (W - LOGO_SM.width - 50, 65), a)

    # 1 gancho
    a, b = S[0]
    if a <= t < b:
        la = fade(t, a, b, 0.4, 0.4)
        sc = 0.88 + 0.12 * ease(win(t, 0, 0.7))
        lg = LOGO_BIG.resize((int(LOGO_BIG.width * sc), int(LOGO_BIG.height * sc)), Image.LANCZOS)
        pan = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dp = ImageDraw.Draw(pan)
        dp.rounded_rectangle([70, 150, W - 70, 430], 40, fill=(6, 10, 20, int(200 * la)))
        im.alpha_composite(pan)
        paste_alpha(im, lg, ((W - lg.width) // 2, 290 - lg.height // 2), la)
        ha = fade(t, 0.15, b, 0.35, 0.4); dy = 30 * (1 - ease(win(t, .15, .6)))
        ctext(d, 1330, "¿Qué sale de UNA", fX(88), WHITE, ha, dy)
        ctext(d, 1440, "sola impresión SLM?", fX(88), GOLD, ha, dy)
        ctext(d, 1580, "Míralo hasta el final", fM(48), GREY, fade(t, 1.0, b, .4, .4))
    # 2 placa completa
    a, b = S[1]
    if a <= t < b:
        x = fade(t, a, b)
        ctext(d, 1300, "Placa impresa MAROCO", fX(80), WHITE, x, 30 * (1 - ease(win(t, a, a + .5))))
        ctext(d, 1400, "en polvo CoCrMoW", fB(60), GOLD, x)
        x2 = fade(t, a + .8, b)
        pill(d, 1560, "Trabajo real · sin filtros", x2, ACC, fB(52))
    # 3 coronas y puentes
    a, b = S[2]
    if a <= t < b:
        items = [("Coronas y puentes", GOLD), ("Estructuras metal-cerámica", ACC)]
        for k, (txt, col) in enumerate(items):
            st = a + .2 + k * .7; x = fade(t, st, b, .4, .4)
            if x > 0: pill(d, 1300 + k * 150, txt, x, col, fB(56))
    # 4 esqueléticos y barras
    a, b = S[3]
    if a <= t < b:
        items = [("Esqueléticos (PPR)", GOLD), ("Barras sobre implantes", ACC)]
        for k, (txt, col) in enumerate(items):
            st = a + .2 + k * .7; x = fade(t, st, b, .4, .4)
            if x > 0: pill(d, 1400 + k * 150, txt, x, col, fB(56))
        x3 = fade(t, a + 1.6, b)
        ctext(d, 1730, "¡Todo en la misma placa!", fX(70), WHITE, x3)
    # 5 detalle puente
    a, b = S[4]
    if a <= t < b:
        x = fade(t, a, b)
        ctext(d, 1290, "Detalle que se nota", fX(80), WHITE, x, 30 * (1 - ease(win(t, a, a + .5))))
        x2 = fade(t, a + .5, b)
        d.rounded_rectangle([170, 1430, 910, 1560], 40, fill=(6, 10, 20, int(205 * x2)),
                            outline=GOLD + (int(255 * x2),), width=4)
        ctext(d, 1455, "Polvo 15 – 45 µm", fB(66), WHITE, x2, shadow=False)
        ctext(d, 1610, "Alta resistencia · biocompatible", fM(48), GREY, fade(t, a + .9, b))
    # 6 cierre
    a, b = S[5]
    if a <= t <= b + 0.01:
        x = ease(win(t, a, a + .5))
        paste_alpha(im, LOGO_MD, ((W - LOGO_MD.width) // 2, 300), x)
        ctext(d, 680, "Polvo · Impresoras SLM", fB(64), WHITE, x)
        ctext(d, 765, "Asesoría y demostración", fB(64), GOLD, x)
        x2 = ease(win(t, a + .4, a + .9)); by = 920
        d.rounded_rectangle([110, by, 970, by + 250], 44, fill=(30, 200, 110, int(235 * x2)))
        ctext(d, by + 30, "WhatsApp / Llamadas", fB(46), WHITE, x2, shadow=False)
        ctext(d, by + 95, "988 691 137", fX(108), WHITE, x2, shadow=False)
        x3 = ease(win(t, a + .8, a + 1.3))
        ctext(d, 1260, "Envíos a todo el Perú", fM(50), GREY, x3)
        ctext(d, 1420, "MAROCO IMPORTACIONES S.A.C.", fB(48), WHITE, x3)
        ctext(d, 1490, "Láser Fusión 3D · Lima, Perú", fM(44), GOLD, x3)
    im.alpha_composite(o)
    return im.convert("RGB")

if PREVIEW:
    for i in PREVIEW: frame(i).save(f"{OUT}_{i}.jpg", quality=88)
    sys.exit()
p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                      "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                      "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
for i in range(N): p.stdin.write(frame(i).tobytes())
p.stdin.close(); sys.exit(p.wait())
