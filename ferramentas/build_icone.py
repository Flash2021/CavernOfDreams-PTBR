r"""Gera instalador\imagens\icone.ico — ícone padrão dos instaladores Flash21: a gema-escudo da faixa de créditos
com dois raios dourados batendo nela. Duas artes: detalhada (48–256 px) e simplificada (16–32 px, contorno grosso,
raios sem galhos). O .ico é montado à mão (entradas PNG), cada tamanho com a sua arte.
Copiar o icone.ico para os outros projetos (SetupIconFile no .iss)."""
import os, io, math, random, struct
from PIL import Image, ImageDraw, ImageFilter, ImageChops
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(P, 'instalador', 'imagens', 'icone.ico')
OURO, OURO_CLARO, BRANCO_QUENTE = (255, 200, 40), (255, 232, 130), (255, 250, 225)

def mistura(a, b, u): return tuple(round(a[i] * (1 - u) + b[i] * u) for i in range(3))

FINO = [(45, 40), (80, 58), (120, 72), (160, 70), (185, 50), (200, 24), (207, 6), (213, 26), (232, 52), (262, 68), (300, 75),
        (340, 66), (385, 40), (387, 70), (388, 135), (389, 180), (383, 225), (370, 262), (350, 296), (325, 320), (295, 341),
        (265, 366), (240, 394), (225, 420), (217, 440), (205, 410), (180, 376), (140, 336), (100, 306), (76, 280),
        (60, 240), (50, 190), (44, 130), (44, 60)]
CHAVE = [(45, 40), (128, 74), (207, 6), (292, 76), (385, 40), (388, 175), (330, 318), (217, 440), (98, 305), (44, 175)]

def gema(h, simples=False):
    """mesma gema da faixa de créditos (build_creditos.py), com espessuras proporcionais ao tamanho"""
    S = h / 60
    w = int(h * 0.86); sx, sy = w / 448, h / 446
    g = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    fino = [(x * sx, y * sy) for x, y in FINO]
    c = (0.49 * w, 0.44 * h)
    Pp = [(c[0] + (x * sx - c[0]) * 1.12, c[1] + (y * sy - c[1]) * 1.12) for x, y in CHAVE]
    T = [(c[0] + (x * sx - c[0]) * 0.50, c[1] + (y * sy - c[1]) * 0.50) for x, y in CHAVE]
    cor = Image.new('RGB', (w, h)); dg = ImageDraw.Draw(cor)
    ESC, MED, CLA, BRI = (16, 44, 128), (30, 78, 182), (78, 150, 238), (175, 220, 255)
    niveis = [(8, 22, 74), ESC, MED, CLA]; luz = (-0.62, -0.78); n = len(Pp)
    for i in range(n):
        a, b = Pp[i], Pp[(i + 1) % n]
        mx, my = (a[0] + b[0]) / 2 - c[0], (a[1] + b[1]) / 2 - c[1]; L = math.hypot(mx, my) or 1
        k = (mx / L * luz[0] + my / L * luz[1] + 1) / 2
        cc = niveis[min(3, int(k * 4))]
        dg.polygon([a, b, T[(i + 1) % n], T[i]], fill=cc)
        if not simples:
            m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            dg.polygon([m, T[(i + 1) % n], T[i]], fill=mistura(cc, (4, 10, 40), 0.25))
    cm = (c[0] - 0.03 * w, c[1] - 0.04 * h)
    for i in range(n):
        a, b = T[i], T[(i + 1) % n]
        mx, my = (a[0] + b[0]) / 2 - cm[0], (a[1] + b[1]) / 2 - cm[1]
        k = (-(mx * luz[0] + my * luz[1]) / (math.hypot(mx, my) or 1) + 1) / 2
        dg.polygon([a, b, cm], fill=mistura(MED, CLA, 0.25 + 0.6 * k) if i % 2 else mistura(ESC, MED, 0.35 + 0.6 * k))
    if not simples:
        for i in range(n):
            dg.line([Pp[i], T[i]], fill=(110, 170, 245), width=max(1, int(S / 2 + 1)))
            dg.line([T[i], cm], fill=(90, 150, 235), width=max(1, int(S / 2)))
        dg.line(T + [T[0]], fill=(130, 190, 255), width=max(1, int(S / 2 + 1)))
    g.paste(cor, (0, 0))
    mask = Image.new('L', (w, h), 0); ImageDraw.Draw(mask).polygon(fino, fill=255)
    g.putalpha(mask)
    ov = Image.new('RGBA', (w, h), (0, 0, 0, 0)); do = ImageDraw.Draw(ov)
    do.polygon([(0.17 * w, 0.22 * h), (0.29 * w, 0.18 * h), (0.22 * w, 0.52 * h), (0.14 * w, 0.48 * h)], fill=(215, 238, 255, 140))
    do.polygon([(0.33 * w, 0.21 * h), (0.38 * w, 0.19 * h), (0.28 * w, 0.52 * h), (0.25 * w, 0.52 * h)], fill=(230, 245, 255, 110))
    ov.putalpha(ImageChops.multiply(ov.split()[3], mask)); g.alpha_composite(ov)
    dg = ImageDraw.Draw(g)
    dg.line(fino[:7], fill=BRI + (255,), width=int(S))
    contorno = int((4.2 if simples else 2.4) * S)
    dg.line(fino + [fino[0]], fill=(2, 6, 26, 255), width=contorno, joint='curve')
    sx_, sy_, r = 0.30 * w, 0.30 * h, (0.16 if simples else 0.13) * h
    dg.polygon([(sx_, sy_ - r), (sx_ + r * .16, sy_ - r * .16), (sx_ + r * .7, sy_), (sx_ + r * .16, sy_ + r * .16),
                (sx_, sy_ + r * .7), (sx_ - r * .16, sy_ + r * .16), (sx_ - r * .7, sy_), (sx_ - r * .16, sy_ - r * .16)], fill=(255, 255, 255, 240))
    return g, fino

