"""O Manequim: fibra marfim, oco, um braco comprido demais. 1,85 m, frente em -Y.  python3 manequim.py saida.glb qualidade
Cada segmento e rigido e gira na propria junta, como num manequim de verdade: so a roupa tem peso suave."""
import sys
from guaxinim import *
import escultura as E
from esqueleto import matrizes, posar, membro
from exportar_fiscal import pele
FPS, VEL, NP, AP = 30, 2.60, 18, .52               # m/s da marcha, quadros do ciclo, fracao apoiada
O = (0, 0, 0); X_ = lambda a: (rot('x', a), O); LADOS = ((1, 'E'), (-1, 'D'))
OM = {'E': A(.192, .008, 1.455), 'D': A(-.192, .008, 1.455)}; CO = {'E': A(.232, .018, 1.175), 'D': A(-.240, .020, 1.125)}; PU = {'E': A(.250, -.005, .925), 'D': A(-.264, -.008, .805)}  # o direito passa do joelho
QU, JO, TO = A(.092, .005, .92), A(.098, -.012, .505), A(.100, .030, .125)                                                                                                      # quadril, joelho, tornozelo: anda na ponta do pe
HC = A(0, -.022, 1.722); NUCA = 1.585
# ---- fibra
def seg(p, a, b, rs, fa, fb):                      # tubo torneado, serrado reto nas duas pontas, com aro
    a, b = A(*a), A(*b); L = ln(b-a); u = (b-a)/L; t = (p-a)@u; q = p-a-t[..., None]*u; r = np.interp(t/L, np.linspace(0, 1, len(rs)), rs); d = (ln(q)-r)*.92
    d = d-.0028*np.exp(-((t-fa-.008)/.005)**2)-.0028*np.exp(-((L-t-fb-.008)/.005)**2); return smax(smax(d, fa-t, .003), t-(L-fb), .003)
def gasto(p, d): return d-.0007*noise(p, 30)-.0004*noise(p, 90)+.0020*sm(1.7, 2.0, noise(p, 80))+.0016*np.exp(-(noise(p+2, 16)/.045)**2)*sm(.3, .8, noise(p, 9))       # lascas e trincas finas
def tronco(p):
    q = mir(p); d = ell(p, (0, .004, 1.365), (.138, .092, .165)); d = smin(d, cone(q, (.05, .006, 1.462), (.150, .010, 1.452), .046, .043), .06); d = smin(d, ell(q, (.062, -.062, 1.365), (.056, .040, .056)), .05)
    d = smin(d, cone(p, (0, .008, 1.47), (0, .0, 1.56), .052, .045), .05); d = smin(d, ell(p, (0, .010, 1.20), (.106, .078, .12)), .07); return smin(d, ell(q, (.062, .07, 1.38), (.05, .022, .085), rot('y', 14)), .03)
def peitoral(p): d = smax(smax(tronco(p), p[..., 2]-NUCA+.004, .003), 1.145-p[..., 2], .004); q = mir(p); return gasto(p, smax(d, (q[..., 0]-.158), .004))
def bacia(p): q = mir(p); d = ell(p, (0, .012, .965), (.150, .102, .105)); d = smin(d, ell(q, (.065, .062, .93), (.07, .058, .075)), .04); d = smax(d, p[..., 2]-1.055, .004); return smax(d, -sph(q, QU, .058), .004)
def pe(p):
    q = mir(p); a = TO+A(0, .004, -.028); d = path(q, [a, (.101, .030, .070), (.103, -.040, .038), (.105, -.098, .020)], [.031, .031, .030, .022], .03); d = smin(d, ell(q, (.106, -.120, .016), (.037, .042, .015)), .025)
    for k in range(4): d = d+.0035*np.exp(-((q[..., 0]-.090-.0125*k)/.0022)**2)*sm(-.118, -.135, q[..., 1])
    return smax(smax(d, -p[..., 2]+.001, .004), p[..., 2]-TO[2]+.026, .003)
def dedos_(l):                                     # quatro dedos e o polegar: (base, meio, ponta, raio)
    s = 1 if l == 'E' else -1; w = PU[l]; k = 1.13 if l == 'D' else 1.; o = []
    for i in range(4): y = -.033+.0215*i; L = (.112, .126, .121, .097)[i]*k; a = w+A(.002*s, y, -.108*k); o.append((a, a+A(-.002*s, (i-1.5)*.0030, -L*.47), a+A(-.010*s, (i-1.5)*.0060, -L), .0092-.0008*(i == 3)))
    a = w+A(-.012*s, -.036, -.045*k); m = a+A(-.014*s, -.030, -.038*k); o.append((a, m, m+A(-.004*s, -.012, -.046*k), .0105)); return o
def palma(l):
    s = 1 if l == 'E' else -1; w = PU[l]; k = 1.13 if l == 'D' else 1.; D = dedos_(l)
    def f(p):
        d = cone(p, w+A(0, 0, -.018), w+A(0, 0, -.05*k), .021, .022); d = smin(d, box(p, w+A(.001*s, -.001, -.070*k), (.0125, .040, .034*k), .012), .028)
        for a, *_ in D[:4]: d = smin(d, sph(p, a+A(0, 0, .009), .0112), .010)
        d = smin(d, path(p, [D[4][0], D[4][1], D[4][2]], [.0135, .0115, .0085], .008), .016); return smax(d, p[..., 2]-w[2]+.020, .003)
    return f
