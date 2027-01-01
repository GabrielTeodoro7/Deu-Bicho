"""O ataque do Fiscal, com peso.  python3 golpe.py previa.png
As poses-chave passam por molas em cada junta: o quadril puxa, o ombro vem atras, a mao estala por ultimo e passa do ponto."""
from animar import *
from scipy.spatial.transform import Rotation as R_, Slerp
import bisect, math
O = (0, 0, 0)
def qm(a, b): return (a[3]*b[0]+a[0]*b[3]+a[1]*b[2]-a[2]*b[1], a[3]*b[1]-a[0]*b[2]+a[1]*b[3]+a[2]*b[0], a[3]*b[2]+a[0]*b[1]-a[1]*b[0]+a[2]*b[3], a[3]*b[3]-a[0]*b[0]-a[1]*b[1]-a[2]*b[2])
def qv(q):                                         # quaternio -> vetor de giro, pelo caminho curto
    x, y, z, w = q if q[3] >= 0 else (-q[0], -q[1], -q[2], -q[3]); s = (x*x+y*y+z*z)**.5; k = 2. if s < 1e-9 else 2*math.atan2(s, w)/s; return x*k, y*k, z*k
def vq(x, y, z): t = (x*x+y*y+z*z)**.5; k = .5 if t < 1e-9 else math.sin(t/2)/t; return x*k, y*k, z*k, math.cos(t/2)
def fisica(chaves, n, fps, adianta=1.6):
    """chaves = [(quadro, pose)]; cada osso persegue a trilha com mola propria. Devolve n+1 poses (pose, raiz)."""
    nomes = sorted({k for _, p in chaves for k in p}); t = [float(k) for k, _ in chaves]; H = 1/fps/6; o = [dict() for _ in range(n+1)]
    for nome in nomes:
        ch = [p.get(nome, (np.eye(3), O)) for _, p in chaves]; Q = [tuple(map(float, q)) for q in R_.from_matrix(np.stack([a for a, _ in ch])).as_quat()]; T = [tuple(map(float, b)) for _, b in ch]; D = [qv(qm((-a[0], -a[1], -a[2], a[3]), b)) for a, b in zip(Q, Q[1:])]; base = nome.rstrip('ED')
        hz, z, atraso = dict(quadril=(5, .75, -1.6), raiz_=(5, .8, -1.6), coluna=(6, .7, -1.), peito=(7, .62, -.6), braco=(9, .6, -.2), antebraco=(11, .5, .3), mao=(10, .42, .7), cabeca=(8, .55, .2), mandibula=(8, .4, .6), pescoco1=(7, .6, 0), pescoco2=(7, .6, 0)).get(base, (9, .8, 0) if not base.startswith('dedo') else (8, .4, 1.2))
        def alvo(f): f = min(max(f-atraso+adianta*7/hz, t[0]), t[-1]); i = min(bisect.bisect_right(t, f)-1, len(t)-2); u = (f-t[i])/(t[i+1]-t[i]); u = u*u*(3-2*u); d = D[i]; return qm(Q[i], vq(d[0]*u, d[1]*u, d[2]*u)), [a*(1-u)+b*u for a, b in zip(T[i], T[i+1])]
        w2 = (2*math.pi*hz)**2; c = 2*z*2*math.pi*hz; r, p = Q[0], list(T[0]); w, v = [0.]*3, [0.]*3; giros = []
        for f in range(n+1):
            giros.append(r); o[f][nome] = tuple(p)
            for k in range(6):
                a, b = alvo(f+k/6); e = qv(qm(a, (-r[0], -r[1], -r[2], r[3]))); w = [x+(y*w2-x*c)*H for x, y in zip(w, e)]; r = qm(vq(*(x*H for x in w)), r); m = sum(x*x for x in r)**-.5; r = tuple(x*m for x in r); v = [x+((y-q)*w2-x*c)*H for x, y, q in zip(v, b, p)]; p = [q+x*H for q, x in zip(p, v)]
        for f, m in enumerate(R_.from_quat(giros).as_matrix()): o[f][nome] = (m, o[f][nome])
    return [(q, q.pop('raiz_', (0, O))[1]) for q in o]
def corpo(q, dq, col, pei, pesE=(.10, .07), pesD=(.42, .07), maoE=None, maoD=None):
    B = ossos(); P = dict(quadril=(q, dq), coluna=(col, O), peito=(pei, O)); membro(P, B, 'quadril', ('coxaE', 'canelaE', 'peE'), pesE, 0, -1); membro(P, B, 'quadril', ('coxaD', 'canelaD', 'peD'), pesD, -18, -1)
    for l, m in (('E', maoE), ('D', maoD)):
        if m: membro(P, B, 'peito', ('braco'+l, 'antebraco'+l, 'mao'+l), m[:2], m[2], 1)
    return P
