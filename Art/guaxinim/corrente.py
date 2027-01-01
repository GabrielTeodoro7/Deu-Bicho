"""A corrente do Fiscal: elo, algema e o rolo que ele carrega atravessado no peito.
python3 corrente.py Corrente.glb        python3 corrente.py previa Fiscal.glb saida.png"""
import sys
from loja import *
from escultura import *
import escultura as E
from fiscal import tronco, cone
PASSO, BARRA, LARG = .060, .0055, .0105               # vao interno, raio da barra, meia largura interna (metros)
def ferro(V, seed=0, claro=1.):                        # ferro velho: ferrugem em mancha, polido onde um elo roca no outro
    q = V*np.float32([1, 1, 1])+seed*3.7; n = noise(q, 55); g = noise(q+9, 170); c = mix(srgb('3d3a3a'), srgb('57301c'), sm(-.3, 1.0, n)); c = mix(c, srgb('241a16'), .5*sm(.4, 1.5, g)); return c*claro
def tubo(P, r, k, fecha=True):                         # P [n,3] centro da barra, plano local guardado pela normal media
    n = len(P); T = un(np.roll(P, -1, 0)-np.roll(P, 1, 0)) if fecha else un(np.gradient(P, axis=0)); a = np.float32([0, 0, 1]) if abs(T[:, 2]).max() < .9 else np.float32([0, 1, 0]); U = un(np.cross(T, a)); W = np.cross(T, U); t = np.linspace(0, 2*np.pi, k, endpoint=False); r = np.broadcast_to(r, (n,))
    V = (P[:, None]+r[:, None, None]*(np.cos(t)[None, :, None]*U[:, None]+np.sin(t)[None, :, None]*W[:, None])).reshape(-1, 3); N = (np.cos(t)[None, :, None]*U[:, None]+np.sin(t)[None, :, None]*W[:, None]).reshape(-1, 3); i = np.arange(n if fecha else n-1); F = np.concatenate([np.stack([np.stack([i*k+j, i*k+(j+1) % k, (i+1) % n*k+(j+1) % k], 1), np.stack([i*k+j, (i+1) % n*k+(j+1) % k, (i+1) % n*k+j], 1)]).reshape(-1, 3) for j in range(k)])
    if (np.einsum('ij,ij->i', np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]), N[F[:, 0]])).mean() < 0: F = F[:, ::-1]
    return V.astype(np.float32), F, N.astype(np.float32)
def elo(n=24, k=6, seed=0, esc=1.):                    # eixo longo em X, centro na origem, deitado no plano XY
    m = LARG+BARRA; h = PASSO/2+BARRA-m; q = n//2; a = np.linspace(-np.pi/2, np.pi/2, q); P = np.float32(np.r_[np.stack([h+m*np.cos(a), m*np.sin(a), 0*a], 1), np.stack([-h-m*np.cos(a), -m*np.sin(a), 0*a], 1)]); gasto = 1-.16*np.exp(-((np.abs(P[:, 0])-PASSO/2)/.006)**2); V, F, N = tubo(P, BARRA*gasto, k)
    g = np.random.default_rng(seed); V = V*(1+.02*noise(V+seed, 60)[:, None]); c = ferro(V, seed)*(1+1.4*np.exp(-((np.abs(V[:, :1])-PASSO/2+.002)/.007)**2)); return V*esc, F, N, c
