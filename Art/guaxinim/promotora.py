"""A Promotora: quarenta anos oferecendo amostra. 1,77 m, frente em -Y.  python3 promotora.py saida.glb qualidade
O sorriso ja vem rasgado de orelha a orelha: o que esta abaixo da mordida e do osso 'mandibula', e a goela e os fiapos da bochecha esticam entre os dois."""
import sys
from guaxinim import *
import escultura as E
from esqueleto import matrizes, posar, membro
from exportar_fiscal import pele
from manequim import folha, estampa, talhe, alcanca, garra, juntar
FPS, VEL, NP, AP = 30, .90, 20, .62                # m/s da marcha, quadros do ciclo, fracao apoiada
O = (0, 0, 0); X_ = lambda a: (rot('x', a), O); LADOS = ((1, 'E'), (-1, 'D'))
OM, CO, PU = A(.158, .008, 1.335), A(.200, .022, 1.030), A(.222, -.004, .728)                 # bracos compridos demais: os dedos passam do joelho
QU, JO, TO = A(.074, .006, .90), A(.062, -.008, .515), A(.055, .034, .135)
HC = A(0, -.014, 1.605); YC, TM = .012, 1.50; NUCA, BASE = 1.505, 1.362                       # centro da cabeca; eixo e abertura do sorriso; pescoco longo
# ---- cabeca
def polar(q): return np.arctan2(q[..., 0], -(q[..., 1]-YC)), np.hypot(q[..., 0], q[..., 1]-YC)
def linha(t): return -.0605+.054*np.minimum(np.abs(t)/TM, 1.25)**2.1                         # altura da mordida: sobe ate a orelha
def labio(t): return .0100*np.sqrt(np.clip(1-(np.abs(t)/TM)**5, 0, 1))
def cranio(q):
    m = mir(q); d = ell(q, (0, .014, .032), (.0695, .090, .088)); d = smin(d, ell(q, (0, -.024, -.034), (.052, .059, .072)), .045); d = smin(d, path(m, [(.053, .010, -.040), (.037, -.042, -.086), (0, -.066, -.099)], [.012, .0115, .0135], .02), .03)
    d = smin(d, ell(m, (.045, -.056, -.003), (.017, .019, .0125), rot('y', 18)), .022); d = smax(d, -ell(m, (.068, -.056, -.044), (.014, .032, .022)), .026)          # maca alta, bochecha chupada
    d = smin(d, path(m, [(.007, -.080, .036), (.030, -.074, .041), (.054, -.050, .033)], [.005, .007, .007], .01), .018); d = smin(d, cone(q, (0, -.082, .026), (0, -.106, -.013), .0048, .0066), .013)
    d = smin(d, ell(m, (.0075, -.096, -.018), (.0058, .0085, .0052)), .006); d = smax(d, -ell(m, (.0052, -.101, -.0245), (.0026, .009, .0042)), .002)
    return smin(d, smax(ell(m, (.0735, .020, -.002), (.0075, .020, .031), rot('x', -12)), -ell(m, (.082, .012, .002), (.007, .012, .019)), .003), .008)              # orelha
def orbita(m): return ell(m, (.0300, -.082, .013), (.0172, .034, .0142), rot('y', 10))
def boca(q, d0): t, r = polar(q); return smax(np.maximum(np.abs(q[..., 2]-linha(t))-labio(t), (np.abs(t)-TM)*.07)*.8, -(d0+.030), .003)
def pescoco(p):
    m = mir(p); d = path(p, [(0, .014, 1.33), (0, .012, 1.42), (0, .008, 1.53)], [.040, .0325, .036], .03); d = smin(d, cone(m, (.012, -.030, 1.362), (.043, .010, 1.548), .0075, .009), .009)   # tendoes repuxados
    d = smin(d, ell(p, (0, -.024, 1.450), (.0105, .012, .016)), .012); d = smin(d, cone(m, (.018, -.035, 1.352), (.13, .0, 1.362), .009, .009), .015); d = d-.0006*np.sin(p[..., 2]*260+noise(p, 9)*3)*sm(.03, -.03, p[..., 1])*np.exp(-((p[..., 2]-1.44)/.05)**2)
    return smin(d, smax(tronco(p)+.003, 1.31-p[..., 2], .004), .035)
def pele_(p):
    q = p-HC; m = mir(q); d0 = cranio(q); t, r = polar(q); a = np.abs(q[..., 2]-linha(t))-labio(t); d = smin(d0, pescoco(p), .022)
    puxa = np.sin(q[..., 2]*330-np.abs(t)*7+noise(p, 26)*1.8)*sm(.55, 1.15, np.abs(t))*sm(1.75, 1.35, np.abs(t))*np.exp(-(a/.022)**2); d = d-.0011*puxa                       # pele esticada em pregas ate o rasgo
    d = smin(d, np.where(np.abs(t) < TM, np.hypot(d0+.0005, a-.0028)-.0030, 9), .004); d = smax(d, -boca(q, d0), .0022); d = smax(d, -orbita(m), .005); d = d-.0016*np.exp(-((orbita(m)-.0055)/.0028)**2)-.0008*np.exp(-((orbita(m)-.012)/.002)**2)
    return smax(d-.0005*noise(p, 48)-.0003*noise(p, 120), 1.315-p[..., 2], .003)
def casco(t, z, fundo):                            # ponto a `fundo` metros sob a pele, na direcao t e altura z (local)
    r = np.full(np.shape(t), .13, np.float32); u = np.stack([np.sin(t), -np.cos(t), 0*r], -1); c = A(0, YC, 0)
    for _ in range(60): r = r-.7*(cranio(c+u*r[..., None]+A(0, 0, 1)*np.asarray(z)[..., None])+fundo)
    return HC+c+u*r[..., None]+A(0, 0, 1)*np.asarray(z)[..., None], u
def bolota(o, R, r, n=(10, 7), e=1.):               # superelipsoide barato
    a = np.linspace(0, 2*np.pi, n[0], endpoint=False); b = np.linspace(-np.pi/2, np.pi/2, n[1]+2)[1:-1]; f = lambda x: np.sign(x)*np.abs(x)**e
    S = np.stack([f(np.cos(b))[:, None]*f(np.cos(a)), f(np.cos(b))[:, None]*f(np.sin(a)), np.repeat(f(np.sin(b))[:, None], n[0], 1)], -1).reshape(-1, 3); S = np.r_[S, A(0, 0, -1)[None], A(0, 0, 1)[None]]; F = []; k = len(S)-2; j = np.arange(n[0]); g = (j+1) % n[0]
    for i in range(n[1]-1): F += [np.c_[i*n[0]+j, i*n[0]+g, i*n[0]+n[0]+g], np.c_[i*n[0]+j, i*n[0]+n[0]+g, i*n[0]+n[0]+j]]
    e_ = (n[1]-1)*n[0]; F += [np.c_[0*j+k, g, j], np.c_[0*j+k+1, e_+j, e_+g]]; return (S*A(*r)@np.asarray(R).T+o).astype(np.float32), np.concatenate(F)
def grade(P, N, esp=0):                             # malha de uma grade [linha, coluna, 3]; esp>0 da avesso
    b, a = P.shape[:2]; i = np.arange((b-1)*a).reshape(b-1, a)[:, :-1].ravel(); F = np.r_[np.c_[i, i+1, i+a+1], np.c_[i, i+a+1, i+a]]; V = P.reshape(-1, 3).astype(np.float32); N = N.reshape(-1, 3).astype(np.float32)
    g = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]); F = F if (g*N[F[:, 0]]).sum() > 0 else F[:, ::-1]
    if not esp: return V, F, N
    n = len(V); e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); k = e[:, 0].astype(np.int64)*n+e[:, 1]; b = e[~np.isin(k, e[:, 1].astype(np.int64)*n+e[:, 0])]; return np.r_[V, V-N*esp], np.r_[F, F[:, ::-1]+n, np.c_[b[:, 1], b[:, 0], b[:, 0]+n], np.c_[b[:, 1], b[:, 0]+n, b[:, 1]+n]], np.r_[N, -N]
