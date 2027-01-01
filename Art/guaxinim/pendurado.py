"""O Pendurado: subiu para trocar as lampadas em 1996 e ninguem trouxe a escada de volta.  python3 pendurado.py saida.glb qualidade
Repouso: corpo deitado no ar de barriga para baixo, frente em -Y, os quatro membros esticados ate o teto (z = TETO). A cabeca pende de ponta-cabeca."""
import sys
from guaxinim import *
import escultura as E
from esqueleto import matrizes
from exportar_fiscal import pele
from manequim import talhe, juntar
from promotora import bolota
FPS, NP, AP, VEL = 30, 24, .62, 1.15                # quadros do ciclo, fracao apoiada, m/s antes da escala
O = (0, 0, 0); X_ = lambda a: (rot('x', a), O); R_ = lambda x=0, y=0, z=0: (rot('z', z)@rot('y', y)@rot('x', x), O)
L1, ZB, TETO = 1.27, .66, 3.36; ZJ, ZP = ZB+L1, ZB+2*L1
MEM = dict(FE=(.135, -.20, 1, -1), FD=(-.135, -.20, -1, -1), TE=(.105, .30, 1, 1), TD=(-.105, .30, -1, 1))   # x, y, lado, para onde os dedos apontam
HC = A(0, -.50, .135); loc = lambda p: (p-HC)*A(1, 1, -1)                                       # cabeca em pe, virada para baixo
PES = [(0, -.33, .615), (0, -.45, .555), (0, -.525, .42), (0, -.505, .27)]
# ---- corpo
def tronco(p):
    q = mir(p); d = ell(p, (0, -.13, .625), (.148, .215, .118)); d = smin(d, cone(q, (.05, -.20, .66), (.135, -.20, .67), .055, .046), .05); d = smin(d, ell(p, (0, .12, .665), (.074, .17, .052)), .07)
    d = smin(d, ell(p, (0, .30, .650), (.112, .088, .070)), .06); d = smin(d, cone(q, (.05, .30, .66), (.105, .30, .67), .045, .042), .04); c = sm(.02, .08, q[..., 0])*sm(-.33, -.25, p[..., 1])*sm(.10, .0, p[..., 1])
    d = d-.0075*np.sin(p[..., 1]*165+q[..., 0]*26-p[..., 2]*40)*c*sm(.74, .68, p[..., 2]); esp = np.abs(((p[..., 1]+.36) % .052)-.026); return smin(d, np.hypot(np.hypot(p[..., 0], p[..., 2]-np.interp(p[..., 1], [-.3, -.1, .12, .3], [.735, .745, .715, .72])), esp)-.0145+9*np.maximum(np.abs(p[..., 1])-.36, 0), .022)
def pescoco(p):
    d = path(p, PES, [.056, .041, .036, .040], .03); q = mir(p); return smin(d, path(q, [(.05, -.31, .60), (.030, -.47, .515), (.026, -.548, .40), (.034, -.515, .25)], [.011, .009, .009, .010], .01), .012)-.0016*np.sin(p[..., 2]*210)*sm(.5, .4, p[..., 2])
def corpo(p): return smin(tronco(p), pescoco(p), .035)-.0009*noise(p, 40)-.0005*noise(p, 110)
def cranio(q):
    m = mir(q); d = ell(q, (0, .012, .036), (.076, .101, .094)); d = smin(d, ell(q, (0, -.030, -.045), (.050, .058, .090)), .05); d = smin(d, ell(m, (.050, -.060, -.012), (.018, .020, .012), rot('y', 22)), .02); d = smax(d, -ell(m, (.066, -.062, -.062), (.018, .036, .034)), .025)
    d = smin(d, path(m, [(.006, -.090, .030), (.034, -.084, .037), (.060, -.055, .028)], [.006, .009, .008], .01), .016); return smin(d, smax(ell(m, (.079, .018, -.006), (.008, .021, .034), rot('x', -14)), -ell(m, (.088, .010, -.002), (.008, .013, .021)), .003), .008)
