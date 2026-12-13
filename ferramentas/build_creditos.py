r"""Gera instalador\imagens\creditos.bmp — faixa de créditos "Flash21" (pedido do usuário):
 - azul = mar de verdade (ondas trocoides com crista pontuda, espuma e volume);
 - amarelo = raios que caem do alto sobre as cristas;
 - gema-escudo do usuário (contorno de instalador\imagens\escudo_referencia.jfif, sem o raio), cristal azul-escuro
   facetado estilo cartoon, encostada no nome; um fio de água sobe do mar e gira em volta dela (o cristal controla o mar).
Faixa padrão de todos os instaladores: copiar o creditos.bmp para os outros projetos."""
import os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(P, 'instalador', 'imagens', 'creditos.bmp')
S = 3                                   # desenha em 3x e reduz (antisserrilhado)
W, H = 760 * S, 120 * S
F = r'C:\Windows\Fonts'
NOITE, CEU = (4, 10, 32), (12, 30, 78)
ESPUMA = (225, 242, 255)
OURO, OURO_CLARO, BRANCO_QUENTE = (255, 200, 40), (255, 232, 130), (255, 250, 225)
AGUA_LUZ = (140, 215, 255)
random.seed(21)

def mistura(a, b, u): return tuple(round(a[i] * (1 - u) + b[i] * u) for i in range(3))
def tom(c, k): return tuple(max(0, min(255, round(v * k))) for v in c)
def pinta(img, cor, mascara):        # aplica uma cor através de uma máscara L
    return Image.composite(Image.new('RGB', img.size, cor), img, mascara)

# ---------------- textos e posições (o grupo gema + nome fica centralizado) ----------------
f1 = ImageFont.truetype(os.path.join(F, 'segoeuisl.ttf'), 19 * S)
f2 = ImageFont.truetype(os.path.join(F, 'georgiaz.ttf'), 50 * S)
t1, t2 = 'T R A D U Ç Ã O   P T - B R', 'Flash21'
tmp = ImageDraw.Draw(Image.new('L', (1, 1)))
w1 = tmp.textlength(t1, font=f1); w2 = tmp.textlength(t2, font=f2)
GEMA_H = 60 * S; GEMA_W = int(GEMA_H * 0.86)
grupo = GEMA_W + 6 * S + w2
gx0 = (W - grupo) / 2 - 4 * S
x2, y2 = gx0 + GEMA_W + 6 * S, 34 * S
x1, y1 = x2 + (w2 - w1) / 2, 9 * S
GCX, GCY = gx0 + GEMA_W / 2, 60 * S            # centro da gema

# ---------------- céu ----------------
fundo = Image.new('RGB', (W, H)); d = ImageDraw.Draw(fundo)
for y in range(H):
    d.line((0, y, W, y), fill=mistura(NOITE, CEU, y / (H - 1)))
# leve clarão azul do cristal no céu
aura = Image.new('L', (W, H), 0); ImageDraw.Draw(aura).ellipse((GCX - 90 * S, GCY - 60 * S, GCX + 90 * S, GCY + 60 * S), fill=110)
fundo = pinta(fundo, (40, 120, 220), aura.filter(ImageFilter.GaussianBlur(30 * S)))
d = ImageDraw.Draw(fundo)

# ---------------- mar: ondas trocoides (crista pontuda, vale largo) ----------------
MARES = [(14, 40, 104), (18, 52, 126), (22, 66, 150), (28, 82, 174), (36, 100, 198)]
CAMADAS = [(79, 3.2, 44), (86, 3.8, 52), (94, 4.4, 40), (102, 5.0, 58), (111, 5.6, 46)]   # base, altura, comprimento (px)

def puxao(x):                         # o mar sobe na direção do cristal
    return 7 * S * math.exp(-((x - GCX) / (34 * S)) ** 2)