# ---- corpo e roupa
def tronco(p):
    q = mir(p); d = ell(p, (0, .006, 1.250), (.108, .076, .135)); d = smin(d, cone(q, (.04, .008, 1.338), (.132, .010, 1.330), .040, .038), .05); d = smin(d, ell(q, (.050, -.052, 1.225), (.043, .034, .046)), .045)
    d = smin(d, ell(p, (0, .012, 1.07), (.078, .058, .12)), .06); return smin(d, ell(p, (0, .014, .92), (.124, .092, .10)), .06)
def blusa(p):
    q = mir(p); d = smin(tronco(p)-.007, path(q, [OM+A(-.01, 0, .004), OM*.62+CO*.38, OM*.52+CO*.48], [.046, .050, .042], .02), .03); fo = q-OM; return d-.0022*noise(p*A(1, 1, .5), 26)-.0030*np.sin(np.arctan2(fo[..., 0], fo[..., 1])*9)*sm(.13, .19, q[..., 0])*sm(1.20, 1.25, p[..., 2])
def corte_blusa(p): q = mir(p); return np.maximum(np.maximum(1.026-p[..., 2], np.where(np.hypot(p[..., 0], p[..., 1]-.01) < .085, p[..., 2]-1.372, -1)), np.where(q[..., 0] > .125, 1.196-p[..., 2]+.10*(q[..., 0]-.18), -1))
def saia(p):
    x, y, z = p[..., 0], p[..., 1]-.012, p[..., 2]; K = [.44, .54, .80, .92, 1.0, 1.07]; a = np.interp(z, K, [.117, .119, .135, .137, .118, .094]); b = np.interp(z, K, [.099, .100, .106, .107, .092, .078])
    d = smax((np.hypot(x/a, y/b)-1)*b*.9, z-1.065, .03); v = noise(p*A(1, 1, .35), 15); return d-.0030*v-.0016*noise(p, 40)-.0035*np.sin(z*60+np.abs(x)*30+noise(p, 6)*2)*sm(.12, .03, np.abs(x))*np.exp(-((z-.84)/.05)**2)
def corte_saia(p): z = p[..., 2]; return np.maximum(np.maximum(z-1.045, .492+.004*noise(p, 14)-z), .01-np.where((p[..., 1] > 0)&(z < .62), np.abs(p[..., 0])*3-.02*(.62-z)/.13, 1))        # fenda atras
def vulto(p): return smin(blusa(p), saia(p), .012)
def corte_avental(p):
    x, y, z = np.abs(p[..., 0]), p[..., 1], p[..., 2]; r = np.maximum(np.maximum(x-np.interp(z, [.60, .66, .98, 1.06, 1.12, 1.27], [.070, .108, .122, .100, .088, .078]), z-1.270), .600+.6*np.maximum(x-.06, 0)**1.5+.006*np.sin(p[..., 0]*90)-z)
    al = np.maximum(np.abs(x-.066-.05*np.maximum(z-1.26, 0))-.0085, np.maximum(1.25-z, z-1.45)); return np.minimum(np.where(y < .02, np.minimum(r, al), al), np.abs(z-1.042)-.0125)
def perna(p):
    d = path(p, [QU*A(1, 1, 0)+A(0, 0, .66), JO*A(1, 1, 0)+A(0, .0, .555), JO, JO*.76+TO*.24+A(0, .016, 0), JO*.40+TO*.60+A(0, .006, 0), TO], [.048, .037, .033, .041, .0265, .0225], .03); d = smin(d, ell(p, JO+A(0, -.030, .004), (.020, .014, .026)), .02); return smax(smin(d, pe(p), .02), vao(p[..., 1])-.011-p[..., 2], .003)       # o pe some dentro do sapato
def vao(y): return np.interp(y, [-.10, -.062, .0, .05, .09], [.034, .034, .060, .104, .132])        # boca do sapato
def pe(p): d = path(p, [TO, (.055, -.020, .082), (.057, -.076, .032), (.058, -.128, .017)], [.024, .025, .0275, .0165], .03); return smin(d, ell(p, (.055, .052, .092), (.0215, .024, .034)), .025)
def sapato(p):
    y, z = p[..., 1], p[..., 2]; d = smax(np.abs(pe(p)-.0030)-.0026, z-vao(y), .003); s = np.interp(y, [-.15, -.07, .03, .08], [.004, .004, .054, .060])                # gaspea, sola, salto agulha
    d = smin(d, smax(smax(pe(p)-.0055, np.abs(z-s)-.0052, .002), -1-z, .002), .003); d = smin(d, path(p, [(.055, .058, .078), (.055, .066, .040), (.055, .066, .0)], [.0185, .0085, .0062], .01), .008); return smax(d, .0005-z, .001)
def dedos(l):                                      # quatro dedos (base, meio, ponta, raio) e o polegar; na esquerda, abertos embaixo da bandeja
    s = 1 if l == 'E' else -1; w = PU*A(s, 1, 1); a_ = .0125 if s > 0 else .0045; o = []
    for i in range(4): L = (.112, .127, .121, .098)[i]; a = w+A(.001*s, -.030+.0195*i, -.098); o.append((a, a+A(.004*s, (i-1.5)*a_*.6, -L*.48), a+A(-.004*s, (i-1.5)*a_*1.2, -L), .0083-.0008*(i == 3)))
    a = w+A(-.004*s, -.028, -.040); m = a+A(-.006*s, -.032, -.034); o.append((a, m, m+A(-.008*s, -.014, -.042), .0092)); return o
def mao(p, l):
    s = 1 if l == 'E' else -1; w = PU*A(s, 1, 1); D = dedos(l); d = smin(cone(p, w+A(0, 0, .02), w+A(0, 0, -.045), .0165, .020), box(p, w+A(0, -.001, -.068), (.0100, .0345, .033), .010), .026)
    for a, m, t, r in D[:4]: d = smin(d, path(p, [a+A(0, 0, .012), a, a*.5+m*.5, m, m*.5+t*.5, t], [r, r*1.16, r*.86, r*1.10, r*.80, r*.70], .004), .007); d = smin(d, cone(p, w+A(.007*s, .3*(a[1]-w[1]), -.02), a+A(.006*s, 0, 0), .0030, .0036), .006)      # nos dos dedos, tendoes
    a, m, t, r = D[4]; return smin(d, path(p, [w+A(-.004*s, -.014, -.022), a, m, m*.5+t*.5, t], [.013, .0128, r*1.05, r*.85, r*.75], .006), .014)
def braco(p, l):
    k = A(1 if l == 'E' else -1, 1, 1); o, c, w = OM*k, CO*k, PU*k; d = path(p, [o, o*.5+c*.5+A(0, -.004, 0), c+A(0, 0, .03), c, c*.72+w*.28, c*.3+w*.7, w], [.034, .030, .0245, .0255, .0285, .0205, .0165], .02); d = smin(d, sph(p, c+A(0, .013, .003), .0165), .012); d = smin(d, sph(p, w+A(.011*k[0], .006, .010), .0085), .008)
    for u in (-.010, .004): d = smin(d, cone(p, c*.6+w*.4+A(-.012*k[0], u, 0), w+A(-.012*k[0], u*.6, .0), .0045, .0035), .008)
    return smin(d, mao(p, l), .012)-.0005*noise(p, 60)