orbita = lambda m: ell(m, (.0345, -.088, .010), (.0250, .034, .0225), rot('y', 12))
boca = lambda q: ell(q, (0, -.098, -.082), (.031, .052, .040))
def cabeca(p): q = loc(p); m = mir(q); d = smax(cranio(q), -orbita(m), .006); d = smax(d, -boca(q), .005); d = smax(d, -ell(m, (.0062, -.092, -.026), (.0046, .012, .0092), rot('y', -12)), .002); d = d+.0012*np.sin(q[..., 2]*380+noise(p, 20)*2)*np.exp(-((boca(q)-.012)/.012)**2); return smin(d, pescoco(p), .016)-.0006*noise(p, 60)
def membro(p, k):                                   # p no referencial do membro direito-frente: x para fora, dedos para -y
    b, j, w = A(0, 0, ZB), A(0, 0, ZJ), A(0, 0, ZP); d = path(p, [b+A(0, 0, -.02), b*.8+j*.2, b*.45+j*.55, j-A(0, 0, .05), j, j*.8+w*.2, j*.4+w*.6, w], [.050, .038, .028, .031, .038, .031, .0215, .0225], .03)
    d = smin(d, sph(p, j+A(.004, .020, .004), .026), .018)
    for a, r in ((0, .013), (2.2, .011), (4.1, .012)): e = A(np.cos(a), np.sin(a), 0)*.023; d = smin(d, path(p, [b*.7+j*.3+e, b*.2+j*.8+e*.75], [r, r*.55], .01), .013); d = smin(d, path(p, [j*.85+w*.15+e*.9, j*.1+w*.9+e*.55], [r*.9, .004], .01), .011)          # musculo em corda
    d = smin(d, ell(p, w+A(0, -.018, .070), (.036, .046, .040)), .03)
    for a, m, t in DEDOS: d = smin(d, path(p, [w+A(0, -.010, .045), a, m, t], [.017, .0125, .0110, .0078], .008), .010)
    return d-.0008*noise(p, 46)
DEDOS = []
for g, c in ((-62, .155), (-30, .215), (-4, .235), (24, .215), (66, .165)):
    u = A(np.sin(np.radians(g)), -np.cos(np.radians(g)), 0); w = A(0, 0, ZP); DEDOS.append((w+u*.055+A(0, 0, .098), w+u*(.055+(c-.05)*.5)+A(0, 0, .110), w+u*c+A(0, 0, .146)))
CINZA = srgb('97938d')
def cor(V, F, N):
    cv = cavidade(V, F, N); k = mix(CINZA, srgb('6f6a67'), sm(-.6, 1.3, noise(V, 8)+.5*noise(V, 30))); k = mix(k, srgb('4d4559'), .6*np.exp(-(noise(V+1, 15)/.05)**2)*sm(-.2, .6, noise(V, 5))); k = mix(k, srgb('57363a'), .4*sm(.4, 1.4, noise(V+4, 12)))
    k = mix(k, srgb('1d1717'), sm(.0001, .0011, cv)*.8); return mix(k, srgb('cbc6bc'), sm(-.0001, -.0010, cv)*.4)
