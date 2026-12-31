"""A mao que segura a lanterna em primeira pessoa, dos quatro.
python3 mao.py pasta                        MaoLanterna.glb (MaoCorpo, MaoBotao, MaoLente, MaoPoeira) e Mao0.glb a Mao3.glb (MaoPunhoN, MaoPolegarN)
python3 mao.py confere                      nenhum dedo dentro do cabo, todos encostados nele, polegar no botao
python3 mao.py previa saida.png [heroi] [amostras] [aperto]     o que a camera ve
Metros, frente em -Y, direita em -X. Origem no eixo da lanterna, no meio da pegada. O polegar tem a origem na propria junta: o jogo gira ele em volta de X."""
import loja as L
from loja import *
from escultura import *
CABO, CABECA = .0195, .031                         # raios
BOTAO = (0., -.050, CABO+.0015); JUNTA = (-.019, .034, .024)
PELO = (('9a8678', '6a5a52', '93282a'), ('a8775e', '6e4e42', 'b8781c'), ('a58c7c', '66595a', '4c5636'), ('c2ab96', '7f6a5d', '6d2f6c'))     # pelo, pata escura, punho do moletom
def volta(y, r, graus): a = np.radians(graus); return (r*np.cos(a), y, r*np.sin(a))         # em volta do cabo: 180 direita, 270 embaixo, 360 esquerda
RD = .0116                                         # raio do dedo
DEDOS = [([volta(y+.002, CABO+RD*1.02, 186), volta(y, CABO+RD, 222), volta(y-.002, CABO+RD*.98, 262), volta(y-.003, CABO+RD*.95, 302), volta(y-.003, CABO+RD*.92, 338), volta(y-.002, CABO+RD*.90, 362+f)], k) for y, k, f in ((-.0375, .98, 12), (-.0135, 1.05, 18), (.0110, 1.02, 15), (.0345, .90, 5))]
def dedo(p, d): a, k = d; return smin(path(p, a, [RD*k*q for q in (1.05, 1., .98, .95, .97, .90)], .005), sph(p, a[-1], RD*k*.99), .006)
POLEGAR = [(0, 0, 0), (.006, -.022, .0090), (.0135, -.044, .0092), (.0185, -.064, .0075)]   # a partir da junta; a ponta para logo atras do botao, por cima
def polegar(p): return smin(path(p, POLEGAR, [.0130, .0122, .0110, .0102], .006), sph(p, A(*POLEGAR[-1])+A(0, -.002, .0008), .0108), .007)
PULSO, COTOVELO = A(-.038, .072, -.002), A(-.092, .330, -.105)
def palma(p):
    d = ell(p, (-.0335, .004, -.001), (.0155, .052, .0265), rot('y', -8))
    d = smin(d, cone(p, (-.031, .012, .004), PULSO, .0225, .0235), .026)
    d = smin(d, ell(p, A(*JUNTA)+A(-.004, .012, -.004), (.0165, .032, .0165)), .020)        # monte do polegar
    return np.maximum(d, CABO+.0004-np.hypot(p[..., 0], p[..., 2]))
def braco(p): return cone(p, PULSO, COTOVELO, .0225, .040)
def punho(p):
    d = palma(p)
    for a in DEDOS: d = smin(d, dedo(p, a), .009)
    d = smin(d, braco(p), .03); return np.maximum(d, CABO+.0002-np.where(p[..., 1] < .115, np.hypot(p[..., 0], p[..., 2]), 9))-.0005*noise(p, 70)
def manga(p):                                      # punho do moletom: a roupa de cada um continua la
    e = un(COTOVELO-PULSO); q = p-PULSO; h = q@e; r = ln(q-h[..., None]*e); R_ = .0365+.0215*(h-.13)/.15
    return smax(np.abs(r-R_-.0013*np.sin(h*420)*(h < .165)-.0035*sm(.16, .19, h)*(1+noise(p, 15)))-.0038, np.maximum(.128-h, h-.34), .003)
def unha(d):
    a, k = d; e, b = A(*a[-1]), A(*a[-2]); t = un(e-b); fora = un(A(e[0], 0, e[2])); o = e+t*RD*k*.62+fora*RD*k*.30
    return tube([o, o+t*.0050+fora*.0004, o+t*.0098-fora*.0016], [.0038*k, .0030*k, .0005], 9)
def unha_polegar(): e = A(*POLEGAR[-1])+A(0, -.0085, .0035); return tube([e, e+A(.0005, -.0050, .0003), e+A(.001, -.0098, -.0016)], [.0038, .0030, .0005], 9)
def fios(p, S, cor):                               # segmentos do pelo -> fitas dos dois lados, com a normal da pele: a luz corre pelo pelo, nao por cada fio
    a, b, r0, r1, c = S[:, :3], S[:, 3:6], S[:, 6:7], S[:, 7:8], S[:, 8:11]; n = len(S)
    t = un(b-a); g = np.random.default_rng(4).normal(size=(n, 3)); l = un(np.cross(t, g)).astype(np.float32); N = un(cor(a)*1.6+np.cross(l, t)*.12).astype(np.float32)
    V = np.stack([a-l*r0, a+l*r0, b+l*r1, b-l*r1], 1).reshape(-1, 3); i = np.arange(n)[:, None]*4; F = np.concatenate([i+[0, 1, 2], i+[0, 2, 3], i+[0, 2, 1], i+[0, 3, 2]])
    p.add(V, F, np.repeat(c, 4, 0), 'cor', N=np.repeat(N, 4, 0))