def raio(rng, p0, p1, desvio, nivel, galhos):
    pts = [p0, p1]
    for _ in range(nivel):
        novo = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1
            off = rng.uniform(-desvio, desvio)
            novo += [(mx - dy / L * off, my + dx / L * off), b]
        pts = novo; desvio *= 0.55
    seg = [pts]
    for _ in range(galhos):
        i = rng.randint(len(pts) // 4, len(pts) * 2 // 3); a = pts[i]
        ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0]) + rng.choice((-1, 1)) * rng.uniform(0.5, 0.9)
        comp = math.hypot(p1[0] - p0[0], p1[1] - p0[1]) * rng.uniform(0.2, 0.32)
        seg += raio(rng, a, (a[0] + comp * math.cos(ang), a[1] + comp * math.sin(ang)), desvio * 2.2, max(2, nivel - 2), 0)
    return seg

NOITE, CEU = (4, 10, 32), (14, 36, 92)

def fundo_icone(N):
    """quadrado de cantos arredondados: céu noturno da faixa de créditos + moldura dourada fina"""
    r = int(N * 0.19); m = int(N * 0.02)
    grad = Image.new('RGB', (N, N)); dg = ImageDraw.Draw(grad)
    for y in range(N): dg.line((0, y, N, y), fill=mistura(NOITE, CEU, y / (N - 1)))
    mask = Image.new('L', (N, N), 0); ImageDraw.Draw(mask).rounded_rectangle((m, m, N - 1 - m, N - 1 - m), r, fill=255)
    img = Image.new('RGBA', (N, N), (0, 0, 0, 0)); img.paste(grad, (0, 0), mask)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((m, m, N - 1 - m, N - 1 - m), r, outline=OURO + (255,), width=int(N * 0.016))
    d.rounded_rectangle((m + N * 0.035, m + N * 0.035, N - 1 - m - N * 0.035, N - 1 - m - N * 0.035), r - int(N * 0.03),
                        outline=(40, 100, 180, 255), width=int(N * 0.008))
    return img, mask