def modelo(q_):
    E.Q = q_; rng = np.random.default_rng(96); c = Cena(); c.lado = {}
    V, F, N = talhe(corpo, (-.22, -.62, .22), (.22, .42, .82), .0052); c.add('Corpo', V, F, cor(V, F, N), 'pele', N)
    V, F, N = talhe(cabeca, HC+A(-.11, -.13, -.15), HC+A(.11, .13, .19), .0026); q = loc(V); m = mir(q); k = cor(V, F, N); k = mix(k, srgb('130c0d'), sm(.006, -.002, orbita(m))*.95); k = mix(k, srgb('3a0f10'), sm(.012, -.001, boca(q))*.9); k = mix(k, 0*V+.002, sm(-.004, -.014, boca(q))); k = mix(k, srgb('1b1414'), .7*np.exp(-((m[:, 0]-.034)/.006)**2)*sm(.0, .06, q[:, 2])*(q[:, 1] < 0)); c.add('Cabeca', V, F, k, 'pele', N)
    for s in (1, -1):                               # olhos grandes de quem vive no escuro: a luz doi
        o = HC+A(.0335*s, -.0665, -.0105); V, F = bolota(o, np.eye(3), (.0205,)*3, (26, 18)); d = un(V-o); g = np.degrees(np.arccos(np.clip(d@un(A(-.10*s, -1, .04)), -1, 1))); k = mix(srgb('f6f3da')*np.ones_like(V), srgb('9a2a22'), .7*np.exp(-(noise(V, 200)/.12)**2)*sm(30, 60, g)); k = mix(k, srgb('d9d28a'), sm(31, 27, g)); k = mix(k, 0*V+.002, sm(7, 4.5, g)); c.add('Olho', V, F, k, 'olho', d)
    for n, z0, sg in (('DentesC', -.052, 1), ('DentesM', -.113, -1)):
        L = []; K = []
        for i in range(11):
            u = (i-5)/5.; h = rng.uniform(.010, .017)*(1.5 if i in (2, 8) else 1); p0 = A(.027*u, -.092+.030*u*u, z0-sg*h*.5); V, F = bolota(HC+p0*A(1, 1, -1), rot('y', rng.normal()*7), (.0026, .0024, h*.62), (7, 5), .75); L.append((V, F)); K.append(mix(srgb('cbbd92')*rng.uniform(.7, 1.05)*np.ones_like(V), srgb('56361e'), .6*rng.random()))
        c.add(n, *join(L), np.concatenate(K), 'dente')
    # capacete de obra, amarelo gasto, e a lanterna que morreu em 1996
    def casco(p): q = loc(p)-A(0, .008, .052); d = ell(q, (0, 0, 0), (.093, .118, .082)); d = smax(d, -ell(q, (0, 0, -.004), (.087, .112, .077)), .003); d = smax(d, -.002-q[..., 2], .002); d = smin(d, smax(np.abs(q[..., 2]+.001)-.0035, np.maximum(ell(q, (0, -.012, 0), (.101, .142, .05)), -ell(q, (0, 0, 0), (.086, .111, .2))), .002), .006); return smin(d, smax(np.abs(q[..., 0])-.011, ell(q, (0, 0, 0), (.1, .124, .089)), .004) if False else d, .004)
    V, F, N = talhe(casco, HC+A(-.12, -.17, -.155), HC+A(.12, .15, -.03), .0034); k = mix(srgb('d79a12'), srgb('8d5a0c'), sm(-.4, 1.4, noise(V, 14))); k = mix(k, srgb('2a211a'), .85*sm(.55, 1.0, noise(V+3, 20)+.4*noise(V, 70))); c.add('Capacete', V, F, k, 'plastico', N)
    V, F = bolota(HC+A(0, -.124, -.090), rot('x', 90), (.024, .024, .016), (16, 8), .6); c.add('Farol', V, F, mix(srgb('2b2b2e')*np.ones_like(V), srgb('8b8a80'), sm(-.0125, -.0150, V[:, 1]-HC[1]+.124)), 'metal')
    m_ = [HC+A(s*x, y, z) for s, x, y, z in ((1, .084, -.01, -.055), (1, .080, -.022, .03), (1, .046, -.05, .115), (-1, 0, -.062, .134), (-1, .046, -.05, .115), (-1, .080, -.022, .03), (-1, .084, -.01, -.055))]; c.add('Jugular', *tube(m_, .0045, 6), srgb('1c1a18'), 'couro')
    # colete refletivo em farrapos
    def colete(p):
        q = mir(p); d = np.abs(tronco(p)-.011)-.0035; y = p[..., 1]; d = smax(d, y-.075-.02*np.sin(p[..., 0]*60)-.012*noise(p, 16), .003); d = smax(d, -.315-y, .003); d = smax(d, -(np.hypot(y+.20, p[..., 2]-.69)-.078)+9*np.maximum(.075-q[..., 0], 0), .003); return smax(d, .016-q[..., 0]+9*np.maximum(p[..., 2]-.62, 0), .003)
    V, F, N = talhe(colete, (-.20, -.36, .47), (.20, .13, .80), .0050); y = V[:, 1]; k = mix(srgb('d2500f'), srgb('74290c'), sm(-.5, 1.3, noise(V, 10)+.4*noise(V, 45))); fa = (np.abs(y+.13) < .020)|(np.abs(np.abs(V[:, 0])-.075) < .013)&(y > -.29); k = mix(k, srgb('c9cbb4'), fa*.85); k = mix(k, srgb('1d1412'), .8*sm(.5, 1.1, noise(V+6, 13))); c.add('Colete', V, F, k, 'tecido', N)
    t = np.linspace(0, 2*np.pi, 25); ci = [A(.122*np.cos(a), .235, .660+.078*np.sin(a)) for a in t]; c.add('Cinto', *tube(ci, .011, 6), srgb('3a2a1c'), 'couro')
    co = [A(.10+.02*np.sin(3*u), .245+.02*u, .60-.62*u+.03*np.sin(5*u)) for u in np.linspace(0, 1, 14)]; V, F = tube(co, .0075, 7); c.add('Corda', V, F, mix(srgb('8d7a4c'), srgb('4d4128'), (np.sin(V[:, 2]*400+V[:, 0]*300) > 0)*.7), 'tecido')
    V, F, N = talhe(lambda p: membro(p, 0), (-.26, -.27, ZB-.08), (.26, .12, TETO+.01), .0062); k0 = cor(V, F, N); z = V[:, 2]; k0 = mix(k0, srgb('15110f'), .85*sm(ZP-.35, ZP+.10, z+.10*noise(V, 12)))
    U = []; UK = []
    for a, b, t_ in DEDOS: d = un(t_-b); u_, f_ = tube([t_-d*.012+A(0, 0, .002), t_+d*.012+A(0, 0, .004), t_+d*.034-A(0, 0, .010)], [.0068, .0050, .0006], 6); U.append((u_, f_))
    UV, UF = join(U)
    for n, (x, y, s, fr) in MEM.items():
        e = A(s, -fr, 1); inv = s*-fr < 0; Vk, Uk = V*e+A(x, y, 0), UV*e+A(x, y, 0); fl = lambda f: f[:, ::-1] if inv else f; c.add('Membro'+n, Vk, fl(F), k0, 'pele', N*e); c.add('Unhas'+n, Uk, fl(UF), srgb('2a2119'), 'dente')
    return c