def falange(l, fim):                               # serrados na junta do meio: da para ver o vao
    D = dedos_(l)[:4]
    def f(p):
        d = np.full(p.shape[:-1], 9., np.float32)
        for i, (a, m, t, r) in enumerate(D):
            if fim and l == 'E' and i == 3: continue                                                                                                   # o mindinho esquerdo quebrou
            c = seg(p, m, t, [r*.93, r*.86, r*.70], .0025, -.002) if fim else seg(p, a, m, [r, r*.95, r*.98], .002, .0025); d = np.minimum(d, smin(c, sph(p, t, r*.68), .004) if fim else c)
        return d
    return f
def rosto(p):
    q = p-HC; m = mir(q); d = ell(q, (0, .012, .026), (.0775, .098, .101)); d = smin(d, ell(q, (0, -.026, -.036), (.056, .062, .074)), .05); d = smin(d, path(m, [(.050, .006, -.052), (.036, -.040, -.088), (0, -.066, -.100)], [.013, .012, .014], .02), .03)      # cranio, face, mandibula
    d = smin(d, ell(m, (.044, -.060, -.018), (.020, .020, .017)), .028); d = smin(d, path(m, [(.008, -.088, .036), (.030, -.083, .043), (.056, -.054, .034)], [.007, .009, .008], .01), .020)                         # macas, sobrancelha
    d = smin(d, cone(q, (0, -.088, .028), (0, -.111, -.012), .0062, .0082), .012); d = smin(d, ell(m, (.0085, -.099, -.018), (.0070, .010, .0062)), .007); d = smax(d, -ell(m, (.0058, -.106, -.0262), (.0030, .010, .0050)), .002)
    d = smin(d, ell(m, (.079, .012, .0), (.0075, .021, .031), rot('x', -10)), .010); d = smin(d, cone(q, (0, .022, -.06), (0, .024, -.16), .037, .038), .022)                                                      # orelha lisa, pescoco
    for zl, r in ((-.0505, .0042), (-.0695, .0052)): d = smin(d, path(m, [(0, -.0915, zl), (.012, -.0885, zl+.4*(-.0585-zl)*.3), (.0225, -.0785, -.0580)], [r, r*.95, r*.5], .003), .009)                                # labios
    d = smax(d, -orbita(m), .005); d = smax(d, -boca(q), .003); d = smax(d, -ell(q, (0, -.034, -.058), (.033, .042, .024)), .005); fx = racha(q); d = d+.0042*np.exp(-(fx/.0021)**2); d = smax(d, -buraco(q), .0015)
    return smax(d-.0005*noise(p, 45), NUCA+.003-p[..., 2], .003)
def orbita(m): return ell(m, (.0315, -.080, .012), (.0205, .060, .0170), rot('y', 12))
def boca(q): z = q[..., 2]+.0600-5.*q[..., 0]**2; return ell(np.stack([q[..., 0], q[..., 1], z], -1), (0, -.085, 0), (.0215, .040, .0076))
RACHA = [[(.030, -.075, .036), (.036, -.070, .062), (.024, -.062, .082), (.040, -.045, .098), (.030, -.015, .118), (.044, .020, .120), (.034, .055, .108)], [(.024, -.062, .082), (.006, -.066, .092), (-.008, -.052, .107), (-.030, -.030, .115)], [(.040, -.045, .098), (.060, -.025, .080), (.070, -.012, .052), (.079, -.004, .030)], [(-.026, -.085, -.066), (-.038, -.075, -.044), (-.050, -.056, -.050), (-.060, -.036, -.030)], [(-.008, -.052, .107), (-.014, -.020, .125), (-.006, .02, .13)]]
def racha(q):
    r = q+.0035*np.stack([noise(q, 60), noise(q+1, 60), noise(q+2, 60)], -1); d = None
    for l in RACHA:
        for a, b in zip(l, l[1:]): c = cone(r, a, b, 0, 0); d = c if d is None else np.minimum(d, c)
    return d
def buraco(q):                                     # falta um caco na testa: da para ver que e oco
    n = q-A(.046, -.040, .094); r = np.hypot(n@un(A(.7, .35, -.6)), n@un(A(-.1, .95, .3))); t = np.arctan2(n@un(A(.7, .35, -.6)), n@un(A(-.1, .95, .3))); return smax((r-.0165-.005*np.sin(t*3+.6)-.003*np.sin(t*7))*.8, ln(n)-.035, .002)
# ---- roupa
def vulto(p):                                      # tronco vestido mais o sino da saia
    x, y, z = p[..., 0], p[..., 1]-.008, p[..., 2]; t = np.clip((1.10-z)/.56, 0, 1); th = np.arctan2(x, -y); r = np.hypot(x/(.150+.098*t**.8), y/(.108+.108*t**.8)); saia = (r-1-(.075*np.sin(th*9+noise(p, 3)*1.2)+.03*np.sin(th*17+1))*t**1.3)*(.115+.09*t); saia = smax(saia, z-1.16, .05); return smin(tronco(p)-.009, saia, .07)
def corte_vestido(p):
    x, y, z = np.abs(p[..., 0]), p[..., 1], p[..., 2]; decote = 1.425-.045*np.exp(-(x/.055)**2)+.02*(y > 0); c = np.minimum(z-decote, np.maximum(np.abs(x-.098)-.0115, z-1.53)); c = np.maximum(c, x-.150-.6*np.maximum(1.33-z, 0))
    th = np.arctan2(p[..., 0], -y); barra = .555+.030*noise(np.stack([p[..., 0], 0*x, y], -1), 11)+.012*np.abs(np.sin(th*21)); return np.maximum(np.maximum(c, barra-z), (-1.75-noise(p+4, 6))*.02)