def unha(l):
    s = 1 if l == 'E' else -1; o = []
    for a, m, t, r in dedos(l): u = un(t-m); n = un(A(s, 0, 0)-(A(s, 0, 0)@u)*u) if abs(u[1]) < .6 else un(A(s*.6, -.8, 0)); R = np.stack([np.cross(u, n), n, u], 1); o.append(bolota(t+u*.007+n*r*.50, R, (r*.62, .0017, .0165), (8, 5)))
    return o
# ---- bandeja, no referencial da mao esquerda: a palma olha para -X, que vira o "em cima" da bandeja
BC = PU+A(-.0165, .002, -.128); BR = np.stack([A(0, 1, 0), A(0, 0, -1), A(-1, 0, 0)], 1); mesa = lambda v: np.asarray(v, np.float32)@BR.T+BC; RB = .168
def disco(perfil, n=72):                            # solido de revolucao: [(raio, altura)]
    t = np.linspace(0, 2*np.pi, n, endpoint=False); P = np.stack([np.stack([r*np.cos(t), r*np.sin(t), 0*t+z], -1) for r, z in perfil]); i = np.arange((len(perfil)-1)*n).reshape(-1, n); k = np.roll(i, -1, 1); F = np.r_[np.c_[i.ravel(), k.ravel(), k.ravel()+n], np.c_[i.ravel(), k.ravel()+n, i.ravel()+n]]; return P.reshape(-1, 3).astype(np.float32), F
GR = [A(.062*np.cos(a), .062*np.sin(a), .006) for a in (.5, 2.6, 4.7)]                        # tres grupos de amostra, um osso para cada
CINZA, ROXO, SANGUE = srgb('8f8b85'), srgb('5c4a55'), srgb('4a0d0c')
def cor_pele(V, F, N):
    """cinza de quem nao sai de baixo da lampada: manchas roxas, veias, dobras sujas"""
    cv = cavidade(V, F, N); k = mix(CINZA, srgb('7d776f'), sm(-.6, 1.4, noise(V, 9)+.5*noise(V, 34))); k = mix(k, ROXO, .45*sm(.3, 1.5, noise(V+3, 13)+.4*noise(V, 50))); k = mix(k, srgb('4a4658'), .55*np.exp(-(noise(V+1, 19)/.045)**2)*sm(-.2, .7, noise(V, 6)))
    k = mix(k, srgb('2c2222'), sm(.00012, .0011, cv)*.75); return mix(k, srgb('c4bdb0'), sm(-.0001, -.0009, cv)*.35)
