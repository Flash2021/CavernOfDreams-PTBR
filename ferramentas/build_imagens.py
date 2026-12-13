r"""Gera as imagens do instalador a partir do banner (instalador\imagens\banner.png):
 - wizard.bmp (painel lateral das telas de boas-vindas/final, proporção 164x314)
 - wizard_pequena.bmp (canto superior direito das demais telas, quadrada)"""
import os, sys
from PIL import Image, ImageFilter, ImageDraw
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(P, 'instalador', 'imagens')
ban = Image.open(os.path.join(D, 'banner.png')).convert('RGB')
W, H = 410, 785
# fundo: o próprio banner ampliado e desfocado
esc = H / ban.height
fundo = ban.resize((round(ban.width * esc), H), Image.LANCZOS)
x = (fundo.width - W) // 2 - 300
fundo = fundo.crop((x, 0, x + W, H)).filter(ImageFilter.GaussianBlur(14))
fundo = Image.blend(fundo, Image.new('RGB', fundo.size, (10, 10, 40)), 0.35)

def mascara(w, h, borda):
    m = Image.new('L', (w, h), 255); d = ImageDraw.Draw(m)
    for i in range(borda):
        v = round(255 * i / borda)
        d.rectangle((i, i, w - 1 - i, h - 1 - i), outline=v)
    return m.filter(ImageFilter.GaussianBlur(3))

def cola(regiao, y):
    c = ban.crop(regiao); c = c.resize((W, round(c.height * W / c.width)), Image.LANCZOS)
    fundo.paste(c, (0, y), mascara(c.width, c.height, 18))
    return c.height

cola((0, 0, 400, 320), 20)                                  # Fynn, ovo e logo
h = round(320 * W / 400); cola((748, 0, 1148, 320), H - h - 20)   # Sage
fundo.save(os.path.join(D, 'wizard.bmp'))
# pequena: logo
logo = ban.crop((25, 170, 275, 300)); lado = 250
peq = Image.new('RGB', (lado, lado), (255, 255, 255))
peq.paste(logo, (0, (lado - logo.height) // 2))
peq.resize((138, 138), Image.LANCZOS).save(os.path.join(D, 'wizard_pequena.bmp'))
print('ok')