def corte_avental(p):
    x, y, z = np.abs(p[..., 0]), p[..., 1], p[..., 2]; r = np.maximum(np.maximum(x-np.interp(z, [.62, 1.04, 1.10, 1.36], [.175, .150, .092, .082]), z-1.365), .628+.012*np.sin(p[..., 0]*31)+.010*noise(p, 9)-z)
    al = np.maximum(np.abs(x-.070-.10*np.maximum(z-1.35, 0))-.0095, np.maximum(1.34-z, z-1.53)); return np.minimum(np.where(y < .015, np.minimum(r, al), al), np.abs(z-1.085-.01*np.sin(p[..., 0]*9))-.0135)
def folha(corpo, corte, lo, hi, vox, esp):          # pano: superficie do solido aparada no fio de corte=0, com avesso e barra
    V, F = sculpt(corpo, lo, hi, vox); c = corte(V); c = np.where(np.abs(c) < 1e-5, 1e-5, c); m = c < 0; k = m[F].sum(1); novos = {}; P = list(V); G = [F[k == 3]]
    def fio(a, b):
        e = (min(a, b), max(a, b))
        if e not in novos: a, b = e; novos[e] = len(P); P.append(V[a]+(V[b]-V[a])*(c[a]/(c[a]-c[b])))
        return novos[e]
    for t in F[(k == 1)|(k == 2)]:
        r = int(np.argmax(m[t] if m[t].sum() == 1 else ~m[t])); a, b, d = np.roll(t, -r); ab, ad = fio(a, b), fio(a, d); G.append(np.array([(a, ab, ad)] if m[a] else [(ab, b, d), (ab, d, ad)]))
    F = np.concatenate(G); u, r = np.unique(F, return_inverse=True); V = np.array(P, np.float32)[u]; F = r.reshape(-1, 3).astype(np.int32); N = grad(corpo, V); n = len(V); e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]])
    k = e[:, 0].astype(np.int64)*n+e[:, 1]; b = e[~np.isin(k, e[:, 1].astype(np.int64)*n+e[:, 0])]; return np.r_[V, V-N*esp], np.r_[F, F[:, ::-1]+n, np.c_[b[:, 1], b[:, 0], b[:, 0]+n], np.c_[b[:, 1], b[:, 0]+n, b[:, 1]+n]], np.r_[N, -N]
def estampa(P, t, x0, z0, L, frente=True):          # texto projetado em x,z
    T = texto(t, 0); u = (P[:, 0]-x0)/L+.5; v = .5-(P[:, 2]-z0)/(L*T.shape[0]/T.shape[1]); ok = (u > 0)&(u < 1)&(v > 0)&(v < 1)&(P[:, 1] < 0); return np.where(ok, T[np.clip((v*T.shape[0]).astype(int), 0, T.shape[0]-1), np.clip((u*T.shape[1]).astype(int), 0, T.shape[1]-1)], 0)
def talhe(*a): V, F = sculpt(*a); return V, F, normals(V, F)
MARFIM, SUJO, FERRUGEM, FIBRA = srgb('cfc4aa'), srgb('8d7a58'), srgb('5e2c14'), srgb('5b5140')
JUNTAS = {}
def cor_fibra(V, F, N):
    """marfim amarelado, encardido nas dobras, trinca escura, lasca mostrando a fibra, ferrugem escorrendo de cada junta"""
    cv = cavidade(V, F, N); k = mix(MARFIM, SUJO, .6*sm(-.3, 1.5, noise(V, 14)+.4*noise(V, 50))); k = mix(k, SUJO*.5, sm(.0001, .0011, cv)*.7); k = mix(k, srgb('e6ddc8'), sm(-.0001, -.0009, cv)*.35)
    k = mix(k, srgb('1b130d'), np.exp(-(noise(V+2, 16)/.05)**2)*sm(.3, .8, noise(V, 9))*.92); k = mix(k, FIBRA, sm(1.65, 1.8, noise(V, 80))*.9); k = mix(k, srgb('4d3b24'), .62*sm(.2, 1.7, noise(V+5, 22)+.55*noise(V, 75)+.35*noise(V, 190)))
    r = np.zeros(len(V))
    for j in JUNTAS.values(): e = V-j; r = np.maximum(r, np.maximum(sm(.075, .045, ln(e)+.012*noise(V, 38)), .8*sm(.026, .008, np.hypot(e[:, 0], e[:, 1]-np.sign(e[:, 1])*.03)+.008*noise(V*A(1, 1, .15), 60))*sm(-.17, -.02, e[:, 2])*(e[:, 2] < 0)))
    k = mix(k, FERRUGEM, r*np.clip(.62+.4*noise(V, 24), 0, .95)); return k