def modelo(q_, rng=None):
    E.Q = q_; rng = rng or np.random.default_rng(40); c = Cena(); n1 = lambda x: max(4, int(round(x/q_**.7)))
    # cabeca e pescoco
    V, F, N = talhe(pele_, (-.17, -.13, 1.312), (.17, .125, 1.735), .0023); q = V-HC; m = mir(q); d0 = cranio(q); t, r = polar(q); a = np.abs(q[:, 2]-linha(t))-labio(t); at = np.abs(t); k = cor_pele(V, F, N); ob = orbita(m); fr = q[:, 1] < -.02
    k = mix(k, srgb('2f8a94'), .80*fr*np.exp(-(((m[:, 0]-.032)/.022)**2+((q[:, 2]-.0325)/.0095)**2)**2)*np.clip(.75+.35*noise(V, 60), 0, 1)); k = mix(k, srgb('8c3440'), .42*fr*np.exp(-(((m[:, 0]-.050)/.014)**2+((q[:, 2]+.006)/.010)**2)))                                      # sombra turquesa e blush de catalogo
    sob = .0405+.012*np.sin(np.clip((m[:, 0]-.008)/.050, 0, 1)*np.pi*.75); k = mix(k, srgb('1c0f0c'), .9*fr*np.exp(-((q[:, 2]-sob-.006)/.0017)**2)*sm(.010, .014, m[:, 0])*sm(.058, .050, m[:, 0]))                                                                               # sobrancelha a lapis
    k = mix(k, srgb('241417'), sm(.0034, -.001, ob)*.94); choro = np.exp(-((m[:, 0]-.031-.003*noise(V*A(1, 1, .2), 30))/.0050)**2)*sm(-.052, -.010, q[:, 2])*(q[:, 2] < .004)*fr; k = mix(k, srgb('151012'), np.clip(choro*(.75+.5*noise(V*A(1, 1, .25), 60)), 0, .85))              # rimel escorrido
    bat = srgb('6e0f14'); lab = sm(.0068, .0045, a+.0014*noise(V, 70))*(at < TM+.02)*(d0 > -.012); k = mix(k, bat, lab*.95); k = mix(k, bat*.9, .55*sm(.019, .003, a+.004*noise(V*A(1, 1, .5), 45))*sm(.5, 1.2, at)*(at < TM+.12)*(d0 > -.01)); k = mix(k, SANGUE*.45, sm(-.004, -.010, d0)*(at < TM+.1)*(a < .004)); k = mix(k, 0*V+.002, sm(-.018, -.026, d0)*(a < .003)*(at < TM)*1.)
    c.add('Cabeca', V, F, k, 'pele', N)
    for s in (1, -1):                               # olho pequeno demais para o buraco
        o = HC+A(.0290*s, -.0635, .0125); V, F = bolota(o, np.eye(3), (.0092,)*3, (n1(26), n1(18))); d = un(V-o); g = np.degrees(np.arccos(np.clip(d@un(A(-.05*s, -1, -.10)), -1, 1))); k = mix(srgb('f2efe6')*np.ones_like(V), srgb('8f1d1a'), .75*np.clip(sm(34, 95, g)+.5*np.exp(-(noise(V, 260)/.10)**2)*sm(24, 40, g), 0, 1)); k = mix(k, srgb('8f9a93'), sm(23, 20, g)); k = mix(k, 0*V+.002, sm(9, 6, g)); c.add('Olho', V, F, k, 'olho', d)
        L = []
        for i in range(9): u = -1+.25*i; b = HC+A(s*(.0305+.0165*u), -.0755+.010*u*u*(u*s*s > 0), .0135+.0165*np.sqrt(max(0, 1-u*u*.8))); L.append(tube([b, b+A(s*u*.003, -.006, .003), b+A(s*u*.007+rng.normal()*.0012, -.0095, .0095+rng.normal()*.0015)], [.0009, .0007, .0002], 4))
        c.add('Cilios', *join(L), srgb('0c0909'), 'couro')
        c.add('Brinco', *bolota(HC+A(.0785*s, .016, -.040), np.eye(3), (.0085,)*3, (12, 8)), srgb('8e1417'), 'plastico')
    # dentes: largos de gente, estreitos de tanto que tem
    ts = [0.]; pt = lambda x: casco(np.array([x]), linha(np.array([x])), .008)[0][0]
    while ts[-1] < TM*.955: ts.append(ts[-1]+.0061/max(.03, ln(pt(ts[-1]+.02)-pt(ts[-1]))/.02)*rng.uniform(.88, 1.1))
    ts = np.array(sorted([-x for x in ts[1:]]+ts)); dv = {1: [], -1: []}; dc = {1: [], -1: []}
    for fila, fundo, esc in ((0, .0070, 1.), (1, .0145, .72)):
        for lado in (1, -1):
            for x in ts+(0 if lado > 0 else .5*(ts[1]-ts[0])):
                if abs(x) > TM*.96 or rng.random() < .03+.10*fila: continue
                h = labio(np.array([x]))[0]; alto = (h+.0052)*rng.uniform(.94, 1.06)*(1 if fila == 0 else .8); z = linha(np.array([x]))+lado*(alto*.5+.0002+.002*fila); P, u = casco(np.array([x]), z, fundo+rng.normal()*.0005); R = np.stack([np.cross(A(0, 0, 1), u[0]), u[0], A(0, 0, 1)], 1)@rot('y', rng.normal()*4)@rot('x', rng.normal()*4)
                larg = .0061*.5*.98*esc; V, F = bolota(P[0], R, (larg, .0027, alto*.53), (10, 6) if fila == 0 else (7, 4), .62); g = sm(-.1, 1, (V[:, 2]-P[0][2])/(alto*.5)*lado); dv[lado].append((V, F)); dc[lado].append(mix(srgb('d6c9a6')*rng.uniform(.72, 1.06)*np.ones_like(V), srgb('6b4426'), g*.8))
    for lado, n in ((1, 'DentesC'), (-1, 'DentesM')): c.add(n, *join(dv[lado]), np.concatenate(dc[lado]), 'dente')
    tt = np.linspace(-TM*.97, TM*.97, 60)
    for lado, n in ((1, 'GengivaC'), (-1, 'GengivaM')): P, _ = casco(tt, linha(tt)+lado*(labio(tt)+.0030), .0095); c.add(n, *tube(list(P), .0046, 7), mix(srgb('5e1a1d'), srgb('2a0a0c'), .3), 'molhado')
    # goela: cortina de carne que fecha a boca por dentro e estica com o grito
    a_, b_ = n1(66), n1(22); T, U_ = np.meshgrid(np.linspace(-TM*.985, TM*.985, a_), np.linspace(-1, 1, b_)); H_ = labio(T)+.001; pr = .0215+.0022*np.sin(T*26+noise(np.stack([T, U_, 0*T], -1), 3)*2); P, u = casco(T.ravel(), (linha(T)+U_*H_).ravel(), pr.ravel()); P = P.reshape(b_, a_, 3)
    V, F, N = grade(P, u.reshape(b_, a_, 3)); tr = T.ravel(); ur = U_.ravel(); k = mix(srgb('651517'), srgb('2b0708'), sm(-.4, 1, np.sin(tr*26)+.5*noise(V, 60))); k = mix(k, 0*V+.0012, sm(.95, .45, np.hypot(tr/1.0, (ur+.05)/.95))); c.add('Goela', V, F, k, 'pele', N); c.goela = (ur+1)/2
    L = []; ks = []; c.fiapo = []                    # fiapos de bochecha entre o labio de cima e o de baixo; alguns ja arrebentaram
    for s in (1, -1):
        for i in range(11):
            x = s*rng.uniform(.66, .97)*TM; x2 = x+rng.normal()*.05; solto = i % 3 == 2; w = np.linspace(0, 1, 9); h = labio(np.array([x]))[0]+.0028; xs = np.clip(x+(x2-x)*w, -TM*.98, TM*.98); P, _ = casco(xs, linha(xs)+h*(2*w-1), .0012+.0024*np.sin(np.pi*w)); rr = rng.uniform(.0013, .0030)*(1-.62*np.sin(np.pi*w)); V, F = tube(list(P), rr, 6)
            v = np.r_[np.repeat(w, 6), 0, 1]; c.fiapo.append(np.round(v) if solto else v); L.append((V, F)); ks.append(mix(srgb('8a3a38'), srgb('4b1012'), np.sin(np.pi*v)))
    c.add('Fiapos', *join(L), np.concatenate(ks), 'molhado'); c.fiapo = np.concatenate(c.fiapo)
    lz = HC+A(0, .010, -.0665); V, F = sculpt(lambda p: ell(p, lz+A(0, -.046, -.001), (.022, .026, .0058))+.0025*np.exp(-(p[..., 0]/.003)**2)-.0008*noise(p, 90), lz-A(.03, .085, .012), lz+A(.03, -.005, .012), .0026); c.add('Lingua', V, F, mix(srgb('6d2326'), srgb('2e0b12'), sm(-.4, 1, noise(V, 50))), 'molhado')
    # cabelo: capacete de laque
    def cabelo(p):
        q = p-HC; m = mir(q); d = ell(q, (0, .024, .040), (.0785, .094, .090)); d = smin(d, ell(q, (0, .034, .098), (.071, .080, .066)), .03); d = smin(d, path(m, [(.066, .044, .030), (.074, .050, -.020), (.081, .048, -.052), (.098, .038, -.074), (.114, .030, -.066), (.118, .028, -.050)], [.030, .027, .022, .0155, .010, .004], .02), .025); d = smin(d, path(m, [(0, .094, .030), (0, .096, -.030), (0, .104, -.060), (0, .124, -.078), (0, .137, -.066)], [.040, .036, .024, .013, .005], .02), .03); d = smin(d, path(m, [(.040, .082, .02), (.044, .084, -.034), (.050, .090, -.058), (.063, .103, -.078), (.072, .114, -.064)], [.036, .032, .023, .013, .005], .02), .03); an = np.arctan2(q[..., 0], -(q[..., 1]-.02)); s = np.sin(an*34+q[..., 2]*70*np.sign(q[..., 0])+noise(p, 12)*2.4); d = d-.0016*s-(.0006+.0016*sm(.0, -.04, q[..., 2]))*np.sin(an*97+q[..., 2]*90+noise(p, 20)*1.5)
        d = smax(d, -ell(m, (0, -.092, .000), (.064, .072, .078)), .006); d = smax(d, -np.where(q[..., 1] < .03, q[..., 2]+.030-.45*np.maximum(-q[..., 1]+.02, 0)+2*np.maximum(q[..., 1]-.012, 0), 1), .006); d = smax(d, -ell(m, (.076, .012, -.004), (.020, .027, .036)), .005); f = np.abs(noise(p*A(1, 1, .6)+4, 14)); return smin(d+.0025*np.exp(-(f/.05)**2)*sm(.03, .09, q[..., 2]), ell(m, (.0690, -.026, .012), (.0065, .012, .030), rot('x', 12))-.0009*np.sin(q[..., 1]*900), .006)
    V, F, N = talhe(cabelo, HC+A(-.126, -.10, -.105), HC+A(.126, .150, .18), .0034); q = V-HC; an = np.arctan2(q[:, 0], -(q[:, 1]-.02)); s = np.sin(an*34+q[:, 2]*70*np.sign(q[:, 0])+noise(V, 12)*2.4); s = np.maximum(s, np.sin(an*97+q[:, 2]*90+noise(V, 20)*1.5)*sm(.0, -.04, q[:, 2])); k = mix(srgb('2b1310'), srgb('5e2a1c'), sm(-.2, 1, s)*.8); k = mix(k, srgb('8d877c'), .7*sm(.03, .0, q[:, 2]-.02)*sm(.015, -.01, q[:, 1])*sm(.1, .8, noise(V*A(3, 3, .5), 30))); c.add('Cabelo', V, F, k, 'couro', N)
    c.add('Grampos', *join([tube([HC+A(x, y, z), HC+A(x+dx, y+.012, z+.012), HC+A(x+2*dx, y+.02, z+.026)], .0011, 5) for x, y, z, dx in ((.074, .020, .078, .001), (-.071, .040, .092, .001), (-.0745, .004, .070, .002))]), srgb('8d8f92'), 'metal')
    # viseira de papelao: tira grampeada e aba mole
    RV = (rot('y', -5)@rot('x', 7)).astype(np.float32); Hv = HC+A(0, .010, .0715); an, v = np.meshgrid(np.linspace(-np.pi, np.pi, n1(110)), np.linspace(0, 1, 7)); alt = .020+.020*np.exp(-(an/.85)**2); rx, ry = .0850+.004*v, .0985+.004*v; u = np.stack([np.sin(an), -np.cos(an), 0*an], -1); P = np.stack([rx*u[..., 0], ry*u[..., 1], v*alt-.004], -1)
    V, F, N = grade(P@RV.T+Hv, u@RV.T, .0022); papel = lambda V: mix(mix(srgb('a98553'), srgb('7a5a34'), sm(-.6, 1.2, noise(V, 13))), srgb('5a3d22'), .5*(np.sin(V[:, 0]*1500) > .8)); k = papel(V); vv = np.r_[v.ravel(), v.ravel()]; k = mix(k, srgb('8c1a1a'), ((vv < .12)|(vv > .88))*.9); c.add('Viseira', V, F, k, 'papel', N)
    an, v = np.meshgrid(np.linspace(-1.22, 1.22, n1(54)), np.linspace(0, 1, n1(12))); u = np.stack([np.sin(an), -np.cos(an), 0*an], -1); sai = .062*np.cos(an/1.22*np.pi/2)**.6*v; P = np.stack([(.0852+sai)*u[..., 0], (.0987+sai)*u[..., 1], -.004-.10*sai+.003*np.sin(an*5+1)*v], -1); V, F, N = grade(P@RV.T+Hv, np.broadcast_to(A(0, -.12, 1), P.shape)@RV.T, .0022)
    k = papel(V); vv = np.r_[v.ravel(), v.ravel()]; k = mix(k, srgb('8c1a1a'), (vv > .90)*.85); k = mix(k, srgb('3a2414'), .7*sm(.4, 1.1, noise(V+7, 24))); c.add('Aba', V, F, k, 'papel', N)
    a_, b_ = n1(170), n1(40); an, v = np.meshgrid(np.linspace(-.66, .66, a_), np.linspace(0, 1, b_)); u = np.stack([np.sin(an), -np.cos(an), 0*an], -1); zz = .0015+.027*v; f_ = zz/.040; P = np.stack([(.0850+.004*f_+.0008)*u[..., 0], (.0985+.004*f_+.0008)*u[..., 1], zz-.0005], -1); V, F, N = grade(P@RV.T+Hv, u@RV.T); Q_ = np.stack([an.ravel(), 0*an.ravel()-1, v.ravel()], -1).astype(np.float32); T_ = estampa(Q_, 'GRÁTIS!', 0, .5, 1.24); T_ = T_*np.clip(1.05-.6*sm(.8, 1.8, noise(V, 260)), 0, 1); c.add('LetraViseira', V, F, mix(mix(srgb('d8c9a4'), srgb('a8905f'), sm(-.3, 1.4, noise(V, 22))), srgb('8c1a1a'), T_), 'papel', N)
    # roupa
    V, F, N = folha(blusa, corte_blusa, (-.27, -.13, .98), (.27, .13, 1.41), .0056, .003); m = mir(V); th = np.arctan2(V[:, 0], -(V[:, 1]-.01)); mg = m[:, 0]-.148; fx = np.where(mg > 0, np.arctan2(V[:, 1]-.010, m[:, 0]-.158-.042*np.clip((1.335-V[:, 2])/.305, 0, 1))*.048, V[:, 0]); li = np.sin(fx*2*np.pi/.0215); br, vm = srgb('cfc7b6'), srgb('8f1b1c'); k = mix(mix(br, srgb('a59a84'), sm(-.4, 1.4, noise(V, 10))), vm, sm(-.12, .12, li)); suor = np.exp(-(((m[:, 0]-.135)/.045)**2+((V[:, 2]-1.26)/.055)**2)); k = mix(k, k*srgb('b59a58')*1.4, .8*sm(.25, .6, suor+.12*noise(V, 20))); punho = np.abs(V[:, 2]-1.205-.10*(m[:, 0]-.18)) < .009; k = mix(k, br, (punho&(m[:, 0] > .13))*1.); c.add('Blusa', V, F, k, 'tecido', N)
    def gola(p): q = mir(p); r = np.hypot(p[..., 0], (p[..., 1]-.012)); z = p[..., 2]; e = np.abs(r-(.0445+.35*np.maximum(1.392-z, 0)))-.0022; d = smax(e*.9, np.maximum(z-1.394, 1.366-z+.25*np.minimum(p[..., 1]+.02, 0)*(q[..., 0] > .012)-.02*(q[..., 0] > .012)*(p[..., 1] < 0)), .003); return smax(d, .004-np.where(p[..., 1] < 0, q[..., 0], 1), .002)
    V, F, N = talhe(gola, (-.075, -.075, 1.33), (.075, .085, 1.40), .0034); c.add('Gola', V, F, mix(br, srgb('8f8468'), sm(-.4, 1.2, noise(V, 26))), 'tecido', N)
    def laco(p): q = mir(p)-A(0, -.056, 1.358); d = ell(q, (.024, .0, .002), (.021, .009, .0135), rot('y', -14)); d = d+.0022*np.sin(q[..., 2]*520+q[..., 0]*160)*sm(.006, .02, q[..., 0]); d = smin(d, ell(q, (0, -.003, 0), (.0075, .009, .0085)), .003); return smin(d, box(q, (.013, .002, -.030), (.0075, .0022, .022), .002, rot('y', -16)), .004)
    V, F, N = talhe(laco, (-.055, -.075, 1.30), (.055, -.038, 1.385), .0028); c.add('Laco', V, F, mix(srgb('7c1416'), srgb('4c0d10'), sm(-.4, 1, noise(V, 40))), 'tecido', N)
    V, F, N = folha(saia, corte_saia, (-.16, -.12, .47), (.16, .14, 1.07), .0066, .0035); k = mix(srgb('7e1819'), srgb('561012'), sm(-.6, 1.2, noise(V, 8))); k = mix(k, srgb('2a0d0c'), .7*sm(.62, .50, V[:, 2]+.03*noise(V, 16))); k = mix(k, srgb('c9bfae'), (np.abs(V[:, 2]-.512-.004*noise(V, 14)) < .0045)*.8); c.add('Saia', V, F, k, 'tecido', N)
    solido = lambda p: vulto(p)-.0052-.0010*noise(p, 24)
    V, F, N = folha(solido, corte_avental, (-.17, -.15, .57), (.17, .14, 1.42), .0054, .0032); z = V[:, 2]; k = mix(srgb('d8d1c0'), srgb('a89c82'), sm(-.5, 1.4, noise(V, 9)+.5*noise(V, 40))); cc = corte_avental(V); k = mix(k, srgb('8f1b1c'), ((cc > -.0105)&(z < 1.262))*.95); gord = sm(.35, .8, noise(V*A(1, 1, .45)+2, 17)+.5*noise(V, 60)-.9*sm(1.05, 1.2, z)); k = mix(k, srgb('4b2415'), gord*.85); k = mix(k, srgb('2c0c0a'), .9*sm(.9, 1.3, noise(V+5, 34)+.35*noise(V, 90))); c.add('Avental', V, F, k, 'tecido', N)
    def retalho(nome, larg, alt, x0, z0, a_, b_, cor):   # letra em grade propria para ter resolucao, colada no avental
        u, v = np.meshgrid(np.linspace(-larg/2, larg/2, a_)+x0, np.linspace(-alt/2, alt/2, b_)+z0); y = np.full(u.shape, -.20, np.float32)
        for _ in range(45): y += .8*np.maximum(solido(np.stack([u, y, v], -1).astype(np.float32)), -.002)
        P = np.stack([u, y, v], -1).astype(np.float32); N = grad(solido, P.reshape(-1, 3)); V, F, N = grade(P+N.reshape(P.shape)*.0013, N); c.add(nome, V, F, cor(V), 'tecido', N)
    def letreiro_(V): t_ = estampa(V, 'PROVE!', 0, 1.188, .134)*np.clip(1.05-.6*sm(.8, 1.8, noise(V, 260)), 0, 1); return mix(mix(mix(srgb('d8d1c0'), srgb('a89c82'), sm(-.5, 1.4, noise(V, 9)+.5*noise(V, 40))), srgb('4b2415'), .6*sm(.7, 1.3, noise(V+2, 24))), srgb('7c0a0d'), np.clip(t_*1.25, 0, 1))
    retalho('Letreiro', .142, .056, 0, 1.188, n1(140), n1(56), letreiro_)
    # bracos, unhas, pernas, sapatos
    for s, l in LADOS:
        k3 = A(s, 1, 1); lo = np.minimum(OM*k3, PU*k3)-A(.055, .085, .25); hi = np.maximum(OM*k3, PU*k3)+A(.05, .075, .03); lo[2] = .470; hi[2] = 1.30; f = lambda p: smax(braco(p, l), p[..., 2]-1.275, .004); VV = []
        V, F, N = talhe(f, (lo[0], lo[1], PU[2]-.03), hi, .0040); V2, F2, N2 = talhe(lambda p: smax(braco(p, l), p[..., 2]-PU[2]-.0, .001), lo, (hi[0], hi[1], PU[2]+.006), .0025)          # mao fina, braco mais grosso; a emenda fica embaixo do punho
        g = V[:, 2] > PU[2]-.004; F = F[g[F].all(1)]; u_, r_ = np.unique(F, return_inverse=True); V, N = V[u_], N[u_]; F = r_.reshape(-1, 3); c.add('Braco'+l, V, F, cor_pele(V, F, N), 'pele', N); k = cor_pele(V2, F2, N2); dt = np.min([ln(V2-g_[2]) for g_ in dedos(l)], 0); k = mix(k, srgb('3a2a2c'), .75*sm(.045, .008, dt)); c.add('Mao'+l, V2, F2, k, 'pele', N2)
        c.add('Pulseira'+l, *sculpt(lambda p: smax(np.abs(np.hypot(p[..., 0]-PU[0]*s, p[..., 1]-PU[1])-.0195)-.0035, np.abs(p[..., 2]-PU[2]-.002)-.0065, .002), PU*k3-A(.03, .03, .012), PU*k3+A(.03, .03, .016), .0024), srgb('8f1b1c') if s > 0 else srgb('b89a4a'), 'plastico'); us = unha(l); V, F = join(us); c.add('Unhas'+l, V, F, mix(srgb('84141a'), srgb('b5a68c'), sm(.6, .9, noise(V, 420))), 'plastico')
        P_ = lambda f: (lambda p: f(p*k3)); V, F, N = talhe(P_(perna), np.minimum(A(.0, -.15, 0)*k3, A(.14, -.15, 0)*k3)-A(.0, 0, .0), np.maximum(A(.0, .10, .70)*k3, A(.14, .10, .70)*k3), .0050); g = ~((V[:, 2] < .03)); k = mix(srgb('8a6f58'), srgb('6d5a4c'), sm(-.5, 1.2, noise(V, 12))); fio = sm(.88, .97, np.sin(np.arctan2(V[:, 0]-JO[0]*s, -V[:, 1])*7+noise(V*A(1, 1, .15), 12)*1.6))*sm(-.1, .5, noise(V*A(1, 1, .3)+s, 9)); k = mix(k, CINZA*1.05, fio*.9); k = mix(k, srgb('39222a'), .6*sm(.8, 1.5, noise(V+3, 16))); c.add('Perna'+l, V, F, k, 'tecido', N)
        V, F, N = talhe(P_(sapato), np.minimum(A(.015, -.16, -.004)*k3, A(.10, -.16, -.004)*k3), np.maximum(A(.015, .095, .14)*k3, A(.10, .095, .14)*k3), .0035); k = mix(srgb('7a1315'), srgb('3d0a0c'), sm(-.2, 1.2, noise(V, 30))); k = mix(k, srgb('9a8f80'), .7*sm(1.3, 1.7, noise(V+2, 230))); k = mix(k, srgb('15100e'), (N[:, 2] < -.6)*1.); c.add('Sapato'+l, V, F, k, 'nariz', N)
    # bandeja
    V, F = disco([(.0005, -.0030), (RB-.022, -.0030), (RB-.006, .0100), (RB, .0110), (RB+.0015, .0125), (RB, .0142), (RB-.008, .0130), (RB-.024, 0), (.0005, 0)], n1(72)); N = normals(V, F); k = mix(srgb('8f9192'), srgb('5a5550'), sm(-.2, 1.2, noise(V, 22))); k = mix(k, srgb('4a2417'), .8*sm(.5, 1.1, noise(V+1, 30))); c.add('Bandeja', mesa(V), F, k, 'metal')
    n = n1(96); t = np.linspace(0, 2*np.pi, n, endpoint=False); V, F = disco([(.0005, .0009), (.05, .0010), (.09, .0011), (.108, .0012), (.12, .0016)], n); re = np.repeat(np.arange(5), n); on = 1+.05*np.abs(np.sin(np.tile(t, 5)*12))*(re == 4); V[:, :2] *= on[:, None]; F = F[:, ::-1] if normals(V, F)[:, 2].mean() < 0 else F; k = mix(srgb('d9d2c1'), srgb('6b3a20'), sm(.1, .9, noise(V, 24)+.5*noise(V, 70))); k = mix(k, 0*V+.02, (re == 3)*(np.sin(np.tile(t, 5)*24) > .2)*.8); c.add('Toalha', mesa(V), F, k, 'papel')
    L = [[], [], []]; K = [[], [], []]; PL = []; PK = []; c.grupo = []
    for g, o in enumerate(GR):
        for i in range(5):
            b = o+A(.030*np.cos(i*1.26+g), .030*np.sin(i*1.26+g), .0045)*(1 if i else A(.1, .1, 1)); r = rng.uniform(.0120, .0165); R = rot('z', rng.uniform(0, 90))@rot('x', rng.normal()*14); V, F = sculpt(lambda p: box(p, b, (r, r*.80, r*.66), .0022, R)-.0014*noise(p, 75)-.0009*np.sin(((p-b)@R)[..., 0]*900+noise(p, 40)*2), b-.026, b+.026, .0022); k = mix(srgb('54231b'), srgb('240c0a'), sm(-.6, .9, noise(V, 60)+.5*np.sin(((V-b)@R)[:, 0]*900))); k = mix(k, srgb('a58a72'), .8*np.exp(-(noise(V+1, 75)/.16)**2)); k = mix(k, srgb('4e5a3c'), .5*sm(.9, 1.6, noise(V+4, 45))); L[g].append((mesa(V), F)); K[g].append(k)
            d = un(A(rng.normal()*.22, rng.normal()*.22, 1)); V, F = tube([b+d*.004, b+d*.03, b+d*.052, b+d*.056], [.0010, .0011, .0010, .0002], 5); L[g].append((mesa(V), F)); K[g].append(mix(srgb('c9a878')*np.ones_like(V), srgb('5a1512'), sm(.030, .012, ln(V-b))))
        c.add('Amostra%d' % (g+1), *join(L[g]), np.concatenate(K[g]), 'carne')
    return c
