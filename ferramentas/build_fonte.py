"""Cria letras acentuadas na fonte BaksoSapi SDF (título/menu principal), compondo glifos que ela já tem:
base + sinal (~ ^ ` espelhado, vírgula como cedilha). O atlas SDF passa de 256x256 para 256x512.
Lê o original de backup/sharedassets0.assets e grava build/sharedassets0.assets (+ build/fonte_preview.png).
Uso: build_fonte.py [--instalar]"""
import sys, os, shutil
import numpy as np
from PIL import Image
import UnityPy
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator
sys.stdout.reconfigure(encoding='utf-8')
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B, OUT = os.path.join(P, 'backup'), os.path.join(P, 'build')
G = r'C:\Program Files (x86)\Steam\steamapps\common\Cavern of Dreams\Cavern of Dreams_Data'
ARQ = 'sharedassets0.assets'
FONTE, MAT, TEX = 209, 20, 23          # path_ids: TMP_FontAsset, material, atlas
PAD = 5
if not os.path.exists(os.path.join(B, ARQ)): shutil.copyfile(os.path.join(G, ARQ), os.path.join(B, ARQ))
esp = os.path.join(OUT, '_espelho'); os.makedirs(esp, exist_ok=True)
shutil.copyfile(os.path.join(B, ARQ), os.path.join(esp, ARQ))
for x in ('globalgamemanagers', 'globalgamemanagers.assets', 'sharedassets0.assets.resS'):
    if not os.path.exists(os.path.join(esp, x)): shutil.copyfile(os.path.join(G, x), os.path.join(esp, x))

gen = TypeTreeGenerator('2019.4.17f1'); gen.load_local_dll_folder(os.path.join(G, 'Managed'))
env = UnityPy.load(os.path.join(esp, ARQ)); env.typetree_generator = gen
objs = {o.path_id: o for o in env.objects}
fa = objs[FONTE].read_typetree()
tex = objs[TEX].read()
W, H = tex.m_Width, tex.m_Height
assert (W, H) == (256, 256) and fa['m_AtlasHeight'] == 256
atlas = np.array(tex.image.convert('RGBA'))[::-1, :, 3].astype(np.float32)   # linha 0 = base (coordenadas Unity)
glifos = {g['m_Index']: g for g in fa['m_GlyphTable']}
car = {chr(c['m_Unicode']): glifos[c['m_GlyphIndex']] for c in fa['m_CharacterTable']}