def modelo(q_, rng=None):
    E.Q = q_; rng = rng or np.random.default_rng(8); c = Cena()
    for s, l in LADOS: JUNTAS.update({'o'+l: OM[l], 'c'+l: CO[l], 'p'+l: PU[l], 'q'+l: QU*A(s, 1, 1), 'j'+l: JO*A(s, 1, 1), 't'+l: TO*A(s, 1, 1)})
    def fibra(nome, f, lo, hi, v): V, F, N = talhe(f, lo, hi, v); c.add(nome, V, F, cor_fibra(V, F, N), 'plastico', N)
    fibra('Tronco', peitoral, (-.19, -.13, 1.12), (.19, .13, 1.60), .0042); fibra('Bacia', bacia, (-.17, -.12, .84), (.17, .14, 1.08), .0056)
    c.add('Cintura', *sculpt(lambda p: ell(p, (0, .010, 1.10), (.098, .070, .085)), (-.12, -.09, 1.0), (.12, .11, 1.2), .008), SUJO*.6, 'plastico')
    for s, l in LADOS:
        o, e, w = OM[l], CO[l], PU[l]; box_ = lambda *P: (np.min(P, 0)-.075, np.max(P, 0)+.075)
        fibra('Braco'+l, lambda p: gasto(p, smin(seg(p, o, e, [.047, .046, .042, .037, .037], .004, .026), smax(sph(p, o+A(s*.004, 0, -.004), .050), s*(o[0]-p[..., 0])-.004, .004), .02)), *box_(o, e), .0036)
        fibra('Antebraco'+l, lambda p: gasto(p, seg(p, e, w, [.034, .039, .036, .029, .0245], .026, .017)), *box_(e, w), .0034)
        fibra('Mao'+l, palma(l), w-A(.05, .09, .16), w+A(.05, .06, .0), .0024); fibra('Dedos'+l, falange(l, 0), w-A(.05, .07, .20), w+A(.05, .07, -.09), .0021); fibra('Pontas'+l, falange(l, 1), w-A(.05, .07, .28), w+A(.05, .07, -.14), .0019)
        m = A(s, 1, 1); a, b, d = QU*m, JO*m, TO*m; so = lambda f: (lambda p: f(p))
        fibra('Coxa'+l, lambda p: gasto(p, seg(p, a, b, [.070, .076, .068, .056, .046], .030, .034)), *box_(a, b), .0046); fibra('Canela'+l, lambda p: gasto(p, seg(p, b, d, [.043, .051, .050, .036, .028], .034, .022)+.0), *box_(b, d), .0042)
        fibra('Pe'+l, pe, (min(s*.05, s*.16), -.18, -.005), (max(s*.05, s*.16), .09, .12), .0032)
        def rosca(p, j, r, ax): d = sph(p, j, r); q = p-j; return np.minimum(d, smax(np.abs(q@ax)-r*.42, ln(q-(q@ax)[..., None]*ax)-r*1.13, .002))                    # esfera com um disco atravessado
        for n, j, r, ax in (('BracoE', o, .040, A(1, 0, 0)), ('AntebracoE', e, .0315, A(1, 0, 0)), ('MaoE', w, .0215, A(0, 1, 0)), ('CoxaE', a, .053, A(1, 0, 0)), ('CanelaE', b, .040, A(1, 0, 0)), ('PeE', d, .0265, A(1, 0, 0))):
            V, F, N = talhe(lambda p: rosca(p, j, r, ax)+.0009*noise(p, 70), j-r*1.3, j+r*1.3, .0030 if r > .03 else .0024); k = mix(srgb('6d6963'), FERRUGEM, sm(-.7, .5, noise(V, 34))); k = mix(k, srgb('9c4f1e'), sm(.5, 1.3, noise(V+3, 55))*.8); c.add('Junta'+n[:-1]+l, V, F, mix(k, srgb('1a0f0a'), sm(.6, 1.6, noise(V, 21))*.7), 'metal', N)
    a, m, t, r = dedos_('E')[3]; c.add('PontasEArame', *tube([a*.2+m*.8, m, m+A(-.004, .003, -.016), m+A(-.010, .001, -.030)], .0016, 6), FERRUGEM, 'metal')
    # cabeca
    V, F, N = talhe(rosto, HC-A(.10, .13, .15), HC+A(.10, .13, .145), .0019); q = V-HC; m = mir(q); k = cor_fibra(V, F, N); fx = racha(q); k = mix(k, srgb('0d0906'), np.exp(-(fx/.0024)**2)*.96); k = mix(k, SUJO*.55, np.exp(-(fx/.012)**2)*.45*sm(-.6, .8, noise(V, 40)))
    ob = orbita(m); k = mix(k, srgb('2a1a10'), sm(.010, .0, ob)*.75); escorre = np.exp(-((m[:, 0]-.031-.004*noise(V*A(1, 1, .2), 30))/.0085)**2)*sm(-.10, -.03, q[:, 2])*(q[:, 2] < .01)*(q[:, 1] < -.03); k = mix(k, srgb('35200f'), np.clip(escorre*(.95+.35*noise(V*A(1, 1, .25), 55)), 0, .85))
    bo = boca(q); k = mix(k, srgb('4a1c16'), sm(.0075, .001, bo)*(q[:, 1] < -.05)*.8); dentro = (ob < .0012)|(bo < .0008)|(buraco(q) < .0010)|(ell(q, (0, -.034, -.058), (.033, .042, .024)) < .002); k = mix(k, 0*V+.0012, dentro*1.); c.add('Cabeca', V, F, k, 'plastico', N)
    dv = []; dc = []                               # dentes humanos: pequenos, lisos, e muitos
    yb = lambda x: -.0855+18*x*x
    for fila, (n, lar, y0, h) in enumerate(((13, .0215, 0, .0062), (11, .0210, .0062, .0080), (9, .0190, .0124, .0098))):
        for cima in (1, 0):
            for i in range(n):
                x = (i-(n-1)/2)/((n-1)/2)*lar; w = lar/(n-1)*.97; z = -.0600+5*x*x+(.0066 if cima else -.0070); z += (-1 if cima else 1)*fila*.0012; R = rot('z', np.degrees(np.arctan(36*x)))@rot('y', rng.normal()*5); hh = h*rng.uniform(.92, 1.10)*(.62 if fila == 0 else .60)
                o_ = HC+A(x, yb(x)+y0+rng.normal()*.0005, z); V, F = sculpt(lambda p: ell(np.sign((p-o_)@R)*np.abs((p-o_)@R)**1.0, (0, 0, 0), (w, .0030, hh))-.0002, o_-.013, o_+.013, .0017/max(1, E.Q*.8)); g = sm(-.2, .9, (V[:, 2]-o_[2])/hh*(1 if cima else -1)); dv.append((V, F)); dc.append(mix(srgb('d9cca4')*rng.uniform(.75, 1.08), srgb('6a4a28'), g*.85))
    c.add('Dentes', *join(dv), np.concatenate(dc), 'dente'); c.add('AroPescoco', *sculpt(lambda p: smax(np.abs(np.hypot(p[..., 0], p[..., 1]-.001)-.030)-.016, np.abs(p[..., 2]-NUCA)-.0065, .002), (-.06, -.06, NUCA-.012), (.06, .06, NUCA+.012), .0026), FERRUGEM*1.2, 'metal')
    # roupa
    V, F, N = folha(lambda p: vulto(p)-.0016*noise(p, 24), corte_vestido, (-.31, -.29, .50), (.31, .30, 1.56), .0072, .003); z = V[:, 2]; n = noise(V, 5); k = mix(srgb('cdbf9a'), srgb('9a8a66'), sm(-.6, 1.3, n)); k = mix(k, srgb('a8803a'), .5*sm(.02, -.02, np.abs(((V[:, 0]+.5) % .07)-.035)-.006)); k = mix(k, srgb('4a3a22'), sm(.80, .56, z+.05*noise(V, 9))*.75); k = mix(k, srgb('57401f'), np.exp(-((noise(V, 13)-.6)/.12)**2)*.7)                  # listras apagadas, barra encardida, auréola de umidade
    k = mix(k, srgb('3a1410'), sm(.55, 1.0, noise(V*A(1, 1, .45)+2, 20)+.45*noise(V, 90))*.85); c.add('Vestido', V, F, k, 'tecido', N)
    V, F, N = folha(lambda p: vulto(p)-.0070-.0012*noise(p, 22), corte_avental, (-.28, -.29, .59), (.28, .26, 1.54), .0056, .004); z = V[:, 2]; k = mix(srgb('8a332c'), srgb('a8705f'), sm(-.4, 1.2, noise(V, 15)+.5*noise(V, 60))); k = mix(k, srgb('3b1512'), sm(.5, 1.2, noise(V*A(1, 1, .5), 20)+.45*noise(V, 90))*.75); k = mix(k, srgb('2c1a12'), sm(.80, .62, z+.03*noise(V, 12))*.6)
    c.add('Avental', V, F, k, 'tecido', N); f = lambda p: vulto(p)-.0070-.0012*noise(p, 22)       # bordado em retalho proprio, para a letra ter resolucao
    a_, b_ = 170, 52; u, v = np.meshgrid(np.linspace(-.078, .078, a_), np.linspace(1.238, 1.286, b_), indexing='xy'); y = np.full(u.shape, -.25, np.float32)
    for _ in range(40): y += .8*np.maximum(f(np.stack([u, y, v], -1).astype(np.float32)), -.002)
    P = np.stack([u, y, v], -1).reshape(-1, 3).astype(np.float32); N = grad(f, P); T_ = estampa(P, 'HappyMart', 0, 1.262, .146)*np.clip(1.02-.8*sm(.3, 1.0, noise(P, 34)), 0, 1); i = np.arange((b_-1)*a_).reshape(b_-1, a_)[:, :-1].ravel(); k = mix(mix(srgb('752822'), srgb('8f5043'), sm(-.4, 1.2, noise(P, 20))), srgb('e2d5b2'), T_); c.add('Bordado', P+N*.0014, np.concatenate([np.stack([i, i+1, i+a_+1], 1), np.stack([i, i+a_+1, i+a_], 1)]), k, 'tecido', N)
    # etiqueta
    T = texto('R$ 9,99', 0); a_, b_ = 72, 110; u, v = np.meshgrid(np.linspace(-.5, .5, a_), np.linspace(-.5, .5, b_), indexing='xy'); LX, LZ = .060, .092; P = np.stack([u*LX, .004*np.sin(v*4)-.002*np.cos(u*6), v*LZ], -1).reshape(-1, 3).astype(np.float32); t_ = estampa(P-A(0, 1, 0), 'R$ 9,99', 0, -.014, .056); of = estampa(P-A(0, 1, 0), 'OFERTA', 0, .024, .046); k = mix(srgb('d9b63a'), srgb('9a7a2a'), sm(-.5, 1.5, noise(P, 30))); k = mix(k, srgb('8e1515'), (P[:, 2] > .013)*(P[:, 2] < .035)*1.); k = mix(k, srgb('e8dcb8'), of); k = mix(k, srgb('14100c'), t_); k = mix(k, srgb('4a1410'), sm(.9, 1.2, noise(P, 26))*.85)
    i = np.arange((b_-1)*a_).reshape(b_-1, a_)[:, :-1].ravel(); f_ = np.concatenate([np.stack([i, i+1, i+a_+1], 1), np.stack([i, i+a_+1, i+a_], 1)]); fu = np.hypot(P[:, 0], P[:, 2]-.043) < .0035; f_ = f_[~fu[f_].any(1)]; R = (rot('z', 10)@rot('y', -9)@rot('x', -4)).astype(np.float32); o_ = A(.098, -.150, 1.205); V = P@R.T+o_; n_ = np.broadcast_to(A(0, -1, 0)@R.T, V.shape)
    c.add('Etiqueta', np.r_[V, V+A(0, .0012, 0)], np.r_[f_, f_[:, ::-1]+len(V)], np.r_[k, 0*k+srgb('a89468')], 'papel', np.r_[n_, -n_]); fu = o_+A(0, 0, .043)@R.T; to = A(.098, -.088, 1.42); c.add('EtiquetaFio', *tube([to, to*.6+fu*.4+A(.006, -.012, 0), fu+A(.002, -.003, .012), fu+A(0, -.002, 0), fu+A(-.002, .004, .010), to*.55+fu*.45+A(-.004, -.010, 0), to+A(-.006, 0, 0)], .0011, 5), srgb('c9b48a'), 'tecido'); return c