# ---- ossos
def ossos():
    T = lambda v: tuple(float(x) for x in v); H = T(HC+A(0, .008, -.018)); B = dict(raiz=(None, O, (0, 0, .1)), quadril=('raiz', (0, .012, .92), (0, .012, 1.02)), coluna=('quadril', (0, .014, 1.07), (0, .013, 1.17)), peito=('coluna', (0, .012, 1.20), (0, .010, 1.33)), pescoco=('peito', (0, .012, 1.372), (0, .008, NUCA)), cabeca=('pescoco', (0, .008, 1.522), (0, .0, 1.74)), mandibula=('cabeca', H, T(HC+A(0, -.066, -.098))))
    for s, l in LADOS:
        k = A(s, 1, 1); D = dedos(l); B['braco'+l] = ('peito', T(OM*k), T(CO*k)); B['antebraco'+l] = ('braco'+l, T(CO*k), T(PU*k)); B['mao'+l] = ('antebraco'+l, T(PU*k), T(PU*k+A(0, 0, -.09))); a, m, t = ((D[1][i]+D[2][i])/2 for i in range(3)); B['dedos'+l] = ('mao'+l, T(a), T(m)); B['pontas'+l] = ('dedos'+l, T(m), T(t))
        B['coxa'+l] = ('quadril', T(QU*k), T(JO*k)); B['canela'+l] = ('coxa'+l, T(JO*k), T(TO*k)); B['pe'+l] = ('canela'+l, T(TO*k), T(A(s*.058, -.095, .0)))
    B['bandeja'] = ('maoE', T(BC), T(mesa((0, 0, .1))))
    for i, g in enumerate(GR): B['amostra%d' % (i+1)] = ('bandeja', T(mesa(g)), T(mesa(g+A(0, 0, .05))))
    return B
