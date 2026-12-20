"""Reel ciclo 2 día 4 – Fresadoras MAROCO (formato "¿Cuál elegirías? Comenta el número").
Uso: python3 tools/reel_fresadoras_elige.py salida.mp4 [frames_preview,...] [dir_preview]
Basado en tools/reel_referencia.py / reel_placa_reto.py. Cortes al beat de tools/music.py (112 BPM)."""
import math, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
BT = 60 / 112
B = [0, 6, 10, 14, 18, 22, 26, 32, 36, 44]       # cortes en beats
S = [x * BT for x in B]
DUR = S[-1]; N = int(DUR * FPS)
OUT = sys.argv[1]
PREVIEW = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None
U = "assets/fotos/"; F = "/usr/share/fonts/opentype/inter/"
def font(w, s): return ImageFont.truetype(F + f"Inter-{w}.otf", s)
fB = lambda s: font("Bold", s); fX = lambda s: font("ExtraBold", s); fM = lambda s: font("Medium", s)
ACC = (0, 160, 255); GOLD = (240, 195, 90); WHITE = (245, 248, 252); GREY = (185, 197, 212); NAVY = (6, 10, 20)

def ease(t): t = max(0, min(1, t)); return 1 - (1 - t) ** 3
def ease_io(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)
def win(t, a, b): return (t - a) / (b - a)
def fade(t, a, b, fi=0.3, fo=0.2): return ease(win(t, a, a + fi)) * (1 - ease(win(t, b - fo, b)))