# ---- ossos
def ossos():
    B = dict(raiz=(None, O, (0, 0, .1)), quadril=('raiz', (0, .008, .95), (0, .008, 1.05)), coluna=('quadril', (0, .010, 1.07), (0, .010, 1.18)), peito=('coluna', (0, .010, 1.20), (0, .005, 1.50)), cabeca=('peito', (0, .001, NUCA), (0, -.02, 1.84))); T = lambda v: tuple(float(x) for x in v)
    for s, l in LADOS:
        w = PU[l]; D = dedos_(l); B['braco'+l] = ('peito', T(OM[l]), T(CO[l])); B['antebraco'+l] = ('braco'+l, T(CO[l]), T(w)); B['mao'+l] = ('antebraco'+l, T(w), T(w+A(0, 0, -.1))); a = (D[1][0]+D[2][0])/2; m = (D[1][1]+D[2][1])/2; B['dedos'+l] = ('mao'+l, T(a), T(m)); B['pontas'+l] = ('dedos'+l, T(m), T((D[1][2]+D[2][2])/2))
        k = A(s, 1, 1); B['coxa'+l] = ('quadril', T(QU*k), T(JO*k)); B['canela'+l] = ('coxa'+l, T(JO*k), T(TO*k)); B['pe'+l] = ('canela'+l, T(TO*k), T(A(s*.105, -.12, .02)))
        for n, y in (('saiaF', -.03), ('saiaT', .04)): B[n+l] = ('quadril', (s*.05, y, .95), (s*.09, y*4, .58))       # panos da saia: ver pernas()
    return B
