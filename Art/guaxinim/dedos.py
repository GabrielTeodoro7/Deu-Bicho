"""Da osso aos cinco dedos das duas maos dos quatro guaxinins, sem mexer em um vertice da malha.  python3 dedos.py pasta_dos_glb
Roda depois de bichos.py, em cima dos GLB prontos. Rodar de novo nao muda nada. Os ossos novos entram no fim: dedo0..3 (do indicador ao mindinho) e polegar, cada um com 1 e 2.
As quatro maos sao a mesma malha: o Guaxinim diz que vertice e de que dedo, e cada um poe a junta no meio da sua propria carne."""
import json, os, struct, sys
import numpy as np
from passo import modelo, NOMES
sm = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
def divide(X):                                      # X em volta do punho esquerdo do Guaxinim, em cm; devolve quanto cada vertice e de cada um dos dez ossos
    W = np.zeros((len(X), 10)); x, y, z = X.T
    ponta = X[(x < -.6) & (z < -3)].mean(0)+[-.2, 0, -.9]; base = np.array([1.1, ponta[1]-.2, -2.3]); e = ponta-base; L = np.linalg.norm(e); e /= L
    t = (X-base)@e; r = np.linalg.norm(X-base-t[:, None]*e, axis=1); pol = sm(-.2, 1.3, t)*sm(2.1, 1.3, r)*(x < 1.2)
    zs = np.arange(-13, -4); lo = np.array([x[(abs(z-q) < .9) & (pol < .1)].min() for q in zs]); hi = np.array([x[(abs(z-q) < .9) & (pol < .1)].max() for q in zs]); u = (x-np.interp(z, zs, lo))/(np.interp(z, zs, hi)-np.interp(z, zs, lo))*4-.5
    a, b = sm(-4.7, -6.3, z)*(1-pol), sm(-7.7, -9.2, z)
    for i in range(4): k = np.clip(1-abs(np.clip(u, 0, 3)-i), 0, 1); k = k*k*(3-2*k); W[:, 2*i] = a*k*(1-b); W[:, 2*i+1] = a*k*b
    m = sm(L*.45, L*.75, t); W[:, 8] = pol*(1-m); W[:, 9] = pol*m; return W