def pelagem(p, V, F, forma, h, corr, dens, seed, claro=1.):
    e = un(COTOVELO-PULSO); pe, pata = srgb(PELO[h][0]), srgb(PELO[h][1])
    tom = lambda q: mix(pata, pe, sm(-.01, .11, q[:, 1]+corr[1]+.010*noise(q, 60)))*(1+.22*noise(q, 45))[:, None]
    flui = lambda q, n: mix(np.broadcast_to(A(.15, -1, -.1), q.shape), np.broadcast_to(-e, q.shape), sm(.02, .08, q[:, 1]+corr[1])).astype(np.float32)    # do cotovelo para a pata
    comp = lambda q: .0062+.0110*sm(.02, .14, q[:, 1]+corr[1])
    dentro = lambda q: (np.hypot((q+A(*corr))[:, 0], (q+A(*corr))[:, 2]) < CABO+.0030) | ((q+A(*corr)-PULSO)@e > .145)          # nada nasce contra o cabo nem embaixo da manga
    S = fur(np.random.default_rng(seed), V, F, dens, comp, flui, tom, lift=.30, r=.00034, clump=.5, csize=.008, seg=2, frizz=.14, tipc=lambda q, c: np.minimum(c*1.9+.012, 1), bad=dentro)
    fios(p, S, lambda q: grad(forma, q)); return tom
def heroi(h, q=1.):
    P_ = Peca(); V, F = sculpt(punho, (-.15, -.066, -.16), (.05, .36, .045), .0021/q); N = normals(V, F); k = V[:, 1] < .30; tom = pelagem(P_, V, F, punho, h, (0, 0, 0), 760000*q, 11+h)
    P_.add(V, F, tom(V)*.55, N=N)
    for d in DEDOS: P_.add(*unha(d), srgb('241c1a'))
    V, F = sculpt(manga, (-.17, .17, -.19), (.03, .43, .03), .0032/q); n = noise(V, 38); P_.add(V, F, srgb(PELO[h][2])*(1-.20*np.clip(n, -1, 1))[:, None], N=normals(V, F))
    T = Peca(); V, F = sculpt(polegar, (-.02, -.085, -.02), (.04, .02, .03), .0018/q); tom = pelagem(T, V, F, polegar, h, JUNTA, 760000*q, 21+h); T.add(V, F, tom(V)*.55, N=normals(V, F)); T.add(*unha_polegar(), srgb('241c1a')); return P_, T
PRETO, FOSCO, BORDA, ACO = srgb('2b2e31'), srgb('1b1d1f'), srgb('33363a'), srgb('5e6064')
def corpo():
    p = Peca(); r = lambda a, b, ra, rb=None, c=PRETO, n=48: p.rolo((0, a, 0), (0, b, 0), ra, c, n=n, r2=ra if rb is None else rb)
    r(.104, .098, .0195, .0235, BORDA); r(.098, .070, .0235, None, PRETO); r(.070, .066, .0235, .0205, BORDA); r(.066, -.066, CABO, None, FOSCO)
    r(-.066, -.070, CABO, .0225, BORDA); r(-.070, -.086, .0225, None, PRETO); r(-.086, -.106, .0225, CABECA-.0025, PRETO); r(-.106, -.110, CABECA-.0025, CABECA, BORDA); r(-.110, -.140, CABECA, None, PRETO); r(-.140, -.144, CABECA, CABECA-.0025, BORDA)
    for y in (.094, .088, .082, .076): r(y, y-.0025, .0242, None, FOSCO)                    # aneis da tampa
    for y in (-.076, -.081): r(y, y-.002, .0232, None, ACO)
    for a in np.arange(0, 360, 30):                                                          # nervuras da cabeca
        c, s = np.cos(np.radians(a)), np.sin(np.radians(a)); p.rolo((c*CABECA, -.113, s*CABECA), (c*CABECA, -.137, s*CABECA), .0028, FOSCO, n=8)
    for a in np.arange(0, 360, 20):                                                          # recartilha do cabo, em losangos
        for y in np.arange(-.030, .062, .0062):
            if 60 < a < 120 and y < -.026: continue
            t = np.radians(a+(10 if int(round((y+.03)/.0062)) % 2 else 0)); c, s = np.cos(t), np.sin(t); p.rolo((c*CABO, y, s*CABO), (c*(CABO+.0008), y, s*(CABO+.0008)), .0026, PRETO, n=4, r2=.0014)
    p.rolo((0, BOTAO[1], CABO-.004), (0, BOTAO[1], CABO+.0016), .0112, BORDA, n=32).rolo((0, BOTAO[1], CABO+.0016), (0, BOTAO[1], CABO+.0010), .0088, FOSCO, n=32)
    n = 40; a = np.linspace(0, 2*np.pi, n, endpoint=False)                                   # refletor: um copo de metal virado para a frente
    ra, ya = np.array([CABECA-.0025, .024, .016, .0075]), np.array([-.144, -.136, -.129, -.126]); V = np.stack([np.outer(ra, np.cos(a)), np.repeat(ya[:, None], n, 1), np.outer(ra, np.sin(a))], -1).reshape(-1, 3).astype(np.float32)
    i, j = np.meshgrid(np.arange(3), np.arange(n), indexing='ij'); q = lambda i, j: (i*n+j % n).ravel(); F = np.concatenate([np.stack([q(i, j), q(i, j+1), q(i+1, j)], -1), np.stack([q(i, j+1), q(i+1, j+1), q(i+1, j)], -1)]); N = normals(V, F)
    if (N[:, 1].mean() > 0): F = F[:, ::-1]
    p.add(V, F, srgb('a8abb0')); p.rolo((0, -.1255, 0), (0, -.1262, 0), .0078, srgb('d8d2b8'), n=24); return p