def pesos(c, B):
    nm = list(B); ix = {n: i for i, n in enumerate(nm)}; o = []; dono = dict(Tronco='peito', Bacia='quadril', Cintura='coluna', Cabeca='cabeca', Dentes='cabeca', AroPescoco='peito', Etiqueta='peito', EtiquetaFio='peito', PontasEArame='dedosE')
    for nome, V, *_ in c.p:
        W = np.zeros((len(V), len(nm)), np.float32); n = dono.get(nome) or nome.replace('Junta', '')[0].lower()+nome.replace('Junta', '')[1:]
        if n in ix: W[:, ix[n]] = 1; o.append(W); continue
        z = V[:, 2]; p = sm(1.13, 1.25, z); q = sm(1.15, 1.02, z); x = sm(-.10, .10, V[:, 0]); y = sm(.09, -.07, V[:, 1]); k = sm(1.0, .84, z)
        W[:, ix['peito']] = p; W[:, ix['quadril']] = q*(1-k); W[:, ix['coluna']] = np.maximum(1-p-q, 0)
        for n, w in (('FE', y*x), ('FD', y*(1-x)), ('TE', (1-y)*x), ('TD', (1-y)*(1-x))): W[:, ix['saia'+n]] = q*k*w
        W[W < np.sort(W, 1)[:, -4][:, None]] = 0; o.append(W/W.sum(1, keepdims=True))
    return o
# ---- poses
def alcanca(P, B, l, alvo, polo, mao=np.eye(3)):    # mao: orientacao no mundo; em repouso os dedos apontam para baixo e a palma para dentro
    """cinematica inversa em 3D: punho em alvo, cotovelo apontando para polo"""
    M = matrizes(B, P)[list(B).index('peito')]; R = M[:3, :3]; h = (M@np.r_[B['braco'+l][1], 1])[:3]; a, b, w = (np.array(B[n+l][1], float) for n in ('braco', 'antebraco', 'mao')); u, v = b-a, w-b; l1, l2 = ln(u), ln(v); d = np.array(alvo, float)-h; r = np.clip(ln(d), .12, (l1+l2)*.998); d = un(d); f = np.array(polo, float); f = un(f-(f@d)*d)
    k = np.clip((l1*l1+r*r-l2*l2)/(2*l1*r), -1, 1); j = h+l1*(k*d+np.sqrt(1-k*k)*f); fim = h+r*d; q = lambda x, y: (lambda e: np.stack([e, (g := un(y-(y@e)*e)), np.cross(e, g)], 1))(un(x)); G1 = q(j-h, -f)@q(u, A(0, -1, 0)).T; G2 = q(fim-j, -f)@q(v, A(0, -1, 0)).T
    P['braco'+l] = (R.T@G1, O); P['antebraco'+l] = (G1.T@G2, O); P['mao'+l] = (G2.T@mao, O)