OSSOS = ['dedo%d%%s%d' % (i, j) for i in range(4) for j in (1, 2)]+['polegar%s1', 'polegar%s2']
def mao(M, n): V, J, W, nm, B = M[0], M[3], M[4], M[6], M[7]; m = (W*(J == nm.index('mao'+n))).sum(1); return np.where(m > .5)[0], m
def poe(arq, G):
    d = open(arq, 'rb').read(); l = struct.unpack('<I', d[12:16])[0]; j = json.loads(d[20:20+l]); b = bytearray(d[28+l:]); M = modelo(arq); V, J, W, nm, B = M[0], M[3].copy(), M[4].astype(float), M[6], M[7]
    if 'dedo0E1' in nm: print(arq, 'ja tem dedos'); return
    nd = j['nodes']; sk = j['skins'][0]; novos = []
    for s, n in ((1, 'E'), (-1, 'D')):
        k, m = mao(M, n); assert len(k) == len(G[n]), (arq, n, len(k), len(G[n])); pai = nm.index('mao'+n); pun = B['mao'+n][1]; T = G[n]; X = V[k]; piv = []
        def corte(i, z0): q = T[:, 2*i:2*i+2].sum(1)*np.exp(-((X[:, 2]-pun[2]-z0)/.5)**2); return (X*q[:, None]).sum(0)/q.sum()
        for i in range(4): piv += [corte(i, -5.5), corte(i, -8.4)]
        for i in (8, 9): q = T[:, i]*(np.minimum(T[:, 8:].sum(1), 1-T[:, 8:].sum(1))+.02 if i == 8 else np.minimum(T[:, 8], T[:, 9])+.01); piv.append((X*q[:, None]).sum(0)/q.sum())
        for i, nome in enumerate(OSSOS):
            pp = piv[i-1] if i % 2 else pun; novos.append((nome % n, piv[i])); nd.append(dict(name=nome % n, translation=((piv[i]-pp)[[0, 2, 1]]/100).tolist())); e = len(nd)-1; sk['joints'].append(e); nd[e-1 if i % 2 else sk['joints'][pai]].setdefault('children', []).append(e)
        for v, t in zip(k, T):
            if t.sum() < 1e-3: continue
            q = {}
            for a, w in zip(J[v], W[v]): q[int(a)] = q.get(int(a), 0)+w
            w0 = q[pai]; q[pai] = w0*(1-t.sum())
            for i in range(10): q[len(nm)+(0 if n == 'E' else 10)+i] = w0*t[i]
            o = sorted(q.items(), key=lambda c: -c[1])[:4]; o += [(0, 0)]*(4-len(o)); f = sum(w for _, w in o); J[v] = [a for a, _ in o]; W[v] = [w/f for _, w in o]
    def cola(a):
        while len(b) % 4: b.append(0)
        j['bufferViews'].append(dict(buffer=0, byteOffset=len(b), byteLength=a.nbytes)); b.extend(a.tobytes()); return len(j['bufferViews'])-1
    i0 = 0
    for p in j['meshes'][0]['primitives']:
        a = p['attributes']; c = j['accessors'][a['POSITION']]['count']
        for q, dado in (('JOINTS_0', J), ('WEIGHTS_0', W)):
            ac = j['accessors'][a[q]]; t = {5126: '<f4', 5123: '<u2', 5121: 'u1'}[ac['componentType']]; bv = j['bufferViews'][ac['bufferView']]; o = bv.get('byteOffset', 0)+ac.get('byteOffset', 0); r = dado[i0:i0+c]
            r = (r*{'<u2': 65535, 'u1': 255}[t]).round() if ac.get('normalized') else r; r = r.astype(t); b[o:o+r.nbytes] = r.tobytes()
        i0 += c
    ac = j['accessors'][sk['inverseBindMatrices']]; bv = j['bufferViews'][ac['bufferView']]; o = bv.get('byteOffset', 0)+ac.get('byteOffset', 0); ib = np.frombuffer(bytes(b), '<f4', ac['count']*16, o).reshape(-1, 4, 4); nv = np.tile(np.eye(4, dtype='<f4'), (20, 1, 1)); nv[:, 3, :3] = -np.stack([q for _, q in novos])[:, [0, 2, 1]]/100
    j['accessors'].append(dict(bufferView=cola(np.concatenate([ib, nv]).astype('<f4')), componentType=5126, count=ac['count']+20, type='MAT4')); sk['inverseBindMatrices'] = len(j['accessors'])-1
    while len(b) % 4: b.append(0)
    j['buffers'][0]['byteLength'] = len(b); t = json.dumps(j).encode(); t += b' '*(-len(t) % 4)
    open(arq, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28+len(t)+len(b))+struct.pack('<II', len(t), 0x4E4F534A)+t+struct.pack('<II', len(b), 0x004E4942)+bytes(b)); print(arq, 'ossos', len(sk['joints']))
if __name__ == '__main__':
    for serie in (NOMES, ['Pata'+n for n in NOMES]):    # os corpos, e os bracos que cada um ve em primeira pessoa
        P = [q for q in (os.path.join(sys.argv[1], n+'.glb') for n in serie) if os.path.exists(q)]
        if not P: continue
        M = modelo(P[0]); G = {}
        if 'dedo0E1' in M[6]: print(P[0], 'ja tem dedos'); continue
        for s, n in ((1, 'E'), (-1, 'D')): k, _ = mao(M, n); G[n] = divide((M[0][k]-M[7]['mao'+n][1])*[s, 1, 1])
        for p in P: poe(p, G)