# Lienzo 9:16 con la foto de la línea centrada y relleno desenfocado arriba/abajo
SRC = Image.open(U + "fresadoras_maroco_linea.png").convert("RGB")
CW = SRC.width; CH = int(CW * H / W); OY = (CH - SRC.height) // 2
def canvas():
    bg = SRC.resize((int(SRC.width * CH / SRC.height), CH)).filter(ImageFilter.GaussianBlur(50))
    bg = bg.crop(((bg.width - CW) // 2, 0, (bg.width - CW) // 2 + CW, CH))
    bg = Image.blend(bg, Image.new("RGB", bg.size, NAVY), 0.6)
    m = Image.new("L", SRC.size, 255); d = ImageDraw.Draw(m)
    for y in range(90):
        v = int(255 * y / 90); d.line([(0, y), (CW, y)], fill=v); d.line([(0, SRC.height - 1 - y), (CW, SRC.height - 1 - y)], fill=v)
    bg.paste(SRC, (0, OY), m); return bg
LINE = canvas()
DARK = Image.blend(LINE, Image.new("RGB", LINE.size, NAVY), 0.75)
# cajas de cada máquina (coords. de la foto) en el orden del reel: X3, X5, X51, X8
BOX = [(608, 752, 1100, 1255), (40, 738, 540, 1270), (25, 322, 470, 725), (522, 312, 1110, 765)]
NAMES = ["X3 PRO", "X5 PRO", "X51 PRO", "X8 PRO"]
def spot(bx):
    x0, y0, x1, y1 = bx
    m = Image.new("L", LINE.size, 0); ImageDraw.Draw(m).rounded_rectangle([x0, y0 + OY, x1, y1 + OY], 30, fill=255)
    im = Image.composite(LINE, DARK, m.filter(ImageFilter.GaussianBlur(4)))
    d = ImageDraw.Draw(im); d.rounded_rectangle([x0, y0 + OY, x1, y1 + OY], 30, outline=GOLD, width=6)
    return im
SPOTS = [spot(b) for b in BOX]
FULL = (CW / 2, CH / 2, CW)
def cam_for(bx):
    x0, y0, x1, y1 = bx; w = (x1 - x0) * 1.35
    return ((x0 + x1) / 2, (y0 + y1) / 2 + OY + w * H / W * 0.16, w)
CAMS = [cam_for(b) for b in BOX]

def lerpcam(a, b, p):
    p = ease_io(p); return (a[0] + (b[0] - a[0]) * p, a[1] + (b[1] - a[1]) * p, a[2] * (b[2] / a[2]) ** p)
def view(img, cam):
    cx, cy, w = cam; w = min(w, img.width, img.height * W / H); h = w * H / W
    x = min(max(cx - w / 2, 0), img.width - w); y = min(max(cy - h / 2, 0), img.height - h)
    return img.resize((W, H), Image.BILINEAR, box=(x, y, x + w, y + h))

def contain(path, top):
    base = Image.new("RGB", (W, H), (20, 30, 48)); ph = Image.open(path).convert("RGB")
    s = int(W * 0.9); ph = ph.resize((s, int(ph.height * s / ph.width)), Image.LANCZOS)
    base.paste(ph, ((W - s) // 2, top)); return base
WHT = contain(U + "fresadora_x5_blanca.jpg", 200)
X51 = Image.open(U + "fresadora_x51pro.jpg").convert("RGB")
X51 = X51.resize((W, int(X51.height * W / X51.width)), Image.LANCZOS)
X51C = Image.new("RGB", (W, H), (12, 14, 20)); X51C.paste(X51, (0, 120))
X51B = LINE.resize((W, H)).filter(ImageFilter.GaussianBlur(22))
LOGO = Image.open("assets/logo_maroco.png").convert("RGBA")
def logo(w): return LOGO.resize((w, int(LOGO.height * w / LOGO.width)), Image.LANCZOS)
LOGO_BIG, LOGO_SM, LOGO_MD = logo(820), logo(380), logo(760)

def grad(top, bot):
    g = Image.new("L", (1, H))
    for y in range(H):
        k = y / H; g.putpixel((0, y), int(min(240, 12 + top * max(0, 1 - k / 0.22) + bot * max(0, (k - 0.5) / 0.5))))
    return g.resize((W, H))
def over(top, bot): return Image.merge("RGBA", [Image.new("L", (W, H), c) for c in NAVY] + [grad(top, bot)])
G_HOOK, G_MID, G_MAP = over(120, 300), over(110, 230), over(230, 230)
G_FLAT = Image.new("RGBA", (W, H), NAVY + (200,))

def ctext(d, y, txt, f, fill, a=1.0, dy=0, shadow=True, cx=W / 2):
    x = cx - d.textlength(txt, font=f) / 2; al = int(255 * max(0, min(1, a)))
    if shadow: d.text((x + 3, y + dy + 4), txt, font=f, fill=(0, 0, 0, int(al * 0.7)))
    d.text((x, y + dy), txt, font=f, fill=fill + (al,))
def paste_alpha(im, sp, xy, a):
    if a <= 0: return
    s = sp.copy(); s.putalpha(s.getchannel("A").point(lambda v: int(v * a))); im.alpha_composite(s, xy)
def pill(d, y, txt, a, col=ACC, f=None, solid=False, h=116, tc=WHITE):
    f = f or fB(58); w = d.textlength(txt, font=f); x0 = (W - w) / 2 - 48
    d.rounded_rectangle([x0, y, x0 + w + 96, y + h], h / 2, fill=(col if solid else NAVY) + (int(238 * a),), outline=col + (int(255 * a),), width=4)
    d.text((W / 2, y + h / 2), txt, font=f, fill=tc + (int(255 * a),), anchor="mm")
def badge(d, x, y, n, r, a=1.0):
    d.ellipse([x - r, y - r, x + r, y + r], fill=GOLD + (int(255 * a),), outline=NAVY + (int(255 * a),), width=5)
    d.text((x, y), str(n), font=fX(int(r * 1.25)), fill=NAVY + (int(255 * a),), anchor="mm")
def dots(d, k, a):
    for j in range(5):
        d.rounded_rectangle([200 + j * 140, 1700, 320 + j * 140, 1714], 7, fill=(ACC if j <= k else (60, 70, 90)) + (int(255 * a),))

def frame(i):
    t = i / FPS
    s = max(k for k in range(len(S) - 1) if t >= S[k] - 1e-6); a, b = S[s], S[s + 1]; q = win(t, a, b)
    if s == 0:
        im = view(LINE, lerpcam((CW / 2, CH / 2, CW * 0.8), FULL, win(t, 0, b))).convert("RGBA"); im.alpha_composite(G_HOOK)
    elif s <= 4:
        k = s - 1; prev = FULL if k == 0 else CAMS[k - 1]
        p = win(t, a, a + 0.5); cam = lerpcam(prev, CAMS[k], p)
        cam = (cam[0], cam[1], cam[2] * (1 - 0.05 * max(0, q)))
        new = view(SPOTS[k], cam)
        if p < 1: new = Image.blend(view(LINE if k == 0 else SPOTS[k - 1], cam), new, ease(p))
        im = new.convert("RGBA"); im.alpha_composite(G_MID)
    elif s == 5:
        z = 1 + 0.06 * ease_io(q); w, h = W / z, H / z
        im = WHT.resize((W, H), Image.BILINEAR, box=((W - w) / 2, (H - h) / 2 * 0.6, (W + w) / 2, (H - h) / 2 * 0.6 + h))
        if t < a + .3: im = Image.blend(view(SPOTS[3], CAMS[3]), im, ease(win(t, a, a + .3)))
        im = im.convert("RGBA"); im.alpha_composite(G_MID)
    elif s == 6:
        im = view(LINE, lerpcam((CW / 2, CH / 2, CW * 0.94), FULL, q)).convert("RGBA")
        im.alpha_composite(Image.new("RGBA", (W, H), NAVY + (70,))); im.alpha_composite(G_MAP)
    elif s == 7:
        z = 1 + 0.08 * ease_io(q); w, h = W / z, H / z
        im = X51C.resize((W, H), Image.BILINEAR, box=((W - w) / 2, (H - h) / 2, (W + w) / 2, (H + h) / 2)).convert("RGBA")
        im.alpha_composite(G_MID)
    else:
        im = X51B.convert("RGBA"); im.alpha_composite(G_FLAT)
    o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o)

    if 1 <= s <= 7:
        al = fade(t, S[1], S[8], 0.3, 0.2)
        d.rounded_rectangle([W - LOGO_SM.width - 70, 50, W - 30, 80 + LOGO_SM.height], 26, fill=NAVY + (int(190 * al),))
        paste_alpha(o, LOGO_SM, (W - LOGO_SM.width - 50, 65), al)
    if s == 0:
        la = 1 - ease(win(t, b - .2, b)); sc = 0.92 + 0.08 * ease(win(t, 0, .5))
        d.rounded_rectangle([80, 80, W - 80, 140 + LOGO_BIG.height], 40, fill=NAVY + (int(205 * la),))
        lg = LOGO_BIG.resize((int(LOGO_BIG.width * sc), int(LOGO_BIG.height * sc)), Image.LANCZOS)
        paste_alpha(o, lg, ((W - lg.width) // 2, 110 + (LOGO_BIG.height - lg.height) // 2), la)
        dy = 24 * (1 - ease(win(t, 0, .35)))
        d.rounded_rectangle([50, 1270, W - 50, 1735], 44, fill=NAVY + (int(210 * la),))
        ctext(d, 1295, "Clínica con laboratorio:", fX(76), GOLD, la, dy)
        ctext(d, 1400, "¿Cuál elegirías?", fX(118), WHITE, la, dy)
        pill(d, 1580, "Comenta el número ↓", fade(t, 1.0, b, .3, .2), solid=True, f=fB(62), h=120)
    elif s <= 4:
        k = s - 1; x = fade(t, a + .15, b, .25, .12); dy = 30 * (1 - ease(win(t, a + .15, a + .45)))
        badge(d, 130, 150, s, 80, x)
        ctext(d, 1440, "Fresadora dental CAD/CAM", fM(50), GREY, x, dy)
        pill(d, 1525, NAMES[k], x, GOLD, fX(110), solid=True, h=165, tc=NAVY)
        dots(d, k, x)
    elif s == 5:
        x = fade(t, a + .2, b, .25, .15); dy = 30 * (1 - ease(win(t, a + .2, a + .5)))
        badge(d, 130, 150, 5, 80, x)
        ctext(d, 1395, "Y también…", fM(56), GREY, x, dy)
        pill(d, 1490, "Whiteth X5", x, GOLD, fX(104), solid=True, h=160, tc=NAVY)
        dots(d, 4, x)
    elif s == 6:
        x = fade(t, a + .2, b, .3, .15); z = W / CW
        cam = lerpcam((CW / 2, CH / 2, CW * 0.94), FULL, q); sc = CW / cam[2]
        ctext(d, 170, "¿Cuál va en", fX(100), WHITE, x)
        ctext(d, 285, "tu clínica?", fX(100), GOLD, x)
        for j, (x0, y0, x1, y1) in enumerate(BOX):
            px = (((x0 + x1) / 2) - (cam[0] - cam[2] / 2)) * W / cam[2]
            py = ((y0 + 70 + OY) - (cam[1] - cam[2] * H / W / 2)) * W / cam[2]
            badge(d, px, py, j + 1, 52, fade(t, a + .35 + j * .12, b, .25, .15))
        d.rounded_rectangle([60, 1530, W - 60, 1800], 40, fill=NAVY + (int(228 * x),), outline=ACC + (int(255 * x),), width=3)
        ctext(d, 1560, "Comenta: 1 · 2 · 3 · 4", fX(70), WHITE, x, shadow=False)
        ctext(d, 1665, "o 5 = Whiteth X5", fB(56), GOLD, x, shadow=False)
    elif s == 7:
        x = fade(t, a, b, .3, .15)
        ctext(d, 1300, "¿No sabes cuál?", fX(100), WHITE, x)
        ctext(d, 1420, "Te asesoramos", fX(100), GOLD, x)
        pill(d, 1575, "Cotización y demostración", fade(t, a + .35, b, .3, .15), f=fB(58))
    else:
        x = ease(win(t, a, a + .35))
        paste_alpha(o, LOGO_MD, ((W - LOGO_MD.width) // 2, 280), x)
        ctext(d, 620, "PIDE TU DEMO", fX(110), WHITE, x)
        ctext(d, 760, "Fresadoras dentales MAROCO", fB(58), GOLD, x)
        x2 = ease(win(t, a + .3, a + .7)); pu = 1 + (0.03 * math.sin((t - a) * 5) if t > a + .8 else 0)
        bw, bh = 940 * pu, 260 * pu; cy = 1060
        d.rounded_rectangle([(W - bw) / 2, cy - bh / 2, (W + bw) / 2, cy + bh / 2], 60, fill=(18, 140, 74, int(255 * x2)))
        ctext(d, cy - 98, "WhatsApp / Llamadas", fB(48), WHITE, x2, shadow=False)
        ctext(d, cy - 32, "988 691 137", fX(116), WHITE, x2, shadow=False)
        x3 = ease(win(t, a + .6, a + 1))
        ctext(d, 1260, "Asesoría, cotización y demostración", fM(48), WHITE, x3)
        ctext(d, 1335, "Envíos a todo el Perú", fM(48), WHITE, x3)
        ctext(d, 1470, "MAROCO IMPORTACIONES S.A.C.", fB(50), WHITE, x3)
        ctext(d, 1540, "Láser Fusión 3D · Lima, Perú", fM(44), GOLD, x3)
    im.alpha_composite(o)
    return im.convert("RGB")

if PREVIEW:
    for i in PREVIEW: frame(i).save(f"{sys.argv[3]}/p_{i}.jpg", quality=88)
    sys.exit()
p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                      "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                      "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
for i in range(N): p.stdin.write(frame(i).tobytes())
p.stdin.close(); sys.exit(p.wait())