def pesos(c, B):
    nm = list(B); ix = {n: i for i, n in enumerate(nm)}; o = []; dono = dict(DentesC='cabeca', GengivaC='cabeca', DentesM='mandibula', GengivaM='mandibula', Lingua='mandibula', Olho='cabeca', Cilios='cabeca', Brinco='cabeca', Cabelo='cabeca', Grampos='cabeca', Viseira='cabeca', Aba='cabeca', LetraViseira='cabeca', Laco='peito', Toalha='bandeja', Bandeja='bandeja', Amostra1='amostra1', Amostra2='amostra2', Amostra3='amostra3')
    for nome, V, *_ in c.p:
        W = np.zeros((len(V), len(nm)), np.float32); x, y, z = V.T
        def bota(n, w): W[:, ix[n]] += w
        if nome in dono: bota(dono[nome], 1)
        elif nome in ('Goela', 'Fiapos'): v = c.goela if nome == 'Goela' else c.fiapo; bota('cabeca', v); bota('mandibula', 1-v)
        elif nome in ('Cabeca', 'Gola'):
            q = V-HC; m = mir(q); t, _r = polar(q); at = np.abs(t); g = np.maximum(labio(t), .014*sm(TM-.12, TM+.25, at)); pn = sm(-.012, .016, cranio(q)-pescoco(V)) if nome == 'Cabeca' else np.ones(len(V)); orelha = ell(m, (.0735, .020, -.002), (.0085, .022, .033), rot('x', -12))
            j = sm(1, -1, (q[:, 2]-linha(t))/g)*sm(TM+.60, TM+.02, at)*np.maximum(sm(.001, .014, orelha), at < TM-.12)*(1-pn); b = pn*sm(1.392, 1.350, z); bota('mandibula', j); bota('peito', b); bota('pescoco', pn-b); bota('cabeca', 1-pn-j)
        elif nome[:-1] in ('Braco', 'Mao', 'Pulseira', 'Unhas'):
            l = nome[-1]; s = 1 if l == 'E' else -1; f = sm(CO[2]+.040, CO[2]-.040, z); h = sm(PU[2]+.022, PU[2]-.022, z) if nome[:-1] != 'Pulseira' else 0*z; pol = (y-PU[1] < -.043)&(z > PU[2]-.127)&(z < PU[2]-.03); d = sm(PU[2]-.086, PU[2]-.110, z)*~pol; D = dedos(l); mz = D[1][1][2]; u = sm(mz+.010, mz-.010, z)*~pol
            bota('braco'+l, 1-f); bota('antebraco'+l, f-h); bota('mao'+l, h-d); bota('dedos'+l, d-u); bota('pontas'+l, u)
        elif nome[:-1] in ('Perna', 'Sapato'): l = nome[-1]; f = sm(JO[2]+.045, JO[2]-.045, z); h = sm(TO[2]+.026, TO[2]-.020, z) if nome[:-1] == 'Perna' else 1+0*z; bota('coxa'+l, 1-np.maximum(f, h)); bota('canela'+l, np.maximum(f, h)-h); bota('pe'+l, h)
        else:                                       # toda a roupa usa a mesma lei, por isso avental, saia e blusa nao se atravessam
            b = sm(.118, .180, np.abs(x))*sm(1.15, 1.21, z); p = sm(1.10, 1.25, z)*(1-b); q = sm(1.15, 1.00, z); k = sm(.92, .70, z); e = sm(-.062, .062, x)
            for l, u in (('E', x > 0), ('D', x <= 0)): bota('braco'+l, b*u)
            bota('peito', p); bota('quadril', q*(1-k)); bota('coluna', np.maximum(1-p-q-b, 0)); bota('coxaE', q*k*e); bota('coxaD', q*k*(1-e))
        o.append(W/W.sum(1, keepdims=True))
    return o