def rosto(P, rx, ry, rz, boca, frente=.12, desce=0, olha=0): P['pescoco1'] = (rot('x', -26-olha*.6), O); P['pescoco2'] = (rot('x', -10-olha*.4), (0, -frente*.7, -desce*.5)); P['cabeca'] = (girocab(rx=rx, ry=ry, rz=rz), (0, -frente*.5, -desce*.5)); P['mandibula'] = (girocab(rx=boca), O); P['dedosgarganta'] = (np.eye(3), tuple(RH@A(0, .085, -.012))); return P
def dedos(P, abre):
    for j in range(5):
        for l in 'ED': P['dedo%d%s1' % (j, l)] = (rot('x' if l == 'D' else 'z', abre*(1-.15*j)), O); P['dedo%d%s2' % (j, l)] = (rot('x' if l == 'D' else 'z', abre*1.3), O)
    return P
def debrucar(f, n=96):                             # em cima de voce, sem pressa: respira na sua cara e entorta a cabeca aos estalos
    a = 2*np.pi*f/n; r = np.sin(3*a); e = chave(f, [(0, 18), (20, 20), (22, 52), (44, 56), (46, 88), (70, 92), (73, 30), (n, 18)])
    P = corpo(rot('x', 34+1.2*r), (0, .26, -.44+.006*r), rot('x', 26-1.5*r)@rot('z', 3*np.sin(a)), rot('x', 14-2*r), maoE=(-.62, .13, -62), maoD=(-.80, .13, 20)); rosto(P, -34+3*r, e, 6*np.sin(a), -14+9*np.sin(a-.6)+4*r, .3, .0, 46); return dedos(P, 6+4*np.sin(a+1))
def bote():
    P0, r0 = quadrupede(3); P0 = dedos(dict(P0), 0); P0['raiz_'] = (np.eye(3), tuple(r0))
    P1 = corpo(rot('x', 8)@rot('z', 20), (.03, .46, -.40), rot('x', 20)@rot('z', 26), rot('x', 4)@rot('z', 34), maoE=(-.34, .13, -62)); P1.update(bracoD=(rot('x', -92)@rot('y', -16), O), antebracoD=(rot('x', -58), O), maoD=(rot('x', -34), O)); rosto(P1, -20, 6, -44, 2, .02); dedos(P1, -22)
    P2 = corpo(rot('x', 36)@rot('z', -14), (0, -.12, -.42), rot('x', 34)@rot('z', -18), rot('x', 24)@rot('z', -20), (-.16, .07), (.50, .07), (-.40, .13, -62), (-1.12, .40, -8)); rosto(P2, -30, 10, 30, 16, .2, 0, 34); dedos(P2, -8)
    P3 = corpo(rot('x', 38)@rot('z', -24), (0, .06, -.46), rot('x', 34)@rot('z', -26), rot('x', 24)@rot('z', -34), (-.16, .07), (.50, .07), (-.40, .13, -62), (-.84, .17, 26)); rosto(P3, -30, 16, 44, 10, .2, 0, 34); dedos(P3, 30)
    P4 = debrucar(0)
    return fisica([(0, P0), (7, P1), (13, P1), (16.5, P2), (20, P3), (25, P3), (40, P4), (46, P4)], 46, 30)
def agarrar():                                     # fecha a mao no tornozelo e arranca para tras
    P0 = debrucar(0); P1 = dict(P0); membro(P1, ossos(), 'peito', ('bracoD', 'antebracoD', 'maoD'), (-1.02, .12), 10, 1); P1 = dedos(P1, 34); P2, _ = passo(0, 26, False); Q, _ = arrastar(); P2 = dedos(dict(P2, **{k: Q[k] for k in ('bracoD', 'antebracoD', 'maoD')}), 44)
    return fisica([(0, P0), (5, P1), (8, P1), (22, P2), (26, P2)], 26, 30)
if __name__ == '__main__':
    E.Q = 1.; c = fiscal(np.random.default_rng(2)); B = ossos(); W = pesos(c, B); L = [('b%d' % f, bote()[f]) for f in (16, 22)]+[('g%d' % f, agarrar()[f]) for f in (8, 26)]+[('d%d' % f, (debrucar(f), O)) for f in (24, 60)]; im = []
    for nome, (P, raiz) in L:
        M = matrizes(B, P, raiz); d = Cena(); d.add('Chao', np.float32([(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)]), np.array([(0, 1, 2), (0, 2, 3)]), srgb('34363b'), 'plastico'); d.add('Alvo', *box_mesh((0, -1.12, .2), (.1, .1, .2)), srgb('8c1b1d'), 'plastico'); print(nome, 'mao D', np.round((M[list(B).index('maoD')]@np.r_[B['maoD'][2], 1])[:3], 2))
        for (n, V, F, N, C, m), w in zip(c.p, W): v, nn = posar(V, N, w, M); d.add(n, v, F, C, m, nn)
        x = tone(render(d, 300, 300, 6, (3.6, -1.4, 1.1), (0, -.2, .75), 34, [(2, -3, 3, .3, 30, 30, 30), (-1, 2, 3, .3, 12, 14, 20)], sky=(.05, .05, .06, .1, .1, .12)), 1.4); x = np.ascontiguousarray(x); cv2.putText(x, nome, (8, 24), 0, .7, (255, 220, 60), 2); im.append(x)
    cv2.imwrite(sys.argv[1], np.hstack(im)[..., ::-1])