# ---- esqueleto
def ossos():
    B = dict(raiz=(None, O, (0, 0, .1)), corpo=('raiz', (0, .05, .64), (0, .05, .74)), peito=('corpo', (0, .04, .665), (0, -.30, .63)), quadril=('corpo', (0, .10, .665), (0, .34, .66)))
    pai = 'peito'
    for i in range(3): B['pescoco%d' % (i+1)] = (pai, PES[i], PES[i+1]); pai = 'pescoco%d' % (i+1)
    B['cabeca'] = (pai, PES[3], tuple(HC-A(0, 0, .1))); B['mandibula'] = ('cabeca', tuple(HC+A(0, -.010, .040)), tuple(HC+A(0, -.08, .13)))
    for n, (x, y, s, fr) in MEM.items(): B['a'+n] = ('peito' if fr < 0 else 'quadril', (x, y, ZB), (x, y, ZJ)); B['b'+n] = ('a'+n, (x, y, ZJ), (x, y, ZP)); B['m'+n] = ('b'+n, (x, y, ZP), (x, y+fr*.1, ZP+.1)); B['d'+n] = ('m'+n, (x, y+fr*.05, ZP+.098), (x, y+fr*.2, ZP+.14))
    return B
def pesos(c, B):
    nm = list(B); ix = {n: i for i, n in enumerate(nm)}; o = []; dono = dict(Olho='cabeca', DentesC='cabeca', DentesM='mandibula', Capacete='cabeca', Farol='cabeca', Jugular='cabeca', Cinto='quadril', Corda='quadril')
    for nome, V, *_ in c.p:
        W = np.zeros((len(V), len(nm)), np.float32); x, y, z = V.T
        def bota(n, w): W[:, ix[n]] += w
        if nome in dono: bota(dono[nome], 1)
        elif nome in ('Corpo', 'Colete', 'Cabeca'):
            cad = ['peito', 'pescoco1', 'pescoco2', 'pescoco3']; D = np.stack([np.maximum(cone(V, B[n][1], B[n][2], 0, 0)*(.62 if n == 'peito' else 1), .002) for n in cad], 1)**-4.; D /= D.sum(1, keepdims=True); q = loc(V)
            h = sm(.018, -.004, cranio(q))*(nome == 'Cabeca'); t = sm(-.02, .20, y)*(nome != 'Cabeca'); j = h*sm(-.070, -.088, q[:, 2]-.5*np.maximum(q[:, 1]+.03, 0))*sm(.02, -.01, q[:, 1])
            if nome == 'Colete': D[:] = 0; D[:, 0] = 1
            for i, n in enumerate(cad): bota(n, D[:, i]*(1-h)*(1-t))
            bota('quadril', t*(1-h)); bota('cabeca', h-j); bota('mandibula', j)
        else:
            n = nome[-2:]; X, Y, s, fr = MEM[n]; b = sm(ZB+.01, ZB+.13, z); f = sm(ZJ-.055, ZJ+.055, z); h = sm(ZP-.03, ZP+.03, z); r = sm(.045, .075, np.hypot(x-X, y-Y))*sm(ZP+.03, ZP+.07, z)
            if nome.startswith('Unhas'): r = r*0+1.; h = r; f = r; b = r
            bota('peito' if fr < 0 else 'quadril', 1-b); bota('a'+n, b-f); bota('b'+n, f-h); bota('m'+n, h-r); bota('d'+n, r)
        W = np.maximum(W, 0); o.append(W/W.sum(1, keepdims=True))
    return o