# ---- poses
R_ = lambda x=0, y=0, z=0: (rot('z', z)@rot('y', y)@rot('x', x), O)
PLANA = np.array([(0, -1, 0), (0, 0, 1), (-1, 0, 0)], np.float32)          # palma esquerda para cima, dedos para a vitima
VENTRE = np.array([(0, 0, -1), (1, 0, 0), (0, -1, 0)], np.float32)         # palma direita no proprio corpo, dedos para a esquerda dela
def serve(P, B, centro, z=0, x=0, y=0, polo=(.7, .7, -1), treme=O):         # a bandeja fica onde mandam; o braco que se vire
    R = rot('x', x)@rot('y', y)@rot('z', z)@PLANA; alcanca(P, B, 'E', np.array(centro)-R@(BC-PU), polo, R); garra(P, 'E', -6, 2); P['bandeja'] = (rot('y', treme[0])@rot('z', treme[1]), (treme[2], 0, 0))
def rosto(P, B, x=0, y=0, z=0, pesc=.4):            # orientacao da cabeca no mundo, parte dela no pescoco
    i = list(B).index; M = matrizes(B, P)[i('peito')][:3, :3]; from scipy.spatial.transform import Rotation as Rt
    G = M.T@(rot('z', z)@rot('y', y)@rot('x', x)); v = Rt.from_matrix(G).as_rotvec(); a = Rt.from_rotvec(v*pesc).as_matrix(); P['pescoco'] = (a, O); P['cabeca'] = (a.T@G, O)
def queixo(P, a, treme=0): P['mandibula'] = (rot('x', 30*a+treme)@rot('y', 5*a), (.004*a, -.034*a, -.104*a))
def pernas(P, B, e=(0, 0), d=(0, 0)):               # (y, giro, altura): salto e bico chapados; o giro sobe o calcanhar em volta do bico
    for l, v in (('E', e), ('D', d)): y, g = v[0], v[1]; h = v[2] if len(v) > 2 else 0; a = np.radians(g); py, pz = TO[1]+.128, TO[2]; membro(P, B, 'quadril', ('coxa'+l, 'canela'+l, 'pe'+l), (TO[1]+y-py+py*np.cos(a)-pz*np.sin(a), pz*np.cos(a)+py*np.sin(a)+h), g)