def arte(simples):
    N = 1024
    img, mask = fundo_icone(N)
    gh = int(N * (0.66 if simples else 0.60))
    g, fino = gema(gh, simples)                       # escudo reto (sem inclinação)
    gx, gy = (N - g.width) // 2, int(N * (0.30 if simples else 0.31))
    # clarão azul do cristal no fundo
    cl = Image.new('L', (N, N), 0); ImageDraw.Draw(cl).ellipse((N * 0.18, N * 0.28, N * 0.82, N * 0.90), fill=150)
    c = Image.new('RGBA', (N, N), (40, 120, 220, 0)); c.putalpha(ImageChops.multiply(cl.filter(ImageFilter.GaussianBlur(N * 0.08)), mask))
    img.alpha_composite(c)
    rng = random.Random(21)
    luz = Image.new('L', (N, N), 0); nuc = Image.new('L', (N, N), 0)
    dl, dn = ImageDraw.Draw(luz), ImageDraw.Draw(nuc)
    # um raio de cada canto de cima até as duas pontas de cima do escudo
    esq = (gx + fino[0][0] + N * 0.01, gy + fino[0][1] + N * 0.01)
    dir_ = (gx + fino[12][0] - N * 0.01, gy + fino[12][1] + N * 0.01)
    imp = [esq, dir_]
    for k, (p0, p1) in enumerate([((N * 0.07, N * 0.07), esq), ((N * 0.93, N * 0.07), dir_)]):
        L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        segs = raio(rng, p0, p1, L * (0.26 if simples else 0.30), 3 if simples else 4, 0 if simples else 1)
        lg = N * (0.055 if simples else 0.030)
        for s in segs:
            dl.line(s, fill=255, width=int(lg * 3.2), joint='curve'); dn.line(s, fill=255, width=int(lg), joint='curve')
        r = N * (0.06 if simples else 0.085)
        dl.ellipse((p1[0] - r, p1[1] - r * 0.7, p1[0] + r, p1[1] + r * 0.7), fill=230)
    a = Image.new('L', (N, N), 0); a.paste(g.split()[3], (gx, gy))
    aura = Image.new('RGBA', (N, N), (90, 180, 255, 0)); aura.putalpha(a.filter(ImageFilter.GaussianBlur(N * 0.03)).point(lambda v: int(v * 0.6)))
    img.alpha_composite(aura)
    def camada(cor, m):
        c = Image.new('RGBA', (N, N), cor + (0,)); c.putalpha(ImageChops.multiply(m, mask)); return c
    img.alpha_composite(camada(OURO, luz.filter(ImageFilter.GaussianBlur(N * (0.012 if simples else 0.02))).point(lambda v: int(v * 0.85))))
    img.alpha_composite(g, (gx, gy))
    img.alpha_composite(camada(OURO_CLARO, nuc.filter(ImageFilter.GaussianBlur(N * 0.003))))
    img.alpha_composite(camada(BRANCO_QUENTE, nuc.filter(ImageFilter.MinFilter(9 if simples else 5)).point(lambda v: int(v * 0.9))))
    for (x, y) in imp:                                # faíscas no impacto
        for _ in range(0 if simples else 9):
            ang = rng.uniform(math.pi, 2 * math.pi); L = rng.uniform(0.03, 0.06) * N
            ImageDraw.Draw(img).line((x, y, x + L * math.cos(ang), y + L * math.sin(ang)), fill=OURO_CLARO + (230,), width=int(N * 0.006))
    return img
def monta_ico(imagens, caminho):
    dados = []
    for im in imagens:
        b = io.BytesIO(); im.save(b, 'PNG'); dados.append((im.size[0], b.getvalue()))
    cab = struct.pack('<HHH', 0, 1, len(dados)); off = 6 + 16 * len(dados); ent = b''; corpo = b''
    for lado, png in dados:
        ent += struct.pack('<BBBBHHII', lado % 256, lado % 256, 0, 0, 1, 32, len(png), off + len(corpo)); corpo += png
    open(caminho, 'wb').write(cab + ent + corpo)

det, simp = arte(False), arte(True)
tam = [256, 128, 64, 48, 32, 24, 16]
imgs = [(det if t >= 48 else simp).resize((t, t), Image.LANCZOS) for t in tam]
monta_ico(imgs, OUT)
prev = Image.new('RGBA', (sum(tam) + 20 * len(tam), 256), (235, 235, 240, 255)); x = 0
for im in imgs: prev.alpha_composite(im, (x, 256 - im.height)); x += im.width + 20
prev.save(os.path.join(P, 'instalador', 'imagens', 'icone_previa.png'))
print('ok', OUT)