def peca_elo(): p = Peca(); V, F, N, c = elo(); return p.add(V, F, c, N=N)
def algema():                                          # abre no tornozelo ou na alca da mochila; argola na origem, corrente sai por +X
    p = Peca(); r = .0385; cx_ = -.0585; t = np.linspace(0, 2*np.pi, 41)[:-1]
    def aro(a, b, ra, rb, z0, z1, claro=1.):           # cinta de secao retangular
        s = np.linspace(a, b, 22); q = np.stack([np.cos(s), np.sin(s), 0*s], 1); an = [q*rr+(cx_, 0, z) for rr, z in ((ra, z0), (rb, z0), (rb, z1), (ra, z1))]
        for i in range(4): A_, B_ = an[i], an[(i+1) % 4]; V = np.float32(np.r_[A_, B_]); k = np.arange(21); F = np.r_[np.stack([k, k+22, k+23], 1), np.stack([k, k+23, k+1], 1)]; n = normals(V, F); m = V.mean(0)-np.float32([cx_, 0, 0]); fora = [(0, 0, -1), None, (0, 0, 1), None][i]; ref = np.float32(fora) if fora else None; s_ = (n@ref).mean() if ref is not None else ((n[:, :2]*(V[:, :2]-(cx_, 0))).sum(1).mean()*(1 if i == 1 else -1)); F = F if s_ > 0 else F[:, ::-1]; p.add(V, F, ferro(V, i, claro))
        for e in (0, -1): V = np.float32([a_[e] for a_ in an]); p.add(np.r_[V, V], [(0, 1, 2), (0, 2, 3), (6, 5, 4), (7, 6, 4)], ferro(np.r_[V, V], 5))
    aro(.20, np.pi-.04, r-.0035, r+.0035, -.015, .015); aro(-np.pi+.04, -.20, r-.0035, r+.0035, -.015, .015, .85)
    p.rolo((cx_-r, 0, -.020), (cx_-r, 0, .020), .0062, ferro(np.zeros((1, 3), np.float32), 1)[0]*1.3, n=10)      # dobradica
    p.cx(cx_+r+.004, 0, -.017, .022, .030, .034, srgb('38302c')).cx(cx_+r+.004, -.0155, -.008, .011, .002, .016, 'preto').rolo((cx_+r+.004, -.0168, -.0125), (cx_+r+.004, -.0168, .0125), .0022, srgb('8a7a62'), n=6)      # fecho e buraco da chave
    q = np.stack([.0115*np.cos(t)-.0060, 0*t, .0115*np.sin(t)], 1).astype(np.float32); V, F, N = tubo(q, .0045, 7); p.add(V, F, ferro(V, 2)*1.2, N=N)                                       # argola em pe: o primeiro elo passa deitado
    for k in range(7): a = np.pi*(.18+.105*k); p.rolo((cx_+(r-.003)*np.cos(a), (r-.003)*np.sin(a), 0), (cx_+(r-.010)*np.cos(a), (r-.010)*np.sin(a), 0), .003, srgb('6a5a4c'), n=5, r2=.0006)                                 # dentes por dentro
    return p
K_ = 1/1.45                                            # o Fiscal entra no jogo a 1,45: o rolo sai menor para o elo ter o mesmo tamanho da corrente solta
def rolo():
    p = Peca(); g = np.random.default_rng(3); pas = PASSO*K_; bar = BARRA*K_; vestido = lambda q: tronco(q)-.012
    def volta(desvio, folga):                          # laco no plano que vai do ombro esquerdo a costela direita, encostado no corpo
        c = np.float32([.035, .015, 1.40]); eix = un(np.float32([[-.62, .10, -.78]]))[0]; n_ = un(np.cross(eix, (0, 1, 0))[None])[0]; f = np.cross(n_, eix); t = np.linspace(0, 2*np.pi, 241)[:-1]; d = np.cos(t)[:, None]*eix+np.sin(t)[:, None]*f; r = np.full(240, .42, np.float32); vivo = np.ones(240, bool); o = c+n_*desvio
        for _ in range(90): s = vestido((o+d*r[:, None]).astype(np.float32)); vivo &= s > (LARG+bar)*K_; r = np.where(vivo, r-np.maximum(s*.6, .0008), r)
        r = np.convolve(np.r_[r[-9:], r, r[:9]], np.hanning(11)/np.hanning(11).sum(), 'same')[9:-9]; cai = folga*np.clip(d[:, 2]*-1, 0, 1)**2; return o+d*(r+.004+cai)[:, None]
    def enfileira(P, k0=0, fecha=True):
        Q = np.r_[P, P[:1]] if fecha else P; s = np.r_[0, np.cumsum(ln(np.diff(Q, axis=0)))]; m = int(round(s[-1]/pas)); at = np.linspace(0, s[-1], m+1); X = np.stack([np.interp(at, s, Q[:, a]) for a in range(3)], 1); e = s[-1]/m/PASSO
        for i in range(m):
            a, b = X[i], X[i+1]; x = un((b-a)[None])[0]; w = grad(tronco, ((a+b)/2)[None].astype(np.float32), 2e-3)[0]; w = un((w-x*(w@x))[None])[0]; giro = (45 if (i+k0) % 2 else -45)+g.normal()*7; R0 = np.stack([x, np.cross(w, x), w], 1); V, F, N, c = elo(16, 5, i+k0); R = R0@rot('x', giro); p.add(V*e@R.T+(a+b)/2, F, c, N=N@R.T)
        return X
    enfileira(volta(.0, .0)); enfileira(volta(.045, .03), 7); L = volta(.018, .0)
    a = L[np.argmin(L[:, 2])]; a = a+np.float32([-.012, -.012, 0]); R = enfileira(np.float32([a, a+(-.035, -.016, -.10), a+(-.062, -.014, -.29)]), 3, False)                                                               # ponta solta na costela direita, com a algema
    Q = rot('y', 90)
    for m, l in algema().b.items(): [p.add((V*K_)@Q.T+R[-1], F, C, m, u, N@Q.T) for V, F, N, C, u in l]
    return p