def carne(P, f, n, k=1.):                           # a amostra ainda se mexe, cada monte no seu tempo
    for i in range(3): w = 2*np.pi*(f/n*(2+i)+i*.37); p = max(0, np.sin(w))**6*k; P['amostra%d' % (i+1)] = (rot('y', 9*p*np.sin(5*w))@rot('z', 7*p), (-.0045*p, 0, .003*p*np.sin(3*w)))
def parada(B, f, n=90):
    w = 2*np.pi*f/n; s = np.sin(w); P = dict(quadril=(rot('y', 1.2*s), (.006*s, 0, -.006)), coluna=R_(-3+.5*np.sin(2*w), -1.2*s), peito=R_(1-.6*np.sin(2*w), 0, 2)); pernas(P, B, (-.015, 0), (.02, 0)); c = np.interp(f, [0, 66, 74, 78, 81, n], [3, 25, 27, -4, 4, 3]); rosto(P, B, 5+.10*c, c, -4); queixo(P, 0)       # a cabeca tomba devagar e volta num estalo
    serve(P, B, (.10, -.335, 1.035+.002*s), -28, 0, 1.0*s, (.8, .5, -1)); alcanca(P, B, 'D', (-.150, -.178, .980), (-.9, .5, -.6), rot('z', 18)@rot('y', 16)@VENTRE); garra(P, 'D', 1, 5); carne(P, f, n); return P, O
def andar(B, f, n=NP):
    """passinho de salto: joelho quase reto, quadril mole, da cintura para cima uma prateleira"""
    t = f/n; w = 2*np.pi*t; c, s = np.cos(w), np.sin(w); L = VEL*n/FPS*AP/2; P = dict(quadril=(rot('y', 4.5*s)@rot('z', 8*c), (.016*s, 0, -.038-.006*np.cos(2*w-.6)))); P['coluna'] = (rot('y', -3.5*s)@rot('z', -5*c), O); P['peito'] = (rot('x', -2)@rot('y', -1*s)@rot('z', -3*c), O); L_ = []
    for q in (t % 1, (t+.5) % 1):
        k = q/AP
        if k < 1: L_.append((L*(2*k-1), float(np.interp(k, [0, .72, 1], [0, 0, 24])), 0))
        else: k = (q-AP)/(1-AP); L_.append((L*(1-2*k*k*(3-2*k)), float(np.interp(k, [0, .55, 1], [24, 12, 0])), .050*np.sin(np.pi*k)))
    pernas(P, B, *L_); rosto(P, B, 3, 7+1.5*s, 0); queixo(P, 0); serve(P, B, (.10, -.335, 1.040+.004*np.cos(2*w)), -28, 0, 1.5*s, (.8, .5, -1)); alcanca(P, B, 'D', (-.225+.01*s, -.02+.05*c, .775), (-.5, 1, 0), rot('x', -6+5*c)@rot('y', 24)); garra(P, 'D', -18, -6); carne(P, f, n, .6); return P, O
def oferecer(B, f, n=60):                            # vitima de 80 cm a 1,2 m: dobra na cintura, a bandeja chega no focinho
    w = 2*np.pi*f/n; s = np.sin(w); e = .5-.5*np.cos(w); P = dict(quadril=(rot('x', 38+1.5*e), (0, .060, -.062)), coluna=R_(17+1.5*e), peito=R_(15, 0, 6)); pernas(P, B, (-.10, 0), (.05, 0)); rosto(P, B, -4, 58+9*s, -6+3*np.sin(2*w), .45); queixo(P, .012*e)
    serve(P, B, (.055, -.870-.025*e, .690+.012*e), -10, 5*e, 1.5*s, (1, .1, -.3), (.5*np.sin(8*w), 0, 0)); alcanca(P, B, 'D', (-.225, -.60, .86+.01*s), (-1, .4, .4), rot('z', -14)@rot('x', -58)@rot('z', -62)); garra(P, 'D', -10+5*s, 12); carne(P, f, n, 1.5); return P, O
def gritar(B, f, n=60):                              # 0,15 s de nada; a mandibula despenca em quatro quadros
    t = f/FPS; a = float(np.interp(f, [0, 4.5, 6, 8, 10, 12, 46, n], [0, 0, .55, 1.12, .95, 1.02, 1.0, .30])); b = float(np.interp(f, [0, 4.5, 9, 13, 46, n], [0, 0, .8, 1, 1.05, .35])); g = a*sm(4, 9, f); tr = lambda i: float(np.sin(f*2.9+i)*.6+np.sin(f*4.7+2*i)*.4)*g
    P = dict(quadril=(rot('x', 9*b)@rot('z', .6*tr(1)), (0, -.075*b, -.012-.028*b)), coluna=(rot('x', -3-19*b)@rot('z', .8*tr(2)), O), peito=(rot('x', 1-20*b+.8*tr(3))@rot('z', 2+.9*tr(4)), O)); pernas(P, B, (-.015-.05*b, 0), (.02+.04*b, 10*b)); rosto(P, B, 5-19*b+1.6*tr(5), 3+5*b+2.2*tr(6), -4+1.4*tr(7), .5); queixo(P, a+.03*tr(8), 1.5*tr(9))
    serve(P, B, (.13+.09*b, -.335+.02*b, 1.035+.10*b), -28-8*b, 4*tr(10), -9*b+4*tr(11), (.9, .3, -1), (4*tr(12), 2*tr(13), .002*tr(14))); alcanca(P, B, 'D', np.array((-.150, -.178, .980))+np.array((-.235, .06, .10))*b, (-.9, .8, -.4), rot('z', 18-50*b)@rot('y', 16+40*b)@VENTRE); garra(P, 'D', 1-21*b+3*tr(15), 5+35*b); carne(P, f, n, 1+2*g); return P, O
def sorrir(B, f, n=60):                              # satisfeita: que sim, que sim
    w = 2*np.pi*f/n; s = np.sin(w); P = dict(quadril=(rot('y', 2*s), (.010*s, 0, -.008)), coluna=R_(1, -2*s), peito=R_(5+np.sin(2*w), 0, 4)); pernas(P, B, (-.015, 0), (.02, 0)); rosto(P, B, 12+9*np.sin(2*w), 13+3*s, -6); queixo(P, .010+.010*np.sin(4*w), 0)
    serve(P, B, (.12, -.325, 1.00+.003*s), -28, 0, s, (.8, .5, -1)); alcanca(P, B, 'D', (-.125, -.165, 1.175+.006*np.sin(2*w)), (-1, .2, -.8), rot('y', -28)@VENTRE); garra(P, 'D', 10, 26); carne(P, f, n, .5); return P, O
def clipes(B): laco = lambda g, n: [g(B, k % n) for k in range(n+1)]; return [('Parada', FPS, laco(parada, 90), 'LINEAR'), ('Andar', FPS, laco(andar, NP), 'LINEAR'), ('Oferecer', FPS, laco(oferecer, 60), 'LINEAR'), ('Gritar', FPS, [gritar(B, f) for f in range(61)], 'LINEAR'), ('Sorrir', FPS, laco(sorrir, 60), 'LINEAR')]
if __name__ == '__main__': c = modelo(float(sys.argv[2])); B = ossos(); c, W = juntar(c, pesos(c, B)); pele(sys.argv[1], 'Promotora', c, W, B, clipes(B))
