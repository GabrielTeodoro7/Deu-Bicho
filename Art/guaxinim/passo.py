"""Desenha Rules/Gait.h nos modelos de verdade, sem a engine.  python3 passo.py pasta_dos_glb saida.(png|mp4) cena[,cena] [herois 0123] [frente|lado|tras|quina]
Cenas: andar correr furtivo parado tudo medo cansado curva lado girar tropeco mancar lanterna escada"""
import json, os, struct, subprocess, sys
import cv2, numpy as np
from numba import njit
RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
NOMES = ('Guaxinim', 'Chonky', 'Sneaky', 'Sparky'); TALL = (.94, .74, .86, .62)
def modelo(arq):                                    # em cm: x esquerda dele, y frente, z cima, como na engine
    d = open(arq, 'rb').read(); l = struct.unpack('<I', d[12:16])[0]; j = json.loads(d[20:20+l]); b = d[28+l:]
    def ac(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = {5126: 'f4', 5123: 'u2', 5121: 'u1', 5125: 'u4'}[a['componentType']]; n = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
        o = v.get('byteOffset', 0)+a.get('byteOffset', 0); r = np.frombuffer(b, t, a['count']*n, o).reshape(-1, n); return r/{'u1': 255., 'u2': 65535.}[t] if a.get('normalized') else r
    V, N, C, J, W, F = [], [], [], [], [], []; k = 0
    for p in j['meshes'][0]['primitives']:
        a = p['attributes']; v = ac(a['POSITION']); V.append(v); N.append(ac(a['NORMAL'])); C.append(ac(a['COLOR_0'])[:, :3]); J.append(ac(a['JOINTS_0'])); W.append(ac(a['WEIGHTS_0'])); F.append(ac(p['indices']).reshape(-1, 3).astype(int)+k); k += len(v)
    nd = j['nodes']; pai = {c: i for i, x in enumerate(nd) for c in x.get('children', [])}; js = j['skins'][0]['joints']; nome = [nd[i]['name'] for i in js]
    def pos(i):
        t = np.zeros(3)
        while i is not None: t += nd[i].get('translation', (0, 0, 0)); i = pai.get(i)
        return t[[0, 2, 1]]*100
    B = {nd[i]['name']: (nd[pai[i]]['name'] if pai.get(i) in js else None, pos(i)) for i in js}
    return np.concatenate(V)[:, [0, 2, 1]]*100, np.concatenate(N)[:, [0, 2, 1]], np.concatenate(C), np.concatenate(J).astype(int), np.concatenate(W), np.concatenate(F), nome, B
def rot(e, g):
    a = np.radians(g); c, s = np.cos(a), np.sin(a); i, k = {'x': (1, 2), 'y': (2, 0), 'z': (0, 1)}[e]; R = np.eye(3); R[i, i] = R[k, k] = c; R[k, i] = s; R[i, k] = -s; return R
def zyx(q): return rot('z', q[0])@rot('y', q[1])@rot('x', q[2])
def entre(a, b):
    a, b = a/np.linalg.norm(a), b/np.linalg.norm(b); v = np.cross(a, b); c = a@b; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3)+K+K@K/(1+c)
