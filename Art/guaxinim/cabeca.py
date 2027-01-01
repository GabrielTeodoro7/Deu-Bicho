#!/usr/bin/env python3
"""Aumenta a cabeca de um modelo pronto, malha e fios juntos, em volta do osso cabeca.   python3 Art/guaxinim/cabeca.py <pasta Modelos> Nome=1.10 ...
Fica gravado no proprio GLB: rodar de novo nao aumenta outra vez."""
import json, pathlib, struct, sys
import numpy as np
def aumenta(pasta, nome, k):
    p = pasta/(nome+'.glb'); b = p.read_bytes(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20+n]); B = bytearray(b[28+n:]); feito = j['asset'].setdefault('extras', {})
    if 'cabeca' in feito: print(nome, 'ja estava em', feito['cabeca']); return
    def acc(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; assert 'byteStride' not in v; t = {5126: 'f4', 5123: 'u2', 5125: 'u4', 5121: 'u1'}[a['componentType']]; q = {'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]
        return np.frombuffer(B, '<'+t, a['count']*q, v.get('byteOffset', 0)+a.get('byteOffset', 0)).reshape(-1, q)
    s = j['skins'][0]; ossos = s['joints']; nomes = [j['nodes'][x]['name'] for x in ossos]; c = ossos[nomes.index('cabeca')]; sub, fila = set(), [c]
    while fila: x = fila.pop(); sub.add(x); fila += j['nodes'][x].get('children', [])
    ib = acc(s['inverseBindMatrices']); M = ib.reshape(-1, 4, 4).transpose(0, 2, 1).astype(float); W = np.linalg.inv(M); h = W[nomes.index('cabeca')][:3, 3].copy()
    for i, x in enumerate(ossos):
        if x in sub and x != c: W[i][:3, 3] = h+k*(W[i][:3, 3]-h); M[i] = np.linalg.inv(W[i]); j['nodes'][x]['translation'] = [k*t for t in j['nodes'][x].get('translation', [0, 0, 0])]
    ib[:] = M.transpose(0, 2, 1).reshape(-1, 16); dentro = np.array([x in sub for x in ossos]); vistos = {}; pele, peso = [], []
    for m in j['meshes']:
        for q in m['primitives']:
            a = q['attributes']; i = a['POSITION']
            if 'JOINTS_0' not in a or i in vistos: continue
            vistos[i] = 1; V = acc(i); w = acc(a['WEIGHTS_0']).astype(float); w = (w*dentro[acc(a['JOINTS_0'])]).sum(1)/w.sum(1); pele.append(V.copy()); peso.append(w)
            V[:] = V+(w*(k-1))[:, None]*(V-h); A = j['accessors'][i]; A['min'], A['max'] = V.min(0).tolist(), V.max(0).tolist()
    for a in j.get('animations', []):               # o rosto anda junto quando o clipe toca neste corpo
        for q in a['channels']:
            x = q['target']['node']; o = a['samplers'][q['sampler']]['output']
            if q['target']['path'] == 'translation' and x in sub and x != c and (a['name'], x, o) not in vistos: vistos[(a['name'], x, o)] = 1; acc(o)[:] *= k
    from scipy.spatial import cKDTree
    f = pasta/(nome+'.pelo'); r = bytearray(f.read_bytes()); fios, pontos = struct.unpack('<ii', r[8:16]); cont = np.frombuffer(r, '<i4', fios, 16); P = np.frombuffer(r, '<f4', pontos*4, 16+4*fios).reshape(-1, 4); ini = np.r_[0, np.cumsum(cont)[:-1]]
    g = lambda v: v[:, [0, 2, 1]]*100; d, viz = cKDTree(g(np.vstack(pele))).query(P[ini, :3]); w = np.repeat(np.hstack(peso)[viz], cont)*(k-1); P[:, :3] += w[:, None]*(P[:, :3]-h[[0, 2, 1]]*100); P[:, 3] *= 1+w; assert np.percentile(d, 99) < 2, d.max()
    feito['cabeca'] = k; t = json.dumps(j, separators=(',', ':')).encode(); t += b' '*(-len(t) % 4)
    p.write_bytes(b[:8]+struct.pack('<I', 28+len(t)+len(B))+struct.pack('<I', len(t))+b'JSON'+t+struct.pack('<I', len(B))+b'BIN\0'+B); f.write_bytes(r); print(nome, 'cabeca x', k, 'fios', fios, 'na cabeca', int((w[ini] > .5*(k-1)).sum()))
if __name__ == '__main__':
    for x in sys.argv[2:]: nome, k = x.split('='); aumenta(pathlib.Path(sys.argv[1]), nome, float(k))
