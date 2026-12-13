"""Extrai as tabelas em inglês para traducao/en/<Tabela>.tsv (id, chave, texto; quebra de linha = \\n)."""
import sys, os, UnityPy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cod_lib as L
sys.stdout.reconfigure(encoding='utf-8')
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = os.path.join(P, 'backup')
G = r'C:\Program Files (x86)\Steam\steamapps\common\Cavern of Dreams\Cavern of Dreams_Data\StreamingAssets\aa\StandaloneWindows64'

def esc(s): return s.replace('\\', '\\\\').replace('\t', '\\t').replace('\r', '\\r').replace('\n', '\\n')

chaves = {}
for o in UnityPy.load(os.path.join(G, 'localization-assets-shared_assets_all.bundle')).objects:
    if o.type.name == 'MonoBehaviour':
        chaves.update(L.shared_keys(o.get_raw_data()))
out = os.path.join(P, 'traducao', 'en'); os.makedirs(out, exist_ok=True)
tot = 0
for o in UnityPy.load(os.path.join(B, 'localization-string-tables-english(en)_assets_all.bundle')).objects:
    if o.type.name != 'MonoBehaviour': continue
    t = L.parse(o.get_raw_data())
    with open(os.path.join(out, t['name'] + '.tsv'), 'w', encoding='utf-8', newline='\n') as f:
        for r in t['rows']:
            f.write(f"{r['id']}\t{chaves.get(r['id'], '?')}\t{esc(r['text'])}\n"); tot += 1
    print(t['name'], len(t['rows']), sum(1 for r in t['rows'] if r['id'] not in chaves), 'sem chave')
print('total', tot)