def pose(l, B):                                    # a mesma conta de FMartAnimProxy::Walk
    G = {}; P = {}
    def poe(n, R, t=0):
        p, piv = B[n]; Rp, tp = (G[p], P[p]) if p else (np.eye(3), np.zeros(3)); pv = piv-(B[p][1] if p else 0); P[n] = tp+Rp@pv+t; G[n] = Rp@R
    poe('raiz', np.eye(3)); poe('quadril', zyx(l[18:21]), l[15:18]); poe('coluna', zyx(l[21:24])); poe('peito', zyx(l[24:27])); poe('cabeca', zyx(l[27:30]))
    for s, n in enumerate('ED'):
        g = 1-2*s; a = l[30+4*s:34+4*s]; poe('braco'+n, rot('x', a[0])@rot('y', -g*a[1])); P['braco'+n] = P['braco'+n]+np.array([0, 0, l[38]]); poe('antebraco'+n, rot('z', g*a[3])@rot('x', a[2])); poe('mao'+n, np.eye(3))
        if l[41]:                                   # patas nos degraus
            o, m = P['braco'+n], np.array(l[42+3*s:45+3*s]); u, v = (np.linalg.norm(B[c+n][1]-B[d+n][1]) for c, d in (('braco', 'antebraco'), ('antebraco', 'mao'))); d = m-o; r_ = np.clip(np.linalg.norm(d), abs(u-v)+.5, (u+v)*.998); e = d/np.linalg.norm(d); m = o+e*r_; al = (u*u-v*v+r_*r_)/(2*r_); pt = np.array([14.*g, 2, -16]); q = pt-e*(pt@e); c = o+e*al+q/np.linalg.norm(q)*np.sqrt(max(0, u*u-al*al))
            for k, a_, b_, x in (('braco', 'braco', 'antebraco', c-o), ('antebraco', 'antebraco', 'mao', m-c)): f = P[b_+n]-P[a_+n]; G[k+n] = entre(f, x)@G[k+n]
            P['antebraco'+n] = c; P['mao'+n] = m; f = G['mao'+n]@(B['mao'+n][1]-B['antebraco'+n][1]); G['mao'+n] = entre(f, np.array([0, 1., 1.]))@G['mao'+n]
        an = l[5+5*s:10+5*s]; h = P['quadril']+G['quadril']@(B['coxa'+n][1]-B['quadril'][1]); u, v = (np.linalg.norm(B[c+n][1]-B[d+n][1]) for c, d in (('coxa', 'canela'), ('canela', 'pe'))); alvo = np.array(an[:3]); d = alvo-h; r = np.clip(np.linalg.norm(d), abs(u-v)+.5, (u+v)*.998); e = d/np.linalg.norm(d); alvo = h+e*r
        al = (u*u-v*v+r*r)/(2*r); pt = rot('z', an[4])@np.array([l[48]*g, 1, 0]); q = pt-e*(pt@e); jo = h+e*al+q/np.linalg.norm(q)*np.sqrt(max(0, u*u-al*al))
        b0, b1, b2 = (B[c+n][1] for c in ('coxa', 'canela', 'pe')); Gq = G['quadril']
        G['coxa'+n] = entre(Gq@(b1-b0), jo-h)@Gq; P['coxa'+n] = h; G['canela'+n] = entre(G['coxa'+n]@(b2-b1), alvo-jo)@G['coxa'+n]; P['canela'+n] = jo; G['pe'+n] = rot('z', an[4])@rot('x', -an[3]); P['pe'+n] = alvo
    for i in range(4): poe('rabo%d' % (i+1), rot('z', l[39]*(.5+.35*i))@rot('x', l[40]*.4))
    if 'dedo0E1' in B: dedos(B, G, P, poe, pose.lanterna, pose.aperto)
    for n in B:
        if n not in G: poe(n, np.eye(3))
    return G, P
pose.lanterna = False; pose.aperto = .35
def eixo(a, g): a = a/np.linalg.norm(a); t = np.radians(g); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def punho(B):                                       # UMartAnim::Fist e UMartAnim::Held
    h, i, m = (B[n][1] for n in ('maoD', 'dedo0D1', 'dedo3D1')); T = (i-m)/np.linalg.norm(i-m); F = (i+m)/2-h; F -= T*(F@T); F /= np.linalg.norm(F); p = np.cross(F, T); return T, F, p, (i+m)/2+p*FOLGA-F*.6
FOLGA = 3.4
def dedos(B, G, P, poe, lamp, k):                   # FMartAnimProxy::Grasp
    if lamp:
        T, F, p, _ = punho(B); a = np.array([0, 1., 0]); u = np.array([0, 0, 1.]); c, s = np.cos(.5), np.sin(.5); t2 = a*c+u*s; n2 = np.array([1., 0, 0]); G['maoD'] = np.stack([t2, np.cross(t2, n2)*-1, n2], 1)@np.stack([T, np.cross(T, p)*-1, p], 1).T
    for s, n in ((1, 'E'), (-1, 'D')):
        fila = (B['dedo3'+n+'1'][1]-B['dedo0'+n+'1'][1])*s; g0 = lamp and n == 'D'
        for i in range(4): g = 62 if g0 else 8+74*k-20*(3-i)*k*(1-k); poe('dedo%d%s1' % (i, n), eixo(fila, -g)); poe('dedo%d%s2' % (i, n), eixo(fila, -g*1.1))
        g = 40 if g0 else 4+42*k
        for i in '12': poe('polegar'+n+i, rot('z', g*s)@eixo(fila, -g*.3))
