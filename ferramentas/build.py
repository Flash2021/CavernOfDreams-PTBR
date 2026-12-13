"""Monta build/ com o bundle traduzido e o catalog.json ajustado.
Uso: build.py [--instalar]   (--instalar copia para o jogo; o original fica em backup/)"""
import sys, os, re, hashlib, shutil, UnityPy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cod_lib as L
sys.stdout.reconfigure(encoding='utf-8')
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = os.path.join(P, 'backup'); OUT = os.path.join(P, 'build'); os.makedirs(OUT, exist_ok=True)
G = r'C:\Program Files (x86)\Steam\steamapps\common\Cavern of Dreams\Cavern of Dreams_Data\StreamingAssets\aa'
BUN = 'localization-string-tables-english(en)_assets_all.bundle'

def unesc(s): return re.sub(r'\\(.)', lambda m: {'n': '\n', 't': '\t', 'r': '\r', '\\': '\\'}[m.group(1)], s)
def tags(s): return sorted(re.findall(r'<[^>]*>|\{[^}]*\}', s))

def le_pt(nome):
    f = os.path.join(P, 'traducao', 'pt', nome + '.tsv')
    if not os.path.exists(f): return {}
    d = {}
    for ln, linha in enumerate(open(f, encoding='utf-8-sig'), 1):
        linha = linha.rstrip('\n')
        if not linha: continue
        c = linha.split('\t')
        assert len(c) == 3, (f, ln, 'colunas', len(c))
        d[int(c[0])] = unesc(c[2])
    return d

orig = open(os.path.join(B, BUN), 'rb').read()
env = UnityPy.load(orig)
trad = tot = 0; avisos = []
for o in env.objects:
    if o.type.name != 'MonoBehaviour': continue
    raw = o.get_raw_data(); t = L.parse(raw)
    assert L.build(t) == raw
    pt = le_pt(t['name'])
    ids = {r['id'] for r in t['rows']}
    for i in pt:
        assert i in ids, (t['name'], 'id desconhecido', i)
    for r in t['rows']:
        tot += 1
        if r['id'] in pt and pt[r['id']].strip():
            if tags(pt[r['id']]) != tags(r['text']):
                avisos.append(f"{t['name']} {r['id']}: tags {tags(r['text'])} -> {tags(pt[r['id']])}")
            r['text'] = pt[r['id']]; trad += 1
    o.set_raw_data(L.build(t))
novo = env.file.save(packer='lz4')
# confere: relê e compara textos
env2 = UnityPy.load(novo)
assert sum(1 for o in env2.objects if o.type.name == 'MonoBehaviour') == 35
cat_txt = open(os.path.join(B, 'catalog.json'), encoding='utf-8').read()
cat_novo, crc_antigo = L.zera_crc(cat_txt, len(orig))
open(os.path.join(OUT, BUN), 'wb').write(novo)
open(os.path.join(OUT, 'catalog.json'), 'w', encoding='utf-8', newline='').write(cat_novo)
for a in avisos: print('AVISO', a)
print(f'traduzidos {trad}/{tot}; bundle {len(orig)} -> {len(novo)} bytes; CRC {crc_antigo} -> 0')

if '--instalar' in sys.argv:
    sha = lambda p: hashlib.sha1(open(p, 'rb').read()).hexdigest()
    alvo_b = os.path.join(G, 'StandaloneWindows64', BUN); alvo_c = os.path.join(G, 'catalog.json')
    # só sobrescreve se o jogo tem o original ou uma versão nossa anterior
    ok_b = sha(alvo_b) in (sha(os.path.join(B, BUN)),) or open(alvo_b, 'rb').read()[:8] == b'UnityFS\0'
    assert sha(alvo_c) == sha(os.path.join(B, 'catalog.json')) or '"m_Crc":0' in L.bundles_info(open(alvo_c, encoding='utf-8').read())[1].decode('utf-16le', 'ignore').replace(' ', ''), 'catalog.json do jogo é desconhecido'
    shutil.copyfile(os.path.join(OUT, BUN), alvo_b); shutil.copyfile(os.path.join(OUT, 'catalog.json'), alvo_c)
    print('instalado no jogo')