# ---- movimento
def estica(P, B, n, alvo, polo, giro=0, dedos=0, mao=None):
    """punho em alvo, cotovelo para polo; a mao fica espalmada no teto"""
    x, y, s, fr = MEM[n]; M = matrizes(B, P)[list(B).index('peito' if fr < 0 else 'quadril')]; R = M[:3, :3]; h = (M@np.r_[B['a'+n][1], 1])[:3]; d = A(*alvo)-h; r = np.clip(ln(d), .25, 2*L1*.999); d = un(d); f = A(*polo); f = un(f-(f@d)*d)
    c = r/(2*L1); j = h+L1*(c*d+np.sqrt(1-c*c)*f); w = h+r*d; q = lambda a, b: (lambda e, g: np.stack([e, g, np.cross(e, g)], 1))(un(a), un(b-(b@un(a))*un(a))); ref = q(A(0, 0, 1), A(s, 0, 0))
    G1 = q(j-h, f)@ref.T; G2 = q(w-j, f)@ref.T; P['a'+n] = (R.T@G1, O); P['b'+n] = (G1.T@G2, O); P['m'+n] = (G2.T@(rot('z', giro) if mao is None else mao), O); P['d'+n] = X_(-fr*dedos)
ALTO = 2.13                                          # quanto o corpo sobe do repouso ate ficar colado no teto
def base(dz, pit=0, rol=0, yaw=0, nuca=0, cab=(0, 0, 0), queixo=0, dx=0):
    return dict(corpo=(rot('z', yaw)@rot('y', rol)@rot('x', pit), (dx, 0, dz)), pescoco1=X_(nuca), pescoco2=X_(nuca*.6), pescoco3=X_(nuca*.3), cabeca=R_(*cab), mandibula=X_(-queixo))
PONTOS = dict(FE=(.52, -.80), FD=(-.52, -.80), TE=(.56, .78), TD=(-.56, .78))
def agarra(P, B, r=1., t={}, desce=.12):
    for n, (x, y) in PONTOS.items(): s = MEM[n][2]; fr = MEM[n][3]; dy, l = t.get(n, (0, 0)); estica(P, B, n, (x*r, y*r+dy, ZP-l*desce), (s, .25*fr, -.12), s*fr*22, -25*l)