def pecas(): return dict(Elo=peca_elo(), Algema=algema(), RoloCorrente=rolo())
def confere(d):
    V = np.concatenate([x[0] for x in d['Elo'].b['cor']]); print('elo: comprimento %.2f cm, passo %.2f, largura %.2f' % (np.ptp(V[:, 0])*100, (np.ptp(V[:, 0])-4*BARRA)*100, np.ptp(V[:, 1])*100)); assert 2*LARG > 2*BARRA*1.5 and abs(np.ptp(V[:, 0])-4*BARRA-PASSO) < .003
    for n, p in d.items(): V = np.concatenate([x[0] for l in p.b.values() for x in l]); print(n, sum(len(x[1]) for l in p.b.values() for x in l), 'tris', V.min(0).round(3), V.max(0).round(3))
    V = np.concatenate([x[0] for x in d['RoloCorrente'].b['cor']]); s = tronco(V.astype(np.float32)); print('rolo dentro do corpo: %.1f%% dos vertices, pior %.1f mm' % (100*(s < -.002).mean(), -s.min()*1000))
if __name__ == '__main__':
    d = pecas(); confere(d)
    if sys.argv[1] == 'previa':
        import fiscal_clipes as FC
        co = FC.corpo_glb(sys.argv[2]); im = []; Cena.tex = np.zeros((8, 16, 3), np.uint8)
        for clipe, q, e, at, fv in (('Imovel', 0, (.7, -2.4, 1.5), (0, 0, 1.3), 26), ('Imovel', 0, (-1.2, 2.2, 1.5), (0, 0, 1.25), 26), ('Rebocar', 20, (-1.9, -2.0, 1.3), (0, -.2, 1.1), 30), (None, 0, (.02, -.30, .16), (.07, 0, 0), 34)):
            c = Cena()
            if clipe:
                P, r = next(f for n, _, f in FC.CLIPES if n == clipe)()[q]; M = FC.matrizes(FC.B, P, r); [c.add('f', *(lambda v, n: (v, F, C, m if m in MATS else 'pele', n))(*FC.posar(V, N, W, M))) for V, N, C, F, W, m in co]; T = M[FC.IX['peito']]; [c.add('r', V@T[:3, :3].T.astype(np.float32)+T[:3, 3].astype(np.float32), F, C, 'metal', N@T[:3, :3].T.astype(np.float32)) for l in d['RoloCorrente'].b.values() for V, F, N, C, _ in l]
            else:
                c.add('Chao', np.float32([(-3, -3, -.045), (3, -3, -.045), (3, 3, -.045), (-3, 3, -.045)]), np.array([(0, 1, 2), (0, 2, 3)]), srgb('34363b'), 'plastico')
                for l in d['Algema'].b.values(): [c.add('a', V, F, C, 'metal', N) for V, F, N, C, _ in l]
                for i in range(5): R = rot('x', 90*(i % 2)); [c.add('e', V@R.T+np.float32([(i+.5)*PASSO+.0, 0, 0]), F, C, 'metal', N@R.T) for V, F, N, C, _ in d['Elo'].b['cor']]
            c.h = []; s = 1 if clipe else .4; im.append(tone(render(c, 480, 480, 10, e, at, fv, [(2*s, -3*s, 3*s, .3*s, 26*s*s, 26*s*s, 26*s*s), (-2.5*s, -1.5*s, 3*s, .3*s, 16*s*s, 18*s*s, 24*s*s), (0, 3*s, 2.5*s, .3*s, 12*s*s, 12*s*s, 14*s*s)], sky=(.05, .05, .06, .1, .1, .12), depth=3), 1.4))
        cv2.imwrite(sys.argv[3], np.hstack(im)[..., ::-1])
    else: glb(d, sys.argv[1])