def trocoide(base, a, comp, fase, k_puxao):
    k = 2 * math.pi / comp; r = a * 0.9
    pts = []; th = -2 * math.pi
    while True:
        x = th / k - r * math.sin(th + fase) * 0.85
        var = 0.55 + 0.45 * (0.5 + 0.5 * math.sin(x / (97 * S) + fase * 3)) * (0.6 + 0.4 * math.sin(x / (41 * S) + fase))
        y = base - a * var * math.cos(th + fase) - k_puxao * puxao(x)
        pts.append((x, y))
        if x > W + comp: break
        th += 0.05
    return pts

# mar em estilo anime: sombreamento em faixas (cel), espuma rendada, traços de reflexo e brilhos
CIANO = (110, 200, 255)
rs = random.Random(2121)                 # sorteios do mar novo (não mexem nos dos raios)
def brilho_estrela(dd, x, y, r, alfa):
    dd.polygon([(x, y - r), (x + r * .14, y - r * .14), (x + r, y), (x + r * .14, y + r * .14),
                (x, y + r), (x - r * .14, y + r * .14), (x - r, y), (x - r * .14, y - r * .14)], fill=(255, 255, 255, alfa))
camadas = []
for i, (base, a, comp) in enumerate(CAMADAS):
    pts = trocoide(base * S, a * S, comp * S, random.uniform(0, 6.28), [1.0, 0.8, 0.5, 0.25, 0.1][i])
    camadas.append(pts)
    cor = MARES[i]
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).polygon(pts + [(W + S, H + S), (-S, H + S)], fill=255)
    top = min(p[1] for p in pts)
    # corpo: crista clara puxada para o ciano -> cor -> fundo profundo
    claro, fundo_ = mistura(tom(cor, 1.3), CIANO, 0.35), tom(cor, 0.62)
    grad = Image.new('RGB', (W, H)); dgd = ImageDraw.Draw(grad)
    for y in range(H):
        u = max(0.0, (y - top) / (H - top))
        c = mistura(claro, cor, min(1, u * 4)) if u < 0.25 else mistura(cor, fundo_, min(1, (u - 0.25) / 0.75))
        dgd.line((0, y, W, y), fill=c)
    fundo = Image.composite(grad, fundo, m)
    # cel: abaixo da crista deslocada, um tom mais escuro (fica uma faixa clara com a forma da onda)
    desl = (2.6 + 0.7 * i) * S
    m2 = Image.new('L', (W, H), 0); ImageDraw.Draw(m2).polygon([(x, y + desl) for x, y in pts] + [(W + S, H + S), (-S, H + S)], fill=110)
    fundo = pinta(fundo, fundo_, ImageChops.multiply(m2, m))
    m3 = Image.new('L', (W, H), 0); ImageDraw.Draw(m3).polygon([(x, y + desl * 2.3) for x, y in pts] + [(W + S, H + S), (-S, H + S)], fill=70)
    fundo = pinta(fundo, tom(fundo_, 0.8), ImageChops.multiply(m3, m))
    d = ImageDraw.Draw(fundo)
    d.line(pts, fill=tom(cor, 0.55), width=S)                                  # linha escura separando da onda de trás
    d.line([(x, y + 0.7 * S) for x, y in pts], fill=mistura(tom(cor, 2.0), CIANO, 0.4), width=S)   # aresta iluminada
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); do = ImageDraw.Draw(ov)
    # traços horizontais de reflexo (tracejados, mais densos perto da crista)
    for _ in range(16 + 6 * i):
        x = rs.uniform(0, W); y = rs.uniform(top + desl, min(H - S, top + desl + (10 + 2 * i) * S))
        if m.getpixel((min(W - 1, int(x)), min(H - 1, int(y)))) < 128: continue
        L = rs.uniform(3, 16) * S; alfa = rs.randint(70, 170)
        xx = x
        while xx < x + L:
            seg = rs.uniform(1.5, 5) * S
            do.line((xx, y, min(x + L, xx + seg), y), fill=mistura(tom(cor, 1.8), CIANO, 0.5) + (alfa,), width=max(1, S // 2 + 1))
            xx += seg + rs.uniform(0.8, 2.5) * S
    # espuma rendada nas cristas altas + respingos
    picos = [pts[j] for j in range(1, len(pts) - 1) if pts[j][1] <= pts[j - 1][1] and pts[j][1] <= pts[j + 1][1]]
    for xb, yb in picos:
        alto = (base * S - yb) / (a * S)
        if alto < 0.7 or rs.random() < 0.3: continue
        larg = rs.uniform(7, 12 + 2 * i) * S
        for x, y in pts:
            if abs(x - xb) > larg / 2 or rs.random() < 0.25: continue
            u = 1 - abs(x - xb) / (larg / 2)
            r = (0.35 + 1.0 * u * rs.uniform(0.6, 1.2)) * S
            do.ellipse((x - r, y + 0.5 * S - r, x + r, y + 0.5 * S + r), fill=ESPUMA + (int(150 + 100 * u),))
        for _ in range(int(3 + 2 * alto)):                                     # gotinhas acima/abaixo da crista
            x = xb + rs.uniform(-larg / 2, larg / 2); y = yb + rs.uniform(-3.5, 3) * S; rr = rs.uniform(0.3, 0.8) * S
            do.ellipse((x - rr, y - rr, x + rr, y + rr), fill=ESPUMA + (rs.randint(120, 230),))
        if i >= 2 and rs.random() < 0.35:                                 # brilho em estrela
            brilho_estrela(do, xb + rs.uniform(-2, 2) * S, yb - 0.5 * S, rs.uniform(2.2, 3.6) * S, 230)
    fundo = Image.alpha_composite(fundo.convert('RGBA'), ov).convert('RGB')
    # repete o consumo do gerador aleatório da versão anterior, para os raios saírem iguais aos aprovados
    for xb, yb in [pts[j] for j in range(1, len(pts) - 1) if pts[j][1] <= pts[j - 1][1] and pts[j][1] <= pts[j + 1][1]]:
        if (base * S - yb) / (a * S) < 0.75 or random.random() < 0.35: continue
        random.uniform(5, 9 + 2 * i)
    for _ in range(6 + 3 * i): random.uniform(0, W); random.uniform(0, 1); random.uniform(4, 12)
    d = ImageDraw.Draw(fundo)

# ---------------- raios ----------------
def raio(p0, p1, desvio, nivel, galhos):
    pts = [p0, p1]
    for _ in range(nivel):
        novo = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1
            off = random.uniform(-desvio, desvio)
            novo += [(mx - dy / L * off, my + dx / L * off), b]
        pts = novo; desvio *= 0.55
    seg = [pts]
    for _ in range(galhos):
        i = random.randint(len(pts) // 5, len(pts) * 3 // 4); a = pts[i]
        ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0]) + random.choice((-1, 1)) * random.uniform(0.4, 0.9)
        comp = math.hypot(p1[0] - p0[0], p1[1] - p0[1]) * random.uniform(0.18, 0.35)
        seg += raio(a, (a[0] + comp * math.cos(ang), a[1] + comp * math.sin(ang)), desvio * 2.2, max(3, nivel - 2), 0)
    return seg

def crista_em(x):
    pts = camadas[0]; return min(pts, key=lambda p: abs(p[0] - x))

luz = Image.new('L', (W, H), 0); dl = ImageDraw.Draw(luz)
nucleo = Image.new('L', (W, H), 0); dn = ImageDraw.Draw(nucleo)
for k, (xt, xc) in enumerate([(-10, 130), (770, 640), (70, 175), (690, 590)]):
    p0 = (xt * S, -5 * S); p1 = crista_em(xc * S)
    for s in raio(p0, p1, (18 if k < 2 else 11) * S, 7, 2 if k < 2 else 0):
        larg = (3 if k < 2 else 2) * S
        dl.line(s, fill=255, width=larg * 4, joint='curve'); dn.line(s, fill=255, width=larg, joint='curve')
    cx, cy = p1; r = (14 if k < 2 else 8) * S
    dl.ellipse((cx - r * 2, cy - r, cx + r * 2, cy + r), fill=200)
# reflexo dos raios na água: coluna de traços dourados tremulando abaixo de cada impacto
refl = Image.new('L', (W, H), 0); dr = ImageDraw.Draw(refl)
for k, (xt, xc) in enumerate([(-10, 130), (770, 640), (70, 175), (690, 590)]):
    cx, cy = crista_em(xc * S); y = cy + 3 * S; n = 0
    while y < H:
        larg = (random.uniform(6, 14) if k < 2 else random.uniform(3, 8)) * S * (1 - 0.4 * (y - cy) / (H - cy))
        x = cx + random.uniform(-3, 3) * S
        dr.line((x - larg / 2, y, x + larg / 2, y), fill=int((230 if k < 2 else 150) * (1 - 0.6 * (y - cy) / (H - cy))), width=max(1, S // 2 + 1))
        y += random.uniform(1.6, 3.2) * S; n += 1
fundo = pinta(fundo, OURO, refl.filter(ImageFilter.GaussianBlur(0.6 * S)))
fundo = pinta(fundo, OURO, refl.filter(ImageFilter.GaussianBlur(4 * S)).point(lambda v: int(v * 0.5)))
fundo = pinta(fundo, OURO, luz.filter(ImageFilter.GaussianBlur(7 * S)).point(lambda v: int(v * 0.75)))
fundo = pinta(fundo, OURO_CLARO, nucleo.filter(ImageFilter.GaussianBlur(1.2 * S)))
fundo = pinta(fundo, BRANCO_QUENTE, nucleo.filter(ImageFilter.MinFilter(3)).point(lambda v: int(v * 0.8)))
d = ImageDraw.Draw(fundo)

# ---------------- fio de água controlado pelo cristal ----------------
XS_FIO = GCX + GEMA_W * 0.95 * math.cos(math.pi * 0.95)          # onde o fio sai do mar
MAR_Y = max(p[1] for p in camadas[0] if abs(p[0] - XS_FIO) < 6 * S) + 1.5 * S
def fio_agua():
    """sobe do mar à esquerda da gema e dá ~1,4 volta em torno dela, terminando à direita em gotas."""
    pts = []
    n = 500
    for i in range(n + 1):
        t = i / n
        th = math.pi * 0.95 + t * 2 * math.pi * 1.4
        sobe = 1 - (1 - min(1, t * 1.6)) ** 2                          # sobe rápido e depois orbita
        cy = MAR_Y * (1 - sobe) + (GCY + 6 * S) * sobe - t * 10 * S
        rx = GEMA_W * (0.95 - 0.35 * t); ry = GEMA_H * (0.20 + 0.06 * t)
        x = GCX + rx * math.cos(th); y = cy + ry * math.sin(th) * sobe
        w = (7.5 * (1 - t) ** 0.8 + 1.2) * S
        pts.append((x, y, w, t, math.sin(th)))
    return pts
FIO = fio_agua()

def desenha_fio(img, frente):
    dd = ImageDraw.Draw(img)
    for x, y, w, t, sn in FIO:
        if (sn > 0) != frente: continue
        c = mistura((60, 150, 235), AGUA_LUZ, min(1, t * 1.3))
        dd.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=c)
    for (xa, ya, wa, ta, sa), (xb, yb, wb, tb, sb) in zip(FIO, FIO[1:]):
        if (sa > 0) != frente: continue
        dd.line((xa, ya - wa * 0.32, xb, yb - wb * 0.32), fill=ESPUMA, width=max(1, int(S * 0.9)))   # brilho de cima
    return img

# ondulações no mar onde a água sobe
for k in range(3):
    rx, ry = (10 + 9 * k) * S, (2.2 + 1.6 * k) * S
    cx = FIO[0][0]; cy = MAR_Y + 2 * S
    d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), outline=tom(ESPUMA, 0.9 - 0.2 * k), width=S)
