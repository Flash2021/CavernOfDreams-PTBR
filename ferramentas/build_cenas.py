"""Traduz textos fixos (m_text de TextMeshPro) em level0/level1 a partir de traducao/pt/_cenas.tsv.
Lê os originais de backup/ e grava em build/. Uso: build_cenas.py [--instalar]"""
import sys, os, re, struct, shutil, UnityPy
sys.stdout.reconfigure(encoding='utf-8')
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = os.path.join(P, 'backup'); OUT = os.path.join(P, 'build')
G = r'C:\Program Files (x86)\Steam\steamapps\common\Cavern of Dreams\Cavern of Dreams_Data'

def unesc(s): return re.sub(r'\\(.)', lambda m: {'n': '\n', 't': '\t', 'r': '\r', '\\': '\\'}[m.group(1)], s)
mapa = {}
for ln in open(os.path.join(P, 'traducao', 'pt', '_cenas.tsv'), encoding='utf-8-sig'):
    ln = ln.rstrip('\n')
    if ln:
        en, pt = ln.split('\t'); mapa[unesc(en)] = unesc(pt)

def campo(s):
    e = s.encode('utf-8'); return struct.pack('<i', len(e)) + e + b'\0' * ((4 - len(e) % 4) % 4)

from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator
gen = TypeTreeGenerator('2019.4.17f1'); gen.load_local_dll_folder(os.path.join(G, 'Managed'))
usados = set()
for fn in ('level0', 'level1'):
    orig = os.path.join(B, fn)
    if not os.path.exists(orig): shutil.copyfile(os.path.join(G, fn), orig)
    # carrega a cópia original dentro de uma pasta-espelho com os demais arquivos do jogo,
    # para que as referências externas (scripts) resolvam
    esp = os.path.join(P, 'build', '_espelho'); os.makedirs(esp, exist_ok=True)
    for x in ('globalgamemanagers', 'globalgamemanagers.assets', 'resources.assets', 'sharedassets0.assets', 'sharedassets1.assets'):
        if not os.path.exists(os.path.join(esp, x)): shutil.copyfile(os.path.join(G, x), os.path.join(esp, x))
    shutil.copyfile(orig, os.path.join(esp, fn))
    env = UnityPy.load(os.path.join(esp, fn)); env.typetree_generator = gen
    n = 0
    for o in env.objects:
        if o.type.name != 'MonoBehaviour': continue
        try: t = o.read_typetree()
        except Exception: continue
        en = t.get('m_text')
        if en not in mapa: continue   # só componentes de texto (TextMeshPro) com texto conhecido
        raw = o.get_raw_data(); c = campo(en)
        ks = [k for k in range(0, len(raw) - len(c) + 1, 4) if raw[k:k + len(c)] == c]
        assert len(ks) == 1, (fn, o.path_id, en, ks)
        k = ks[0]
        o.set_raw_data(raw[:k] + campo(mapa[en]) + raw[k + len(c):]); usados.add(en); n += 1
    dados = list(env.files.values())[0].save()
    open(os.path.join(OUT, fn), 'wb').write(dados)
    print(f'{fn}: {n} textos trocados')
falta = [e for e in mapa if e not in usados]
if falta: print('NÃO encontrados:', falta)
if '--instalar' in sys.argv:
    for fn in ('level0', 'level1'): shutil.copyfile(os.path.join(OUT, fn), os.path.join(G, fn))
    print('instalado no jogo')
