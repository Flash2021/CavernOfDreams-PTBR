"""Biblioteca: lê/grava StringTables (Unity Localization, Unity 2019.4) e ajusta o CRC no catalog.json."""
import struct, base64, json, re

class R:
    def __init__(s, b): s.b, s.p = b, 0
    def i32(s): v = struct.unpack_from('<i', s.b, s.p)[0]; s.p += 4; return v
    def i64(s): v = struct.unpack_from('<q', s.b, s.p)[0]; s.p += 8; return v
    def u8(s): v = s.b[s.p]; s.p += 1; return v
    def align(s): s.p = (s.p + 3) & ~3
    def str(s):
        n = s.i32(); v = s.b[s.p:s.p + n].decode('utf-8'); s.p += n; s.align(); return v
    def pptr(s): return (s.i32(), s.i64())

def parse(b):
    r = R(b)
    r.pptr(); r.u8(); r.align(); r.pptr()
    name = r.str(); code = r.str(); r.pptr()
    nmeta = r.i32(); [r.i32() for _ in range(nmeta)]
    head_end = r.p
    n = r.i32(); rows = []
    for _ in range(n):
        i = r.i64(); t = r.str(); k = r.i32(); m = [r.i32() for _ in range(k)]
        rows.append({'id': i, 'text': t, 'meta': m})
    return {'name': name, 'code': code, 'rows': rows, 'head': b[:head_end], 'tail': b[r.p:]}

def build(t):
    o = bytearray(t['head']); o += struct.pack('<i', len(t['rows']))
    for row in t['rows']:
        s = row['text'].encode('utf-8')
        o += struct.pack('<qi', row['id'], len(s)) + s
        o += b'\0' * ((4 - len(o) % 4) % 4)
        o += struct.pack('<i', len(row['meta'])) + b''.join(struct.pack('<i', x) for x in row['meta'])
    return bytes(o + t['tail'])

def shared_keys(b):
    """SharedTableData: devolve {id: chave}. Procura pares (i64 id, string chave) por varredura."""
    out = {}
    p = 0
    while p + 12 < len(b):
        i = struct.unpack_from('<q', b, p)[0]; n = struct.unpack_from('<i', b, p + 8)[0]
        if 0 < i and 0 < n < 200 and p + 12 + n <= len(b):
            s = b[p + 12:p + 12 + n]
            if re.fullmatch(rb'[\x20-\x7e]+', s):
                out[i] = s.decode(); p += 12 + n; p = (p + 3) & ~3; continue
        p += 4
    return out

def _campo(d, nome, a, b):
    pat = f'"{nome}":'.encode('utf-16le')
    m = re.compile(re.escape(pat)).search(d, a, b)
    p = q = m.end()
    while d[q:q + 2] not in (b',\x00', b'}\x00'): q += 2
    return p, q, d[p:q].decode('utf-16le')

def bundles_info(catalog_text):
    """Lista (pos_ini, pos_fim) de cada AssetBundleRequestOptions no m_ExtraDataString, com CRC e tamanho."""
    c = json.loads(catalog_text)
    d = bytearray(base64.b64decode(c['m_ExtraDataString']))
    ini = [m.start() for m in re.finditer(re.escape('{"m_Hash"'.encode('utf-16le')), d)]
    out = []
    for k, a in enumerate(ini):
        b = ini[k + 1] if k + 1 < len(ini) else len(d)
        out.append({'a': a, 'b': b, 'crc': _campo(d, 'm_Crc', a, b)[2].strip(),
                    'size': int(_campo(d, 'm_BundleSize', a, b)[2])})
    return c, d, out

def zera_crc(catalog_text, tamanho_original):
    """Troca por 0 (mesmo tamanho, com espaços) o m_Crc do bundle cujo m_BundleSize é tamanho_original."""
    c, d, info = bundles_info(catalog_text)
    alvo = [x for x in info if x['size'] == tamanho_original]
    assert len(alvo) == 1, ('bundle não identificado no catálogo', tamanho_original, info)
    x = alvo[0]
    p, q, old = _campo(d, 'm_Crc', x['a'], x['b'])
    d[p:q] = ('0'.ljust(len(old))).encode('utf-16le')
    c_txt = catalog_text.replace(c['m_ExtraDataString'], base64.b64encode(bytes(d)).decode())
    return c_txt, old.strip()