def bitmap(ch, espelha=False, escala=1.0):
    """Devolve (sdf com padding, x_esq, y_base) em unidades da fonte (1 px = 1 unidade a 22pt)."""
    g = car[ch]; r = g['m_GlyphRect']; m = g['m_Metrics']
    x0, y0 = r['m_X'] - PAD, r['m_Y'] - PAD
    a = np.zeros((r['m_Height'] + 2 * PAD, r['m_Width'] + 2 * PAD), np.float32)
    ys, xs = max(y0, 0), max(x0, 0)
    sub = atlas[ys:r['m_Y'] + r['m_Height'] + PAD, xs:r['m_X'] + r['m_Width'] + PAD]
    a[ys - y0:ys - y0 + sub.shape[0], xs - x0:xs - x0 + sub.shape[1]] = sub
    if ch == 'I':
        # o I desta fonte tem pingo: apaga tudo acima do vão entre o pingo e a haste
        col = a[:, a.shape[1] // 2]
        dentro = np.where(col > 127)[0]
        vaos = [k for k in range(dentro[0], dentro[-1]) if col[k] <= 127 and col[k - 1] > 127]
        if vaos:
            k0 = vaos[-1]; k1 = k0
            while k1 < len(col) and col[k1] <= 127: k1 += 1
            a[(k0 + k1) // 2:, :] = 0
    if espelha: a = a[:, ::-1]
    if escala != 1.0:
        h, w = a.shape
        im = Image.fromarray(a).resize((max(1, round(w * escala)), max(1, round(h * escala))), Image.BILINEAR)
        a = np.array(im, np.float32)
    left = m['m_HorizontalBearingX'] - PAD * escala
    bottom = m['m_HorizontalBearingY'] - r['m_Height'] - PAD * escala
    return a, left, bottom, r['m_Width'] * escala, r['m_Height'] * escala

# sinal: (caractere fonte, espelhar, escala, posição 'cima'/'baixo', ajuste x)
SINAIS = {
    'agudo': ('`', True, 1.35, 'cima', 0.5), 'grave': ('`', False, 1.35, 'cima', -0.5),
    'til': ('~', False, 0.8, 'cima', 0), 'circ': ('^', False, 0.85, 'cima', 0),
    'cedilha': (',', True, 1.0, 'baixo', 0),
}
NOVOS = {
    'Á': ('A', 'agudo'), 'À': ('A', 'grave'), 'Â': ('A', 'circ'), 'Ã': ('A', 'til'),
    'É': ('E', 'agudo'), 'Ê': ('E', 'circ'), 'Í': ('I', 'agudo'), 'Ó': ('O', 'agudo'),
    'Ô': ('O', 'circ'), 'Õ': ('O', 'til'), 'Ú': ('U', 'agudo'), 'Ç': ('C', 'cedilha'),
    'á': ('a', 'agudo'), 'à': ('a', 'grave'), 'â': ('a', 'circ'), 'ã': ('a', 'til'),
    'é': ('e', 'agudo'), 'ê': ('e', 'circ'), 'í': ('I', 'agudo'), 'ó': ('o', 'agudo'),
    'ô': ('o', 'circ'), 'õ': ('o', 'til'), 'ú': ('u', 'agudo'), 'ç': ('c', 'cedilha'),
}

def compoe(base, sinal):
    gb = car[base]['m_Metrics']
    pecas = [bitmap(base)]
    ch, esp_, esc, onde, dx = SINAIS[sinal]
    a, l, b, w, h = bitmap(ch, esp_, esc)
    topo_base = gb['m_HorizontalBearingY']; fundo_base = gb['m_HorizontalBearingY'] - gb['m_Height']
    cx = gb['m_HorizontalBearingX'] + gb['m_Width'] / 2 + dx
    nl = cx - w / 2 - PAD * esc
    nb = (topo_base + 1.0 - PAD * esc) if onde == 'cima' else (fundo_base - h + 2.0 - PAD * esc)
    pecas.append((a, nl, nb, w, h))
    x0 = min(int(np.floor(p[1])) for p in pecas); y0 = min(int(np.floor(p[2])) for p in pecas)
    x1 = max(int(np.ceil(p[1] + p[0].shape[1])) for p in pecas); y1 = max(int(np.ceil(p[2] + p[0].shape[0])) for p in pecas)
    can = np.zeros((y1 - y0, x1 - x0), np.float32)
    for a, l, b, _, _ in pecas:
        ox, oy = int(round(l - x0)), int(round(b - y0))
        hh, ww = a.shape
        hh = min(hh, can.shape[0] - oy); ww = min(ww, can.shape[1] - ox)
        can[oy:oy + hh, ox:ox + ww] = np.maximum(can[oy:oy + hh, ox:ox + ww], a[:hh, :ww])   # união de SDF = máximo
    met = {'m_Width': float(can.shape[1] - 2 * PAD), 'm_Height': float(can.shape[0] - 2 * PAD),
           'm_HorizontalBearingX': float(x0 + PAD), 'm_HorizontalBearingY': float(y1 - PAD),
           'm_HorizontalAdvance': gb['m_HorizontalAdvance']}
    return can, met

#   Modo preferido: copiar o glifo acentuado da "BaksoSapi Pro" (Font_Header, mesma família, 109pt),
#   que tem os acentos desenhados de verdade, e reduzi-lo gerando um SDF novo na escala da BaksoSapi.
from scipy import ndimage
FONTE_PRO, MAT_PRO = 208, 21
fpro = objs[FONTE_PRO].read_typetree()
tex_pro = objs[MAT_PRO].read_typetree()['m_SavedProperties']['m_TexEnvs']
tex_pro = [v['m_Texture']['m_PathID'] for k, v in tex_pro if k == '_MainTex'][0]
atlas_pro = np.array(objs[tex_pro].read().image.convert('RGBA'))[::-1, :, 3].astype(np.float32)
gp = {g['m_Index']: g for g in fpro['m_GlyphTable']}
car_pro = {chr(c['m_Unicode']): gp[c['m_GlyphIndex']] for c in fpro['m_CharacterTable']}
PAD_PRO = fpro['m_AtlasPadding']

def sdf_assinado(mask):
    dentro = ndimage.distance_transform_edt(mask); fora = ndimage.distance_transform_edt(~mask)
    return np.where(mask, dentro - 0.5, -(fora - 0.5))

# calibra a inclinação do SDF da BaksoSapi (valor por pixel de distância) usando o 'O'
a_o = bitmap('O')[0]; sd_o = sdf_assinado(a_o > 127.5)
sel = np.abs(sd_o) < 3
K = np.polyfit(sd_o[sel], a_o[sel] - 127.5, 1)[0]
ESC = car['O']['m_Metrics']['m_Height'] / car_pro['O']['m_Metrics']['m_Height']

def da_pro(ch, ESC=ESC):
    g = car_pro[ch]; r = g['m_GlyphRect']; m = g['m_Metrics']
    sub = atlas_pro[r['m_Y'] - PAD_PRO:r['m_Y'] + r['m_Height'] + PAD_PRO, r['m_X'] - PAD_PRO:r['m_X'] + r['m_Width'] + PAD_PRO]
    ext = int(PAD / ESC) + 4
    mask = np.pad(sub > 127.5, ext)
    sd = sdf_assinado(mask)
    esq_hi = m['m_HorizontalBearingX'] - PAD_PRO - ext          # unidades da Pro
    base_hi = m['m_HorizontalBearingY'] - r['m_Height'] - PAD_PRO - ext
    bx, topo = m['m_HorizontalBearingX'] * ESC, m['m_HorizontalBearingY'] * ESC
    rw, rh = int(np.ceil(m['m_Width'] * ESC)), int(np.ceil(m['m_Height'] * ESC))
    cl, cb = bx - PAD, topo - rh - PAD
    jj, ii = np.meshgrid(np.arange(rw + 2 * PAD), np.arange(rh + 2 * PAD))
    hx = ((cl + jj + 0.5) / ESC - esq_hi) - 0.5
    hy = ((cb + ii + 0.5) / ESC - base_hi) - 0.5
    d = ndimage.map_coordinates(sd, [hy, hx], order=1, cval=-1e3) * ESC
    can = np.clip(127.5 + K * d, 0, 255).astype(np.float32)
    met = {'m_Width': float(rw), 'm_Height': float(rh), 'm_HorizontalBearingX': float(bx),
           'm_HorizontalBearingY': float(topo), 'm_HorizontalAdvance': float(m['m_HorizontalAdvance'] * ESC)}
    return can, met

novo_atlas = np.zeros((512, 256), np.float32); novo_atlas[:256] = atlas
x = y = 0; alt_linha = 0; prox_idx = max(glifos) + 1
for ch, (base, sinal) in NOVOS.items():
    if ch.islower():   # nesta fonte as minúsculas são versões das maiúsculas: usa a maiúscula da Pro, no tamanho da minúscula
        can, met = da_pro(ch.upper(), ESC * car[base]['m_Metrics']['m_Height'] / car[base.upper()]['m_Metrics']['m_Height'])
    else:
        can, met = da_pro(ch) if ch in car_pro else compoe(base, sinal)
        if ch not in car_pro: print('  (composto)', ch)
    h, w = can.shape
    if x + w > 256: x = 0; y += alt_linha; alt_linha = 0
    assert 256 + y + h <= 512
    novo_atlas[256 + y:256 + y + h, x:x + w] = can
    rect = {'m_X': x + PAD, 'm_Y': 256 + y + PAD, 'm_Width': w - 2 * PAD, 'm_Height': h - 2 * PAD}
    fa['m_GlyphTable'].append({'m_Index': prox_idx, 'm_Metrics': met, 'm_GlyphRect': rect, 'm_Scale': 1.0, 'm_AtlasIndex': 0})
    fa['m_CharacterTable'].append({'m_ElementType': 1, 'm_Unicode': ord(ch), 'm_GlyphIndex': prox_idx, 'm_Scale': 1.0})
    fa['m_UsedGlyphRects'].append({'m_X': x, 'm_Y': 256 + y, 'm_Width': w, 'm_Height': h})
    prox_idx += 1; x += w; alt_linha = max(alt_linha, h)
fa['m_AtlasHeight'] = 512
fa['m_CreationSettings']['atlasHeight'] = 512
objs[FONTE].save_typetree(fa)
# material(is) que usam este atlas
for o in env.objects:
    if o.type.name != 'Material': continue
    m = o.read_typetree()
    if any(k == '_MainTex' and v['m_Texture']['m_FileID'] == 0 and v['m_Texture']['m_PathID'] == TEX for k, v in m['m_SavedProperties']['m_TexEnvs']):
        m['m_SavedProperties']['m_Floats'] = [[k, 512.0 if k == '_TextureHeight' else v] for k, v in m['m_SavedProperties']['m_Floats']]
        o.save_typetree(m); print('material ajustado:', m['m_Name'])
# textura: Alpha8, 1 mip, dados no próprio arquivo
tt = objs[TEX].read_typetree()
assert tt['m_TextureFormat'] == 1 and tt['m_MipCount'] == 1 and not tt['m_StreamData']['path']
dados = np.clip(np.round(novo_atlas), 0, 255).astype(np.uint8)
tt['m_Height'] = 512; tt['m_CompleteImageSize'] = dados.size; tt['image data'] = dados.tobytes()
objs[TEX].save_typetree(tt)
os.makedirs(OUT, exist_ok=True)
open(os.path.join(OUT, ARQ), 'wb').write(list(env.files.values())[0].save())
Image.fromarray(dados[::-1]).resize((512, 1024), Image.NEAREST).save(os.path.join(OUT, 'fonte_preview.png'))
Image.fromarray(np.where(dados[::-1][170:260] > 127, 255, 0).astype(np.uint8)).resize((1024, 360), Image.NEAREST).save(os.path.join(OUT, 'fonte_preview_novos.png'))
print('glifos novos:', len(NOVOS), 'K=%.2f ESC=%.4f' % (K, ESC))
if '--instalar' in sys.argv:
    shutil.copyfile(os.path.join(OUT, ARQ), os.path.join(G, ARQ)); print('instalado no jogo')