def botao(): return Peca().rolo((0, 0, -.003), (0, 0, .0016), .0078, srgb('b3121a'), n=32, r2=.0072).rolo((0, 0, .0016), (0, 0, .0024), .0072, srgb('d0202a'), n=32, r2=.0052)
def lente(): return Peca().rolo((0, -.1395, 0), (0, -.1405, 0), .0262, (1, .90, .70), 'luz', n=40)
def poeira(): return Peca().rolo((0, 0, -.0008), (0, 0, .0008), .0009, (.75, .72, .66), n=5, r2=.0005)
def confere():
    d = np.array([dedo(np.float32(np.stack([(CABO)*np.cos(t), np.full_like(t, y), CABO*np.sin(t)], -1)), a).min() for a in DEDOS for t in [np.radians(np.linspace(190, 370, 200))] for y in [a[0][2][1]]]); assert (d < .0012).all() and (d > -.0040).all(), d           # encosta sem entrar
    y = [a[0][2][1] for a in DEDOS]; assert all(b-a > 2*RD*.86 for a, b in zip(y, y[1:])), 'dedo dentro de dedo'
    ponta = A(*JUNTA)+A(*POLEGAR[-1]); r = np.hypot(ponta[0], ponta[2]); assert r-.0102 > CABO-.001 and abs(ponta[0]) < .004, ponta
    falta = ponta[1]-.012-BOTAO[1]; assert 0 <= falta+.03 and ponta[1] > BOTAO[1], falta                          # a ponta fica atras do centro do botao
    print('mao ok: folga dos dedos ao cabo de %.1f a %.1f mm; ponta do polegar a %.0f mm do botao' % (d.min()*1e3, d.max()*1e3, (ponta[1]-BOTAO[1])*1e3))
def move(p, o, graus=0.):
    R = rot('x', graus); return {m: [(V@R.T+A(*o), F, N@R.T, C, u) for V, F, N, C, u in l] for m, l in p.b.items()}
if __name__ == '__main__':
    a = sys.argv
    if a[1] == 'confere': confere()
    elif a[1] == 'previa':
        h = int(a[3]) if len(a) > 3 else 0; P1, T = heroi(h, .8); d = Cena(); MATS['pele'] = (.65, .04, 0, 0, 0); g = float(a[5]) if len(a) > 5 else 0
        for q, m in ((P1.b, 'tecido'), (move(T, JUNTA, g), 'tecido'), (corpo().b, 'plastico'), (move(botao(), (BOTAO[0], BOTAO[1], CABO+.002-.0018*(g != 0))), 'plastico'), (lente().b, 'luz')):
            for l in q.values():
                for V, F, N, C, _ in l: d.add('x', V, F, np.asarray(C)*(6 if m == 'luz' else 1), m, N)
        d.h = []; eye = A(.125, .175, .155); cv2.imwrite(a[2], tone(render(d, 1100, 620, int(a[4]) if len(a) > 4 else 24, eye, eye+A(-.02, -.28, -.09), 70, [(.35, -.55, .25, .10, 7, 5.6, 3.6), (-.5, .5, .5, .2, .9, 1., 1.3), (.5, .5, .3, .15, .8, .7, .6)], sky=(.012, .012, .016, .02, .02, .03)), 1.5)[..., ::-1])
    else:
        confere(); L.placas = L.atlas = lambda: np.zeros((8, 8, 3), np.uint8); glb(dict(MaoCorpo=corpo(), MaoBotao=botao(), MaoLente=lente(), MaoPoeira=poeira()), a[1]+'/MaoLanterna.glb')
        for h in range(4): p, t = heroi(h); glb({'MaoPunho%d' % h: p, 'MaoPolegar%d' % h: t}, a[1]+'/Mao%d.glb' % h)
