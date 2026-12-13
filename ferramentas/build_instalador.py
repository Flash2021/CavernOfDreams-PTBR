"""Copia os arquivos traduzidos de build/ para instalador/arquivos/ e gera instalador/hashes.iss
(SHA-1 dos originais em backup/ e dos traduzidos). Rodar depois de build.py e build_cenas.py."""
import os, hashlib, shutil
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B, OUT = os.path.join(P, 'backup'), os.path.join(P, 'build')
I = os.path.join(P, 'instalador'); A = os.path.join(I, 'arquivos'); os.makedirs(A, exist_ok=True)
# (nome no pacote, nome em build/backup, caminho relativo no jogo)
ARQ = [
    ('tabela_en.bundle', 'localization-string-tables-english(en)_assets_all.bundle',
     r'Cavern of Dreams_Data\StreamingAssets\aa\StandaloneWindows64\localization-string-tables-english(en)_assets_all.bundle'),
    ('catalog.json', 'catalog.json', r'Cavern of Dreams_Data\StreamingAssets\aa\catalog.json'),
    ('level0', 'level0', r'Cavern of Dreams_Data\level0'),
    ('level1', 'level1', r'Cavern of Dreams_Data\level1'),
    ('sharedassets0.assets', 'sharedassets0.assets', r'Cavern of Dreams_Data\sharedassets0.assets'),
]
sha = lambda p: hashlib.sha1(open(p, 'rb').read()).hexdigest()
linhas = []
for k, (pac, nome, rel) in enumerate(ARQ):
    shutil.copyfile(os.path.join(OUT, nome), os.path.join(A, pac))
    o, t = sha(os.path.join(B, nome)), sha(os.path.join(OUT, nome))
    assert o != t
    linhas += [f"  Pacote[{k}] := '{pac}';", f"  Rel[{k}] := '{rel}';", f"  HOrig[{k}] := '{o}';", f"  HTrad[{k}] := '{t}';"]
open(os.path.join(I, 'hashes.iss'), 'w', encoding='utf-8-sig').write(
    '// gerado por ferramentas\\build_instalador.py\n'
    f'procedure CarregaTabela;\nbegin\n' + '\n'.join(linhas) + '\nend;\n')
print('ok:', len(ARQ), 'arquivos')