def olhar(P, B, desce, tomba, vira): P['cabeca'] = (matrizes(B, P)[list(B).index('peito')][:3, :3].T@rot('z', vira)@rot('x', desce)@rot('y', tomba), O)
def pernas(P, B, e=(.03, 0), d=(.03, 0)):           # (y, giro): a ponta do pe fica no chao, o calcanhar sobe com o giro
    giro = P.pop('raiz', None)                     # as pernas se resolvem no corpo; a raiz gira tudo depois
    for l, v in (('E', e), ('D', d)): y, g = v[0], v[1]; lift = v[2] if len(v) > 2 else 0; a = np.radians(g); py, pz = .178, .113; membro(P, B, 'quadril', ('coxa'+l, 'canela'+l, 'pe'+l), (y-py+py*np.cos(a)-pz*np.sin(a), .012+pz*np.cos(a)+py*np.sin(a)+lift), g)
    ang = lambda R: np.degrees(np.arctan2(R[2, 1], R[1, 1])); g = {l: ang(P['coxa'+l][0]) for l in 'ED'}; f, t = min(g.values()), max(g.values()); cai = -ang(P['quadril'][0])
    for l in 'ED': P['saiaF'+l] = X_(min((g[l]+3*f)/4, cai)); P['saiaT'+l] = X_(max((g[l]+2*t)/3, cai))          # o pano pende, a coxa adiantada empurra a frente e a atrasada empurra as costas
    if giro: P['raiz'] = giro
def garra(P, l, a, b=None): s = 1 if l == 'E' else -1; P['dedos'+l] = (rot('y', s*a), O); P['pontas'+l] = (rot('y', s*(a if b is None else b)), O)
def vitrine(B, k):
    P = {}; R = lambda x=0, y=0, z=0: (rot('z', z)@rot('y', y)@rot('x', x), O)
    if k == 0:                                     # quase normal: um braco oferecendo, o outro morto
        P.update(quadril=(rot('y', 3), (.012, 0, -.012)), coluna=R(-2, -3), peito=R(-2, -2, 6), cabeca=R(3, 4, -14)); pernas(P, B, (.0, 2), (.07, 4)); alcanca(P, B, 'E', (.36, -.24, 1.15), (.5, .4, -1), rot('z', 25)@rot('x', -72)@rot('z', 62)); alcanca(P, B, 'D', (-.27, -.05, .80), (-.4, 1, 0), rot('x', -6)); garra(P, 'E', 8, 14); garra(P, 'D', 4)
    if k == 1:                                     # apresenta um produto que nao existe, cabeca caida de lado
        P.update(quadril=(rot('z', 8), (0, 0, -.015)), coluna=R(2, 4), peito=R(2, 5, 10), cabeca=R(4, 27, -14)); pernas(P, B, (-.03, 4), (.08, 8)); alcanca(P, B, 'E', (.22, -.42, 1.12), (.9, .3, -.8), rot('z', -18)@rot('x', -84)@rot('z', 80)); alcanca(P, B, 'D', (-.52, -.34, 1.42), (-.7, .5, -1), rot('y', 118)@rot('z', -80)); garra(P, 'E', -6, 14); garra(P, 'D', -8, -6)
    if k == 2:                                     # bracos mortos, o corpo de lado, o rosto na sua direcao
        P.update(raiz=(rot('z', -66), O), quadril=(np.eye(3), (0, 0, -.01)), coluna=R(5, 0, -4), peito=R(11, -4, -8), cabeca=R(6, -15, 80)); pernas(P, B, (.02, 0), (.05, 3)); P.update(bracoE=R(-3, -5), antebracoE=X_(-4), bracoD=R(-4, 5), antebracoD=X_(-3)); garra(P, 'E', 16, 22); garra(P, 'D', 10, 34)
    if k == 3:                                     # um braco montado ao contrario, a cabeca deitada no ombro
        P.update(quadril=(rot('y', -5)@rot('z', 10), (-.02, 0, -.03)), coluna=R(-4, 9, 8), peito=R(-6, 11, 12), cabeca=R(12, -58, -18)); pernas(P, B, (-.10, 10), (.10, 14)); alcanca(P, B, 'D', (-.36, -.06, 1.93), (-1, -.3, .3), rot('z', 15)@rot('x', -58)); P.update(bracoE=R(-38, -34), antebracoE=X_(74), maoE=X_(48)); garra(P, 'D', 10, 40); garra(P, 'E', -20, 30)
    if k == 4:                                     # de costas para voce; o rosto nao
        P.update(raiz=(rot('z', 176), O), quadril=(np.eye(3), (0, 0, -.05)), coluna=R(-7, 3), peito=R(-13, 5), cabeca=R(-12, 16, 168)); pernas(P, B, (-.05, 8), (.10, 12)); P.update(bracoE=R(58, -13), antebracoE=X_(20), maoE=R(20, 0, 80), bracoD=R(66, 9), antebracoD=X_(14), maoD=R(26, 0, -80)); garra(P, 'E', 14, 40); garra(P, 'D', 14, 40)
    if k == 5:                                     # a proxima vez que voce piscar
        P.update(quadril=(rot('x', 24), (0, -.10, -.115)), coluna=R(13, 0, 8), peito=R(13, -4, 15)); olhar(P, B, 4, 22, 0); pernas(P, B, (-.40, 0), (.34, 30)); alcanca(P, B, 'D', (-.08, -1.16, 1.28), (-1, 0, -.35), rot('x', -86)@rot('z', 74)); alcanca(P, B, 'E', (.40, -.22, .96), (.5, 1, .5), rot('x', -30)@rot('z', -30)); garra(P, 'D', -12, 34); garra(P, 'E', 26, 46)
    return P, O