def parado(B, f, n=90):                              # nada se mexe, menos a cabeca, que procura
    w = 2*np.pi*f/n; t = [0, 20, 26, 48, 53, 70, 78, n]; g = lambda *v: float(np.interp(f, t, v)); P = base(ALTO+.012*np.sin(w), -4, 1.2*np.sin(w), 0, -6+2*np.sin(w), (g(4, 4, 10, 10, -6, -6, 4, 4), g(0, 0, 16, 16, -12, -12, 0, 0), g(10, 10, -52, -52, 58, 58, 10, 10)), 6+3*np.sin(3*w)); agarra(P, B); return P, O
def andar(B, f, n=NP):
    t = f/n; w = 2*np.pi*t; L = VEL*n/FPS*AP/2; T = {}
    for m, a in (('FE', 0), ('TD', .07), ('FD', .5), ('TE', .57)):
        q = (t+a) % 1; k = q/AP; T[m] = (L*(2*k-1), 0) if k < 1 else (lambda k: (L*(1-2*k*k*(3-2*k)), np.sin(np.pi*k)))((q-AP)/(1-AP))
    P = base(ALTO-.03+.02*np.cos(2*w), -5, 4*np.sin(w), 9*np.sin(w), -16, (-14, 5*np.sin(w+1), -9*np.sin(w)), 8); agarra(P, B, 1, T, .16); return P, O
def descer(B, f, n=105):                             # tres solavancos, um para cada vez que voce achou que era o cano
    K = [0, 12, 20, 40, 50, 74, 90, n]; g = lambda *v: float(np.interp(f, K, v)); d = g(0, .06, .30, .33, .62, .65, .97, 1); tre = np.sin(f*1.9)*g(0, .3, 1, .2, 1, .2, 1, .3)
    P = base(ALTO*(1-d), -4+6*d+.5*tre, 1.2*tre, 0, -6+4*d, (4-2*d, g(0, 0, 8, 14, -10, -16, 4, 0), g(0, 0, -20, -34, 26, 34, 6, 0)), g(4, 4, 6, 4, 8, 8, 26, 34)); agarra(P, B, 1-.62*d); return P, O
def agarrar(B, f, n=36):
    K = [0, 5, 9, 14, 22, n]; g = lambda *v: float(np.interp(f, K, v)); up = g(0, .0, -.04, .02, .55, 1.25); P = base(up, 2+g(0, -10, 14, 10, 4, 0), 0, 0, g(-2, -14, 16, 10, 0, -6), (g(2, -18, 16, 6, 0, 0), 0, 0), g(34, 44, 8, 10, 30, 20)); agarra(P, B, .38)
    for n_, s in (('FE', 1), ('FD', -1)):
        m = np.array([np.interp(f, K, v) for v in zip((s*.20, -.30, ZP), (s*.62, -1.05, 1.15), (s*.20, -.62, -.10), (s*.13, -.56, -.05), (s*.13, -.52, .42), (s*.14, -.50, 1.10))]); e = g(0, .6, 1, 1, 1, 1); estica(P, B, n_, m, (s, -.5*e, .25*e-.12), 0, g(0, -20, 45, 60, 60, 60), rot('x', -150*e)@rot('z', -s*22*(1-e)))
    return P, O
def clipes(B): laco = lambda g, n: [g(B, k % n) for k in range(n+1)]; return [('Parado', FPS, laco(parado, 90), 'LINEAR'), ('Andar', FPS, laco(andar, NP), 'LINEAR'), ('Descer', FPS, [descer(B, f) for f in range(106)], 'LINEAR'), ('Agarrar', FPS, [agarrar(B, f) for f in range(37)], 'LINEAR')]
if __name__ == '__main__': c = modelo(float(sys.argv[2])); B = ossos(); c, W = juntar(c, pesos(c, B)); pele(sys.argv[1], 'Pendurado', c, W, B, clipes(B))