@njit(cache=True)
def pinta(X, F, S, Z, I):
    H, L = Z.shape
    for f in range(len(F)):
        a, b, c = F[f]; x0, y0, x1, y1, x2, y2 = X[a, 0], X[a, 1], X[b, 0], X[b, 1], X[c, 0], X[c, 1]; ar = (x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
        if abs(ar) < 1e-9: continue
        for y in range(max(0, int(np.ceil(min(y0, y1, y2)))), min(H-1, int(max(y0, y1, y2)))+1):
            for x in range(max(0, int(np.ceil(min(x0, x1, x2)))), min(L-1, int(max(x0, x1, x2)))+1):
                w1 = ((x-x0)*(y2-y0)-(x2-x0)*(y-y0))/ar; w2 = ((x1-x0)*(y-y0)-(x-x0)*(y1-y0))/ar; w0 = 1-w1-w2
                if w0 < 0 or w1 < 0 or w2 < 0: continue
                z = w0*X[a, 2]+w1*X[b, 2]+w2*X[c, 2]
                if z < Z[y, x]:
                    Z[y, x] = z
                    for k in range(3): I[y, x, k] = w0*S[a, k]+w1*S[b, k]+w2*S[c, k]
VISTA = dict(lado=90, frente=180, tras=0, quina=140, costas=35)
def quadro(M, l, vista, lado=360, esc=2.7, segue=True):
    V, N, C, J, W, F, nome, B = M; G, P = pose(l, B); R = np.stack([G[n] for n in nome]); T = np.stack([P[n]-G[n]@B[n][1] for n in nome])
    X = np.einsum('vk,vkij,vj->vi', W, R[J], V)+np.einsum('vk,vki->vi', W, T[J]); Nn = np.einsum('vk,vkij,vj->vi', W, R[J], N)
    A = rot('z', VISTA[vista]); E = rot('x', 12); K = E@A; X2 = X@K.T; N2 = Nn@K.T; lz = np.array([-.45, -.6, .65]); lz /= np.linalg.norm(lz)
    if pose.lanterna:                               # um cilindro no lugar da lanterna
        T, Fr, p, o = punho(B); c, s = np.cos(.5), np.sin(.5); a = T*c+Fr*s; e = np.cross(a, p); t = np.linspace(0, 2*np.pi, 25)[:-1]; r = lambda q, y: o+a*y+q*(np.cos(t)[:, None]*p+np.sin(t)[:, None]*e); L = np.concatenate([r(1.9, -7.5), r(1.9, 7), r(2.8, 9), r(2.8, 12.5)]); L = (L-B['maoD'][1])@G['maoD'].T+P['maoD']
        nl = np.concatenate([(np.cos(t)[:, None]*p+np.sin(t)[:, None]*e)@G['maoD'].T]*4); m = len(X); q = [(m+24*k+i, m+24*k+(i+1) % 24, m+24*k+24+i, m+24*k+24+(i+1) % 24) for k in range(3) for i in range(24)]; F = np.concatenate([F, [(a_, b_, c_) for a_, b_, c_, _ in q], [(b_, d_, c_) for _, b_, c_, d_ in q]]); X = np.concatenate([X, L]); Nn = np.concatenate([Nn, nl]); C = np.concatenate([C, np.tile([.75, .75, .1], (96, 1))])
    if l[41]:                                       # a escada: degraus a cada 30 cm, a 44 do meio dele
        k = TALL[quadro.h]; z0 = l[3]; tubos = [((-24/k, 44/k, (z-z0)/k), (24/k, 44/k, (z-z0)/k)) for z in range(-30, 600, 30) if -40 < z-z0 < 160]+[((s_*24/k, 44/k, -40/k), (s_*24/k, 44/k, 160/k)) for s_ in (-1, 1)]
        for a_, b_ in tubos:
            a_, b_ = np.array(a_), np.array(b_); e = (b_-a_)/np.linalg.norm(b_-a_); u_ = np.cross(e, [0, 1, 0]); v_ = np.cross(e, u_); t = np.linspace(0, 2*np.pi, 9)[:-1]; n_ = np.cos(t)[:, None]*u_+np.sin(t)[:, None]*v_; m_ = len(X); X = np.concatenate([X, a_+n_*2, b_+n_*2]); Nn = np.concatenate([Nn, n_, n_]); C = np.concatenate([C, np.tile([.7, .55, .1], (16, 1))]); F = np.concatenate([F, [(m_+i, m_+(i+1) % 8, m_+8+i) for i in range(8)], [(m_+(i+1) % 8, m_+8+(i+1) % 8, m_+8+i) for i in range(8)]])
    X2 = X@K.T; N2 = Nn@K.T; S = C*(.35+.75*np.clip(N2@lz, 0, 1))[:, None]; I = np.full((lado, lado, 3), .19); Z = np.full((lado, lado), 1e9)
    f = np.array([l[1], l[2]])/TALL[quadro.h]; yaw = l[4]                                    # chao xadrez preso ao mundo: mostra se o pe desliza
    g = np.mgrid[0:lado, 0:lado].astype(float); sx = (g[1]-lado/2)/esc; sy = (lado*.9-g[0])/esc; Ki = np.linalg.inv(K); d = Ki@np.array([0, 1., 0]); o = np.einsum('ij,jkl->ikl', Ki, np.stack([sx, 0*sx, sy])); t = -o[2]/d[2]; q = o+d[:, None, None]*t
    wx = f[0]+np.cos(yaw)*q[1]+np.sin(yaw)*q[0]; wy = f[1]+np.sin(yaw)*q[1]-np.cos(yaw)*q[0]; I[((np.floor(wx/20)+np.floor(wy/20)) % 2 == 0)] = .25
    pinta(np.stack([X2[:, 0]*esc+lado/2, lado*.9-X2[:, 2]*esc, X2[:, 1]], 1), F, S, Z, I); return (np.clip(I, 0, 1)**(1/2.2)*255).astype(np.uint8)[..., ::-1]
def cenas(c, h):
    x = '/tmp/passo_despejo'
    if not cenas.ok: subprocess.check_call(['g++', '-std=c++17', '-O2', '-I'+RAIZ+'/Source/DeuBicho/Public', RAIZ+'/Tools/OffEngine/GaitHarness.cpp', '-o', x]); cenas.ok = True
    return [np.array(q.split(), float) for q in subprocess.check_output([x, c, str(h)], text=True).splitlines()]
cenas.ok = False
if __name__ == '__main__':
    pasta, sai, cs = sys.argv[1:4]; hs = [int(x) for x in (sys.argv[4] if len(sys.argv) > 4 else '0123')]; vs = (sys.argv[5] if len(sys.argv) > 5 else 'lado').split(','); M = {h: modelo(os.path.join(pasta, NOMES[h]+'.glb')) for h in hs}
    def um(h, l, v, **k): quadro.h = h; pose.lanterna = um.c == 'lanterna'; pose.aperto = .85 if um.c == 'escada' else .35; return quadro(M[h], l, v, **k)
    if sai.endswith('.png'):                        # uma linha por cena, heroi e vista: oito instantes de um passo
        ini = float(sys.argv[6]) if len(sys.argv) > 6 else 2.; dt = float(sys.argv[7]) if len(sys.argv) > 7 else 1/20; L = []
        for c in cs.split(','):
            for h in hs:
                q = cenas(c, h); um.c = c
                for v in vs: L.append(np.hstack([um(h, q[int((ini+i*dt)*60)], v, lado=300, esc=2.25) for i in range(8)]))
        cv2.imwrite(sai, np.vstack(L))
    else:
        lin = []; p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '%dx%d' % (360*len(hs), 360*len(vs)), '-r', '30', '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', sai], stdin=subprocess.PIPE)
        for c in cs.split(','):
            Q = {h: cenas(c, h) for h in hs}; um.c = c
            for i in range(0, len(Q[hs[0]]), 2):
                I = np.vstack([np.hstack([um(h, Q[h][i], v) for h in hs]) for v in vs]).copy(); cv2.putText(I, c, (10, 26), 0, .7, (120, 230, 255), 2); p.stdin.write(I.tobytes())
        p.stdin.close(); p.wait()