def curvado(B, r=0, a=0, b=0, cab=(38, 0, 0), maos=None, gar=(4, 46), punho=-12):
    """o corpo por cima da vitima (80 cm de altura, 1,4 m a frente); a = ergue, b = despenca"""
    P = dict(quadril=(rot('x', 42-26*a+5*b), (0, -.50+.12*a-.08*b, -.175+.06*a-.05*b)), coluna=X_(20-18*a+3*b+.4*r), peito=X_(22-26*a+3*b-.4*r)); olhar(P, B, *cab); pernas(P, B, (-.76, 0), (.02, 40))
    for (s, l), m in zip(LADOS, maos or ((.27, -1.30, 1.02), (-.27, -1.46, 1.00))): alcanca(P, B, l, m, (s, .30, .75), rot('x', punho)@rot('y', s*8)); garra(P, l, *gar)
    return P, O
def assomar(B, f, n=60):                            # quase imovel: so a cabeca gira, aos estalos
    t = [0, 11, 13, 27, 29, 34, 36, 50, 52, n]; g = lambda *v: np.interp(f, t, v); return curvado(B, np.sin(2*np.pi*f/n), cab=(g(38, 38, 44, 44, 36, 36, 46, 46, 38, 38), g(10, 10, 36, 36, -20, -20, -58, -58, 10, 10), g(0, 0, 8, 8, -10, -10, -4, -4, 0, 0)))
def golpe(B, f, n=36):                              # abre os bracos, fecha as duas maos no quadro 12 e prensa no chao
    K = [0, 6, 8.5, 12, 15, 24, n]; m = lambda *v: np.array([np.interp(f, K, x) for x in zip(*v)]); g = lambda *v: np.interp(f, K, v); a = g(0, 1, 1.05, 0, 0, 0, 0); b = g(0, 0, 0, 1, 1.18, 1.12, .55)
    e = m((.27, -1.30, 1.02), (.58, -.80, 1.66), (.57, -.84, 1.70), (.18, -1.28, .66), (.17, -1.26, .46), (.17, -1.24, .46), (.26, -1.20, .72)); d = m((-.27, -1.46, 1.00), (-.64, -.86, 1.76), (-.62, -.90, 1.80), (-.18, -1.32, .68), (-.17, -1.30, .47), (-.17, -1.28, .47), (-.27, -1.30, .72))
    return curvado(B, 0, a, b, (g(38, 14, 10, 46, 52, 50, 42), g(10, 16, 18, 4, -14, -30, -30), 0), (e, d), (g(4, -20, -22, 18, 24, 24, 16), g(46, 16, 14, 38, 44, 44, 40)), g(-12, -120, -128, -52, -40, -40, -24))
def andar(B, f):
    """boneco com pressa: tronco parado como tabua, bracos travados tortos, as pernas fazem tudo"""
    t = f/NP; w = 2*np.pi*t; L = VEL*NP/FPS*AP/2; P = dict(quadril=(rot('x', 9)@rot('z', 7*np.cos(w)), (0, 0, -.122-.010*np.cos(2*w-.5))), coluna=(rot('x', 3)@rot('z', -5*np.cos(w)), O), peito=(rot('x', 3)@rot('z', -2*np.cos(w)), O), cabeca=(rot('x', -13)@rot('y', 13), O)); L_ = []
    for q in (t % 1, (t+.5) % 1):
        k = q/AP
        if k < 1: L_.append((L*(2*k-1), float(np.interp(k, [0, .45, 1], [-6, 0, 34])), 0))
        else: k = (q-AP)/(1-AP); L_.append((L*(1-2*k*k*(3-2*k)), float(np.interp(k, [0, .5, 1], [34, 16, -6])), .10*np.sin(np.pi*k)))
    pernas(P, B, *L_); s = np.cos(w); P.update(bracoE=(rot('x', -34+5*s)@rot('y', -9), O), antebracoE=X_(-62), maoE=X_(14), bracoD=(rot('x', 7-6*s)@rot('y', 8), O), antebracoD=X_(-7), maoD=X_(-8)); garra(P, 'E', 6, 22); garra(P, 'D', 4, 26); return P, O
def clipes(B): laco = lambda g, n: [g(B, k % n) for k in range(n+1)]; return [('Pose%d' % k, FPS, [vitrine(B, k)]*2, 'LINEAR') for k in range(6)]+[('Assomar', FPS, laco(assomar, 60), 'LINEAR'), ('Golpe', FPS, [golpe(B, f) for f in range(37)], 'LINEAR'), ('Andar', FPS, laco(andar, NP), 'LINEAR')]
def juntar(c, W):                                  # uma peca por material: 5 chamadas de desenho em vez de 40
    d = Cena(); w = []
    for m in dict.fromkeys(p[5] for p in c.p):
        g = [i for i, p in enumerate(c.p) if p[5] == m]; V, F = join([c.p[i][1:3] for i in g]); d.add(m, V, F, np.concatenate([c.p[i][4] for i in g]), m, np.concatenate([c.p[i][3] for i in g])); w.append(np.concatenate([W[i] for i in g]))
    return d, w
if __name__ == '__main__': c = modelo(float(sys.argv[2])); B = ossos(); c, W = juntar(c, pesos(c, B)); pele(sys.argv[1], 'Manequim', c, W, B, clipes(B))