# respingos na base
for _ in range(18):
    a = random.uniform(math.pi, 2 * math.pi); r = random.uniform(4, 14) * S
    x = FIO[0][0] + r * math.cos(a); y = MAR_Y + r * 0.6 * math.sin(a) - random.uniform(0, 4) * S
    rr = random.uniform(0.5, 1.4) * S; d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=ESPUMA)
fundo = desenha_fio(fundo, frente=False)                 # parte que passa atrás da gema

# ---------------- gema-escudo ----------------
# contorno fino (pixels da imagem de referência 448x446) e vértices de lapidação
FINO = [(45, 40), (80, 58), (120, 72), (160, 70), (185, 50), (200, 24), (207, 6), (213, 26), (232, 52), (262, 68), (300, 75),
        (340, 66), (385, 40), (387, 70), (388, 135), (389, 180), (383, 225), (370, 262), (350, 296), (325, 320), (295, 341),
        (265, 366), (240, 394), (225, 420), (217, 440), (205, 410), (180, 376), (140, 336), (100, 306), (76, 280),
        (60, 240), (50, 190), (44, 130), (44, 60)]
CHAVE = [(45, 40), (128, 74), (207, 6), (292, 76), (385, 40), (388, 175), (330, 318), (217, 440), (98, 305), (44, 175)]
def gema(h):
    w = int(h * 0.86); sx, sy = w / 448, h / 446
    g = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    fino = [(x * sx, y * sy) for x, y in FINO]
    c = (0.49 * w, 0.44 * h)
    P = [(c[0] + (x * sx - c[0]) * 1.12, c[1] + (y * sy - c[1]) * 1.12) for x, y in CHAVE]   # cobre a silhueta toda
    T = [(c[0] + (x * sx - c[0]) * 0.50, c[1] + (y * sy - c[1]) * 0.50) for x, y in CHAVE]
    cor = Image.new('RGB', (w, h)); dg = ImageDraw.Draw(cor)
    ESC, MED, CLA, BRI = (16, 44, 128), (30, 78, 182), (78, 150, 238), (175, 220, 255)
    niveis = [(8, 22, 74), ESC, MED, CLA]; luz = (-0.62, -0.78); n = len(P)
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        mx, my = (a[0] + b[0]) / 2 - c[0], (a[1] + b[1]) / 2 - c[1]; L = math.hypot(mx, my) or 1
        k = (mx / L * luz[0] + my / L * luz[1] + 1) / 2
        cc = niveis[min(3, int(k * 4))]
        dg.polygon([a, b, T[(i + 1) % n], T[i]], fill=cc)
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        dg.polygon([m, T[(i + 1) % n], T[i]], fill=mistura(cc, (4, 10, 40), 0.25))
    cm = (c[0] - 0.03 * w, c[1] - 0.04 * h)
    for i in range(n):
        a, b = T[i], T[(i + 1) % n]
        mx, my = (a[0] + b[0]) / 2 - cm[0], (a[1] + b[1]) / 2 - cm[1]
        k = (-(mx * luz[0] + my * luz[1]) / (math.hypot(mx, my) or 1) + 1) / 2
        dg.polygon([a, b, cm], fill=mistura(MED, CLA, 0.25 + 0.6 * k) if i % 2 else mistura(ESC, MED, 0.35 + 0.6 * k))
    for i in range(n):
        dg.line([P[i], T[i]], fill=(110, 170, 245), width=max(1, S // 2 + 1))
        dg.line([T[i], cm], fill=(90, 150, 235), width=max(1, S // 2))
    dg.line(T + [T[0]], fill=(130, 190, 255), width=max(1, S // 2 + 1))
    g.paste(cor, (0, 0))
    mask = Image.new('L', (w, h), 0); ImageDraw.Draw(mask).polygon(fino, fill=255)
    g.putalpha(mask)
    ov = Image.new('RGBA', (w, h), (0, 0, 0, 0)); do = ImageDraw.Draw(ov)
    do.polygon([(0.17 * w, 0.22 * h), (0.29 * w, 0.18 * h), (0.22 * w, 0.52 * h), (0.14 * w, 0.48 * h)], fill=(215, 238, 255, 140))
    do.polygon([(0.33 * w, 0.21 * h), (0.38 * w, 0.19 * h), (0.28 * w, 0.52 * h), (0.25 * w, 0.52 * h)], fill=(230, 245, 255, 110))
    do.polygon([(0.48 * w, 0.92 * h), (0.62 * w, 0.66 * h), (0.52 * w, 0.62 * h)], fill=(120, 200, 255, 100))
    ov.putalpha(ImageChops.multiply(ov.split()[3], mask)); g.alpha_composite(ov)
    dg = ImageDraw.Draw(g)
    dg.line(fino[:7], fill=BRI + (255,), width=S)                    # borda de cima à esquerda iluminada
    dg.line(fino[-4:] + fino[:1], fill=BRI + (200,), width=S)
    dg.line(fino + [fino[0]], fill=(2, 6, 26, 255), width=int(2.4 * S), joint='curve')   # contorno cartoon
    sx_, sy_, r = 0.30 * w, 0.30 * h, 0.13 * h                         # brilho em estrela
    dg.polygon([(sx_, sy_ - r), (sx_ + r * .16, sy_ - r * .16), (sx_ + r * .7, sy_), (sx_ + r * .16, sy_ + r * .16),
                (sx_, sy_ + r * .7), (sx_ - r * .16, sy_ + r * .16), (sx_ - r * .7, sy_), (sx_ - r * .16, sy_ - r * .16)], fill=(255, 255, 255, 235))
    return g

g = gema(GEMA_H).rotate(-8, resample=Image.BICUBIC, expand=True)
gx, gy = int(GCX - g.width / 2), int(GCY - g.height / 2)
a = g.split()[3]
sombra = Image.new('L', (W, H), 0); sombra.paste(a, (gx + 3 * S, gy + 4 * S))
fundo = pinta(fundo, NOITE, sombra.filter(ImageFilter.GaussianBlur(3 * S)).point(lambda v: int(v * 0.6)))
au = Image.new('L', (W, H), 0); au.paste(a, (gx, gy))
fundo = pinta(fundo, (90, 180, 255), au.filter(ImageFilter.GaussianBlur(8 * S)).point(lambda v: int(v * 0.55)))
fundo.paste(g, (gx, gy), g)
fundo = desenha_fio(fundo, frente=True)                  # parte que passa na frente da gema
d = ImageDraw.Draw(fundo)
# gotas soltas no fim do fio
xe, ye = FIO[-1][0], FIO[-1][1]
for _ in range(10):
    x = xe + random.uniform(-6, 10) * S; y = ye + random.uniform(-6, 6) * S; rr = random.uniform(0.5, 1.3) * S
    d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=AGUA_LUZ)

# ---------------- molduras ----------------
d.rectangle((2 * S, 2 * S, W - 3 * S, H - 3 * S), outline=OURO, width=S)
d.rectangle((6 * S, 6 * S, W - 7 * S, H - 7 * S), outline=(40, 100, 180), width=S)

# ---------------- textos ----------------
cam = Image.new('L', (W, H), 0); ImageDraw.Draw(cam).text((x2, y2), t2, font=f2, fill=255)
fundo = pinta(fundo, OURO, cam.filter(ImageFilter.GaussianBlur(8 * S)).point(lambda v: min(255, int(v * 1.3))))
d = ImageDraw.Draw(fundo)
d.text((x1 + S, y1 + S), t1, font=f1, fill=NOITE)
d.text((x1, y1), t1, font=f1, fill=(225, 240, 255))
d.text((x2 + 2 * S, y2 + 3 * S), t2, font=f2, fill=NOITE)
d.text((x2, y2), t2, font=f2, fill=(255, 214, 64))
fundo.resize((W // S, H // S), Image.LANCZOS).save(OUT)
print('ok', OUT)
