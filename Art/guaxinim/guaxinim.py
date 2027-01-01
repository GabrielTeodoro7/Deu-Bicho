"""O guaxinim protagonista, segundo a folha de personagem do autor. 1,0 m de altura, frente em -Y, Z para cima."""
from escultura import *
import escultura as E
EYE = (.066, -.088, .838); RE = .0405
ORE = lambda q: smin(ell(q, (.137, -.018, .93), (.03, .028, .038), rot('y', 26)), cone(q, (.141, -.016, .945), (.156, -.012, .972), .018, .006), .02)
def cab(p):                                      # pele da cabeca
    q = mir(p)
    d = ell(p, (0, .02, .85), (.146, .135, .118))
    d = smin(d, ell(q, (.112, -.012, .785), (.088, .088, .066), rot('y', 18)), .07)   # bochecha larga
    d = smin(d, ell(p, (0, -.03, .755), (.1, .1, .058)), .05)
    d = smin(d, ell(p, (0, -.135, .783), (.066, .085, .05)), .05)                    # focinho
    d = smin(d, cone(p, (0, -.1, .845), (0, -.222, .806), .05, .026), .045)            # ponte do nariz
    d = smin(d, ell(q, (.03, -.19, .776), (.036, .04, .031)), .025)                  # almofadas do bigode
    d = smin(d, ell(p, (0, -.158, .738), (.041, .05, .021)), .02)                     # queixo
    d = smin(d, cone(p, (0, .03, .76), (0, .02, .62), .088, .1), .05)
    d = smin(d, cone(q, (.022, -.112, .884), (.1, -.082, .892), .02, .018), .035)     # arcada
    e = smin(ell(q, (.134, .012, .93), (.043, .024, .05), rot('y', 26)), cone(q, (.138, .014, .945), (.16, .016, .985), .024, .011), .03); e = smax(e, -ORE(q), .01); d = smin(d, e, .022)
    d = smax(d, -sph(q, EYE, RE+.0015), .006)
    lid = np.abs(sph(q, EYE, RE+.0032))-.0032; o = q-A(*EYE)                            # palpebras
    up = -(o[..., 2]-.0235+o[..., 0]*.22); lo = o[..., 2]+.026-o[..., 0]*.12
    d = smin(d, smax(lid, np.minimum(up, lo), .004), .007)
    m = ell(p, (0, -.187, .7515+0), (.047, .07, .0125)); zc = (np.abs(p[..., 0])/.047)**2*.013
    pm = p.copy(); pm[..., 2] = p[..., 2]+zc; m = ell(pm, (0, -.187, .757), (.043, .07, .0092))
    return smax(d, -m, .006)
def orelha_dentro(p): q = mir(p); return ORE(q) < .004
EL = A(.212, .008, .42); POSE = [None, None]                      # rotacao do antebraco: [direito x<0, esquerdo x>0]
def repouso(p):                                    # leva o antebraco posado de volta ao repouso (coordenada espelhada)
    q = mir(p)
    for i, R in enumerate(POSE):
        if R is None: continue
        w = (q-EL)@R+EL; m = (p[..., 0] > 0) == bool(i); near = cone(w, EL, (.243, -.034, .25), .05, .05) < .02; q = np.where((m & near)[..., None], w, q)
    return q
def lados(f, p):                                   # avalia f em cada lado com sua pose
    q = mir(p); out = None
    for i, R in enumerate(POSE):
        w = q if R is None else (q-EL)@R+EL; d = np.where((p[..., 0] > 0) == bool(i), f(w), 9); out = d if out is None else np.minimum(out, d)
    return out
def corpo(p):                                     # pelo do corpo: bracos, quadril, pernas
    q = mir(p)
    d = ell(p, (0, .02, .325), (.142, .12, .1)); d = smin(d, ell(q, (.101, .0, .232), (.077, .1, .112), rot('y', -8)), .035)
    d = smin(d, cone(q, (.122, -.005, .155), (.137, .014, .06), .05, .031), .045)
    d = smin(d, ell(q, (.142, -.03, .026), (.043, .072, .028)), .025)
    for k in (-1, 0, 1): d = smin(d, ell(q, (.142+k*.026, -.092-.006*(k == 0), .018), (.0145, .026, .017)), .01)
    a = cone(q, (.15, .01, .55), (.212, .008, .42), .05, .042); a = smin(a, lados(lambda w: cone(w, (.212, .008, .42), (.236, -.022, .325), .043, .029), p), .03)
    return smin(d, a, .02)
def mao(p): return lados(mao0, p)
def mao0(q):
    d = ell(q, (.243, -.032, .288), (.028, .022, .036), rot('y', -6)); d = smin(d, cone(q, (.236, -.022, .33), (.241, -.029, .3), .024, .024), .015)
    for k in range(4):
        x = .226+.0125*k; y = -.046+.007*k; d = smin(d, path(q, [(x, y, .268), (x+.003, y-.01, .238), (x+.001, y-.008, .212+abs(k-1.4)*.005)], [.0098, .0088, .0068]), .006)
    return smin(d, path(q, [(.226, -.045, .3), (.209, -.062, .28), (.205, -.067, .256)], [.012, .0095, .0075]), .01)
TP = [(.03, .12, .25), (.12, .21, .185), (.235, .25, .165), (.345, .235, .185), (.43, .19, .235), (.475, .15, .295)]
TR = [.036, .06, .08, .09, .082, .036]
def rabo(p): return path(p, TP, TR, .04)
_TC = None
def rabo_s(p):
    global _TC
    if _TC is None:
        from scipy.interpolate import CubicSpline
        s = np.linspace(0, len(TP)-1, 200); c = CubicSpline(range(len(TP)), np.array(TP))(s); L = np.r_[0, np.cumsum(ln(np.diff(c, axis=0)))]; _TC = cKDTree(c), L/L[-1], un(np.gradient(c, axis=0))
    _, i = _TC[0].query(p); return _TC[1][i], _TC[2][i]
def moletom0(p):
    q = mir(p); d = cone(p, (0, .022, .56), (0, .012, .38), .118, .158); d = smin(d, ell(p, (0, -.015, .4), (.158, .148, .1)), .06)
    d = smin(d, ell(q, (.09, .02, .575), (.075, .08, .06)), .05); d = smax(d, -(p[..., 2]-.3), .012)
    s = cone(q, (.12, .015, .575), (.208, .012, .452), .069, .066); ax = un(A(.088, -.003, -.123)); t = (q-A(.12, .015, .575))@ax
    s = smax(s, t-.158, .008); return smin(d, s, .035), t, q
def moletom(p):
    d, t, q = moletom0(p); z = p[..., 2]; x = p[..., 0]
    d = d-.0055*np.exp(-((z-.314)/.011)**2)*(1+.18*np.sin(np.arctan2(p[..., 1], x)*110))*(np.abs(x) < .175)   # barra canelada
    d = d-.0065*sm(.128, .134, t)*sm(.166, .158, t)*(q[..., 0] > .15)                                            # manga dobrada
    f = p*A(1, 1, .55); w = noise(f+noise(p, 5)[..., None]*.012, 13); d = d-.0085*w*sm(.31, .36, z)-.0018*noise(p, 38)
    d = d-.0075*np.sin((z*95+np.abs(x)*42)+noise(p, 7)*1.4)*np.exp(-((q[..., 0]-.15)/.03)**2)*sm(.42, .48, z)*sm(.6, .54, z)
    bx = np.maximum(np.abs(x)-.098+.18*np.maximum(z-.375, 0)*2.2, np.abs(z-.385)-.046); fr = p[..., 1] < 0
    d = d-.008*sm(.004, -.004, bx)*fr+.005*np.exp(-(bx/.003)**2)*fr                                          # bolso canguru
    d = d+.0045*np.exp(-(x/.0045)**2)*fr                                                                       # rasgo do ziper
    for (a, c, r) in [((0, -.09, .625), (.105, -.01, .665), .03), ((.105, -.01, .665), (.095, .085, .665), .036), ((.095, .085, .665), (0, .135, .65), .042)]: d = smin(d, cone(q, a, c, r-.006, r), .022)  # capuz
    d = smin(d, ell(p, (0, .125, .6), (.095, .05, .07))-.003*noise(p, 16), .03)
    hole = ell(p, (0, -.012, .7), (.088, .088, .085)); return smax(d, -hole, .012)
CR = (.157, .152, .158)
FY = .024-CR[1]*np.sqrt(1-((.9675-.858)/CR[2])**2)-.004
def bone(p):                                      # bone virado para tras
    c = (0, .024, .858); d = np.abs(ell(p, c, CR))-.0035; edge = p[..., 2]-(.914-(p[..., 1]-.02)*.27); d = smax(d, -edge, .004)
    arch = ell(p, (0, -.13, .955), (.055, .09, .036)); d = smax(d, -arch, .004)
    th = np.arctan2(p[..., 0], p[..., 1]-.024); el = p[..., 2]; d = d+.0016*np.exp(-(((th+np.pi/6) % (np.pi/3)-np.pi/6)*.14/.0018)**2)*(el > .92)
    st = smax(np.abs(ell(p, c, (CR[0]+.003, CR[1]+.003, CR[2]+.003)))-.0032, np.abs(edge-.0085)-.0085, .003); st = smax(st, p[..., 1]+.03, .004)
    d = np.minimum(d, st); d = np.minimum(d, sph(p, (0, .024, 1.018), .009))
    q = p-A(0, .15, .885); q = q@rot('x', -38); br = smax(ln(q[..., :2]*A(1, .92))-.118, np.abs(q[..., 2]+4.2*q[..., 0]**2-.0)-.0042, .003); br = smax(br, -(q[..., 1]-.0), .004)
    return smin(d, br, .006)
def alca(p):
    q = mir(p); d, _, _ = moletom0(p); x = q[..., 0]-(.09+.012*sm(.6, .47, p[..., 2])+.1*sm(.475, .385, p[..., 2])**1.4); s = np.abs(d-.012)-.0055
    return smax(smax(s, np.abs(x)-.0125*(1+.6*sm(.475, .4, p[..., 2])), .003), np.maximum(p[..., 1]-.13, .36-p[..., 2]), .004)
def mochila(p):
    n = .003*noise(p, 11); d = box(p, (0, .232, .475), (.112, .062, .13), .05)-n; d = smin(d, box(p, (0, .3, .42), (.082, .026, .062), .024)-n, .012)
    fl = box(p, (0, .243, .578), (.115, .072, .042), .036)-n; g = np.abs(p[..., 2]-.54); d = d+.004*np.exp(-(g/.004)**2)
    d = np.minimum(d, fl); return smin(d, box(p, (0, .3, .545), (.05, .018, .03), .01), .006)
def fivela(p): q = mir(p); return np.minimum(box(p*A(1, 1, 1), (0, .322, .515), (.017, .006, .013), .004), 9)
def nariz(p):
    q = mir(p); d = ell(p, (0, -.243, .813), (.0265, .019, .019)); d = smin(d, ell(q, (.014, -.246, .806), (.014, .015, .012)), .01)
    d = smax(d, -ell(q, (.013, -.262, .807), (.0062, .012, .0048), rot('y', -25)), .004); return smax(d, -box(p, (0, -.266, .797), (.0012, .008, .014), .001), .003)
# ---- cores
CI, CC, BR, PR = srgb('6b5d52'), srgb('3a322d'), srgb('cdbfab'), srgb('120e0e')
def cor_cab(p):
    q = mir(p); x, y, z = q[..., 0], q[..., 1], q[..., 2]; wob = noise(p, 24)*.0045; c = mix(CC, CI, sm(-.8, 1, noise(p, 30)))
    c = np.where((y > .06)[..., None], CI*.8, c)
    side = sm(.02, -.045, y-.35*np.maximum(x-.12, 0)*0)
    zt = .903-1.9*np.maximum(x-.055, 0)**1.5-1.2*np.maximum(.035-x, 0)                                                              # linha da sobrancelha branca
    brow = sm(.0, -.010, np.abs(z-zt)+wob-(.012+.09*np.clip(x-.02, 0, .1)))*sm(.017, .03, x)*sm(.06, .02, y)*sm(.2, .15, x)
    edge = sm(.118, .15, x+(.80-z)*.25+wob)*sm(.862, .835, z+(x-.12)*.3)*sm(.09, .04, y)
    muz = sm(-.085, -.125, y+wob)*sm(.835, .812, z-(-.1-y)*.02+wob); chin = sm(.768, .75, z)*sm(.03, -.03, y)
    c = mix(c, BR, np.maximum(np.maximum(brow, edge*.78), np.maximum(muz, chin*.85)))
    ex, ez = x-.075, z-.832; r = np.sqrt((ex/.056)**2+(ez/.052)**2); m = sm(1.08, .88, r+wob*8)                # mascara em volta do olho
    tx = x-.105; tz = z-(.805-.75*tx); m2 = sm(1.1, .82, np.sqrt((tx/.056)**2+(tz/.038)**2)+wob*8)               # desce pela bochecha
    m3 = sm(.0155, .0085, x+wob*.6)*sm(.832, .85, z)*sm(.03, -.03, y)*.88
    mk = np.maximum(np.maximum(m, m2), m3)*sm(.05, .0, y)*(1-sm(-.128, -.15, y)); c = mix(c, PR, mk)
    e = (z > .905)&(x > .1); c = np.where(e[..., None], mix(CC*.8, BR*.8, sm(.985, .996, z+(x-.137)*.42)+sm(.172, .186, x-.0)), c)
    return np.where(orelha_dentro(p)[..., None]&e[..., None], srgb('86695a'), c)
def cor_corpo(p):
    q = repouso(p); c = mix(CI*.75, CI*1.25, sm(-1, 1.2, noise(p, 18))); c = mix(c, srgb('9a8a78'), sm(.05, -.06, p[..., 1])*sm(.1, .02, q[..., 0])*sm(.12, .2, p[..., 2]))
    c = mix(c, PR*1.3, sm(.372, .335, q[..., 2])*(q[..., 0] > .19)); return mix(c, PR*1.8, sm(.05, .02, p[..., 2]))
def cor_rabo(p): s, _ = rabo_s(p); k = np.sin(s*np.pi*2*4.3-.4+noise(p, 14)*.18); return mix(srgb('b3a593'), PR*1.2, np.maximum(sm(-.18, .18, k), sm(.93, .96, s)))
BONE, CAB_HI, IRIS, MAOS, FUCA, RABO, CARA = True, 1.03, ('8a4a16', '3a1a08'), '120e0e', '17110f', 1., 1.    # o que bichos.py troca: bone, altura das orelhas, olhos, maos, nariz, fio do rabo e da cara
def guaxinim(rng, dens=1.):
    c = Cena(); lo = lambda q, *a: None
    V, F, N = c.add('Cabeca', *(sculpt(cab, (-.24, -.29, .6), (.24, .19, CAB_HI), .0026)), 0, 'pele'); hV, hF = V, F
    col = cor_cab(V)*.55; q = mir(V); inm = ((ell(np.c_[V[:, 0], V[:, 1], V[:, 2]+(np.abs(V[:, 0])/.047)**2*.013], (0, -.187, .757), (.049, .073, .0145)) < 0))
    lid = np.abs(sph(q, EYE, RE+.003)) < .0045; col[lid] = PR*.8; col[inm] = srgb('3a1216'); c.p[-1] = c.p[-1][:4]+(col, 'pele')
    for s in (-1, 1):                              # globo: esclera, iris pequena, pupila
        V, F = sculpt(lambda p: sph(p, (0, 0, 0), RE), (-.045,)*3, (.045,)*3, .0013); d = un(V); look = un(A(-.10, -1, .03)); a = np.degrees(np.arccos(np.clip(d@look, -1, 1)))
        k = srgb('f1ebe2')*np.ones_like(V); k = mix(k, srgb('d9b3a6'), sm(48, 85, a)*.6); r = noise(V, 220); iris = mix(srgb(IRIS[0]), srgb(IRIS[1]), sm(9, 22, a+r*1.2)); k = mix(k, iris, sm(24.5, 23, a)); k = mix(k, srgb('160a05'), sm(20.5, 23, a)*sm(25.5, 24, a)); k = mix(k, 0*V+.002, sm(12.2, 11, a))
        V = V+A(EYE[0]*s, EYE[1], EYE[2]); c.add('Olho', V, F, k, 'olho', d)
    V, F, _ = c.add('Nariz', *sculpt(nariz, (-.04, -.28, .78), (.04, -.2, .84), .0011), srgb(FUCA), 'nariz')
    def dentes(p):                                # duas fileiras apertadas
        d = np.full(p.shape[:-1], 9., np.float32); q = mir(p)
        for up in (0, 1):
            for i in range(6):
                x = .0035+.0068*i; y = -.2145+x*x*19; z = .757-(x/.047)**2*.013+(.0047 if up else -.0047); h = .0045+(.003 if i == 3 else 0); t = box(q, (x, y, z-(.002 if up and i == 3 else 0)), (.0031, .0035, h), .0022, rot('z', 0)); d = np.minimum(d, t)
        return d
    c.add('Dentes', *sculpt(dentes, (-.05, -.245, .725), (.05, -.19, .775), .0009), srgb('e8dcc0'), 'dente')
    V, F, _ = c.add('Corpo', *sculpt(corpo, (-.3, -.17, -.005), (.3, .17, .64), .0036), 0, 'pele'); c.p[-1] = c.p[-1][:4]+(cor_corpo(V)*.5, 'pele'); bV, bF = V, F
    V, F, _ = c.add('Maos', *sculpt(mao, (-.31, -.28, .19), (.31, .06, .5), .0018), srgb(MAOS)*2.2, 'couro'); mV, mF = V, F
    V, F, _ = c.add('Rabo', *sculpt(rabo, (-.04, .06, .07), (.6, .4, .42), .0045), 0, 'pele'); c.p[-1] = c.p[-1][:4]+(cor_rabo(V)*.5, 'pele'); tV, tF = V, F
    verm = srgb('7c1b20'); V, F, _ = c.add('Moletom', *sculpt(moletom, (-.3, -.19, .28), (.3, .21, .73), .0029), 0, 'tecido'); jV, jF = V, F; z = V[:, 2]
    d, t, q = moletom0(V); k = mix(verm*.8, verm*1.1, sm(-1.2, 1.2, noise(V, 9))); k = mix(k, verm*.62, sm(.331, .325, z)*(np.abs(V[:, 0]) < .18)); k = mix(k, verm*.7, sm(.128, .133, t)*(q[:, 0] > .15)); emb = brasao(V); k = mix(k, srgb('d99a2b'), emb); c.p[-1] = c.p[-1][:4]+(k, 'tecido')
    def dz(p): return sph(p, (0, 0, 0), 1)
    fy = lambda z, x=0: ray(moletom, x, z)
    zs = np.arange(.322, .6, .0062); zp = [box_mesh((0, fy(z)-.0006, z), (.0058, .0034, .0023)) for z in zs]; c.add('Ziper', *join(zp), srgb('c9a55a'), 'metal')
    for s in (-1, 1):
        x0 = .036*s; pts = [(x0*.8, fy(.618, x0*.8)-.004, .618)]+[(x0+.002*np.sin(i*1.1)*s, fy(.60-.0125*i, x0)-.0045, .60-.0125*i) for i in range(9)]; c.add('Cordao', *tube(pts, .0033), srgb('d8c7a6'), 'tecido'); c.add('Ponteira', *tube([pts[-1], (pts[-1][0], pts[-1][1]-.001, pts[-1][2]-.013)], .0041), srgb('b99a60'), 'metal')
    if BONE:
     V, F, _ = c.add('Bone', *sculpt(bone, (-.19, -.15, .75), (.19, .31, 1.04), .0021), srgb('1d232d'), 'tecido'); kV = V; k = mix(srgb('232a35'), srgb('171b22'), sm(-1, 1, noise(V, 20))); c.p[-1] = c.p[-1][:4]+(k, 'tecido')
     c.add('Fivela', *sculpt(lambda p: box(p, (0, FY, .9675), (.0125, .0045, .0085), .002), (-.02, FY-.01, .95), (.02, FY+.01, .985), .0012), srgb('b98f45'), 'metal')
    c.add('Alcas', *sculpt(alca, (-.17, -.19, .36), (.17, .1, .66), .0024), srgb('2b2622'), 'couro')
    V, F, _ = c.add('Mochila', *sculpt(mochila, (-.15, .13, .31), (.15, .36, .66), .003), 0, 'couro'); k = mix(srgb('3b342c'), srgb('2a241f'), sm(-1, 1, noise(V, 14))); c.p[-1] = c.p[-1][:4]+(k, 'couro'); c.add('FivelaMochila', *sculpt(fivela, (-.03, .3, .49), (.03, .34, .54), .0013), srgb('b98f45'), 'metal')
    saco_mesh(c, rot('y', 10)@rot('x', 8), (.03, .235, .665), nome='SacoMochila'); saco_mesh(c, rot('y', -16), (-.05, .25, .65), 'c23a1c', 'SacoMochila2')
    for s in (-1, 1):                              # garras dos pes
        for kx in (-1, 0, 1): x = s*(.142+kx*.026); c.add('Garra', *tube([(x, -.107, .017), (x, -.124, .012), (x, -.133, .003)], [.0058, .0042, .0008]), srgb('1c1613'), 'plastico')
    # ---- pelo
    olho = lambda p: (np.abs(sph(mir(p), EYE, RE)) < .0062)|(nariz(p) < .0012)|(ell(np.c_[p[:, 0], p[:, 1], p[:, 2]+(np.abs(p[:, 0])/.047)**2*.013], (0, -.187, .757), (.0485, .072, .014)) < .0005)
    capin = lambda p: BONE & (ell(p, (0, .024, .858), CR) < .02)&(p[:, 2]-(.914-(p[:, 1]-.02)*.27) > -.004)&(ell(p, (0, -.13, .955), (.055, .09, .036)) > -.002)&(mir(p)[:, 0] < .125)
    def Lh(p):
        q = mir(p); x, y, z = q.T; L = .008+.017*sm(-.17, -.05, y)+.0*x; L = L+.033*sm(.11, .17, x)*sm(.875, .82, z)+.018*sm(.77, .72, z)*sm(-.12, -.02, y)
        e = sm(.9, .915, z)*(x > .1); L = L*(1-e)+e*.013; L = np.where(orelha_dentro(p)&(z > .9), .015, L)+.03*sm(.935, .95, z)*(x < .06)*(y < .03); D = ln(q-A(*EYE))-RE; L = CARA*L*sm(.004, .035, D)+.004; return L*(.5+.5*sm(.0, .03, ln(p-A(0, -.243, .813))-.02))
    def Fh(p, n):
        q = p-A(0, -.27, .815); f = un(q*A(1.25, 1, .8))+A(0, .1, -.12); x = np.abs(p[:, 0]); g = np.stack([np.sign(p[:, 0])*1.1, 0*x+.35, 0*x-.5], 1); f = f+g*sm(.08, .15, x)[:, None]*sm(.9, .85, p[:, 2])[:, None]
        up = np.stack([np.sign(p[:, 0])*.35, 0*x, 0*x+1], 1); e = ((p[:, 2] > .905)&(x > .1))[:, None]; return np.where(e, up, f)
    tipf = lambda p, k: np.where((k.mean(-1) > .2)[:, None], k*1.1, k*.55+srgb('b5a08a')*(np.clip(noise(p, 60)*.22+rng.random(len(k))*.75-.18, 0, .62)*sm(.018, .05, k.mean(-1)))[:, None])
    if POSE[1] is not None: adereco(c, rng)
    skip = lambda p: olho(p)|capin(p)|(moletom(p) < -.004)
    c.h.append(fur(rng, hV, hF, 620000*dens, Lh, Fh, cor_cab, lift=lambda p: .24+.16*sm(.1, .17, np.abs(p[:, 0])), r=.00046, tipc=tipf, bad=skip, clump=.75, csize=.008))
    def down(p, n):
        d = np.stack([np.sign(p[:, 0])*.12, 0*p[:, 0]+.12, 0*p[:, 0]-1], 1); w = repouso(p); mv = ln(w-mir(p)) > 1e-4
        for i, R in enumerate(POSE):
            if R is not None: m = mv & ((p[:, 0] > 0) == bool(i)); v = A(.15, -.2, -1)@R.T; d[m] = v*A(1 if i else -1, 1, 1)
        return d
    Lb = lambda p: (.022+.012*sm(.12, .22, p[:, 2])*(np.abs(p[:, 0]) < .19))*sm(.02, .06, p[:, 2])+.0045-.014*sm(.36, .325, repouso(p)[:, 2])*(np.abs(p[:, 0]) > .19)
    c.h.append(fur(rng, bV, bF, 330000*dens, Lb, down, cor_corpo, lift=.4, r=.0005, tipc=tipf, bad=lambda p: moletom(p) < .001, clump=.8, csize=.01))
    c.h.append(fur(rng, mV, mF, 420000*dens, lambda p: .0042+.004*sm(.27, .32, p[:, 2]), down, lambda p: srgb(MAOS)*1.7+0*p, lift=.25, r=.0004, clump=.3, csize=.004, seg=2))
    c.h.append(fur(rng, tV, tF, 420000*dens, lambda p: RABO*(.032+.026*sm(.05, .4, rabo_s(p)[0])), lambda p, n: rabo_s(p)[1], cor_rabo, lift=.5, r=.0006, clump=.8, csize=.014, seg=5))
    c.h.append(fur(rng, jV, jF, 420000*dens, lambda p: .0026+0*p[:, 0], lambda p, n: rng.normal(size=p.shape), lambda p: mix(verm*1.1+0*p, srgb('d99a2b'), brasao(p)), lift=.5, r=.00022, clump=0, seg=2, frizz=.5))
    b = []                                          # bigodes
    for s in (-1, 1):
        for i in range(9):
            r0 = A(s*(.036+.006*(i % 3)), -.205+.012*(i % 3), .787-.009*(i//3)); d = un(A(s, .25+.1*(i % 3), .16-.2*(i//3)+rng.normal()*.06)); L = rng.uniform(.08, .125); pp = [r0+d*L*t+A(0, 0, -.03)*t*t for t in np.linspace(0, 1, 9)]
            for j in range(8): b.append(np.r_[pp[j], pp[j+1], .00042*(1-j/8.5), .00042*(1-(j+1)/8.5), srgb('d8d0c8')])
    c.h.append(np.array(b, np.float32)); return c
def saco(p, R, o):                                   # pacote de Xepa: almofada com solda serrilhada e vincos
    q = (p-A(*o))@R; e = np.maximum(np.abs(q[..., 0])/.062, np.abs(q[..., 2])/.088); th = .034*np.sqrt(np.clip(1-e**2.6, 0, 1))+.0016
    n = .0035*np.abs(noise(q, 17))*sm(1, .5, e)+.0018*np.sin(q[..., 0]*320)*sm(.8, .97, np.abs(q[..., 2])/.088)
    return smax(smax(np.abs(q[..., 1])-th+n, np.abs(q[..., 0])-.063, .004), np.abs(q[..., 2])-.09-.0016*np.sin(q[..., 0]*700), .002)*.7
def texto(t, w):
    from PIL import Image, ImageDraw, ImageFont
    import glob
    fs = [f for f in glob.glob('/usr/share/fonts/**/*.ttf', recursive=True) if 'Bold' in f]; f = ImageFont.truetype(sorted(fs, key=lambda x: ('Condensed' not in x, len(x)))[0], 120); im = Image.new('L', (1600, 220)); ImageDraw.Draw(im).text((800, 110), t, 255, f, 'mm'); b = im.getbbox(); return np.asarray(im.crop(b)).astype(np.float32)/255
def saco_mesh(c, R, o, cor='e2a21a', nome='Saco'):
    V, F = sculpt(lambda p: saco(p, R, o), A(*o)-.115, A(*o)+.115, .0014); q = (V-A(*o))@R; T = texto('Xepa!', 0); u = (q[:, 0]+.05)/.1; v = .5-(q[:, 2]-.022-q[:, 0]*.12)/(.1*T.shape[0]/T.shape[1]); ok = (u > 0)&(u < 1)&(v > 0)&(v < 1)&(np.abs(q[:, 1]) > .004)
    u = np.where(q[:, 1] > 0, 1-u, u); m = np.where(ok, T[np.clip((v*T.shape[0]).astype(int), 0, T.shape[0]-1), np.clip((u*T.shape[1]).astype(int), 0, T.shape[1]-1)], 0)
    k = mix(srgb(cor)*np.ones_like(V), srgb('b51d1d'), sm(.045, .048, np.hypot(q[:, 0]*.8, (q[:, 2]+.035)*1.4))*0+sm(.055, .058, np.abs(q[:, 2]))*.9); k = mix(k, srgb('8e1515'), m)
    x, z = q[:, 0], q[:, 2]+.03; pt = np.hypot(x, (z+.005)*1.15) < .0125
    for a, b in ((-.0155, .006), (-.006, .0155), (.006, .0155), (.0155, .006)): pt |= np.hypot((x-a)*1.2, z-b) < .0052
    c.add(nome, V, F, mix(k, srgb('8e1515'), pt), 'lata')
LAN = (.25, -.17, .405); LDIR = un(A(-.12, -1, .1))
def adereco(c, rng):
    saco_mesh(c, rot('z', -14)@rot('x', 14)@rot('y', 12), (-.115, -.212, .455))
    o = A(*LAN); P = lambda t: tuple(o+LDIR*t); f = lambda p: smin(np.minimum(cone(p, P(-.07), P(.06), .0165, .0165), cone(p, P(.0), P(.004), .0185, .0185)), smax(smax(cone(p, P(.055), P(.1), .018, .034), ((p-A(*P(.1)))@LDIR), .002), -cone(p, P(.092), P(.13), .029, .05), .002), .006)
    c.add('Lanterna', *sculpt(f, o-.14, o+.14, .0014), srgb('3b3f46'), 'metal')
    V, F = sculpt(lambda p: smax(sph(p, P(.088), .0265), np.abs((p-A(*P(.088)))@LDIR)-.003, .001), A(*P(.088))-.035, A(*P(.088))+.035, .0012); c.add('Lente', V, F, A(60, 44, 24), 'luz')
def ray(f, x, z):
    y = np.linspace(-.25, .0, 500, dtype=np.float32); p = np.stack([0*y+x, y, 0*y+z], -1).astype(np.float32); d = f(p); i = np.argmax(d < 0); return float(y[i])
def brasao(p):                                      # pata dourada: peito e manga
    out = np.zeros(p.shape[:-1], np.float32)
    def pata(u, v, r):
        d = (np.hypot(u, (v+.22*r)*1.12) < .4*r); 
        for a, b in ((-.52, .2), (-.19, .5), (.19, .5), (.52, .2)): d |= np.hypot((u-a*r)*1.25, v-b*r) < .17*r
        return d|(np.abs(np.hypot(u, v)-r) < .07*r)
    f = (p[..., 1] < -.05); out[pata(p[..., 0]-.062, p[..., 2]-.505, .021)&f] = 1
    ax = un(A(.088, -.003, -.123)); sd = p-A(.12, .015, .575); t = sd@ax; o = sd@un(A(.123, 0, .088)); out[pata(p[..., 1]-.005, .078-t, .035)&(o > .035)] = 1; return out
def tube(pts, r, n=10):
    P = np.array(pts, np.float32); r = np.broadcast_to(np.asarray(r, np.float32), len(P)); T = un(np.gradient(P, axis=0)); a = un(np.cross(T, A(.3, .9, .2))); b = np.cross(T, a); t = np.linspace(0, 2*np.pi, n, endpoint=False)
    V = (P[:, None]+r[:, None, None]*(a[:, None]*np.cos(t)[:, None]+b[:, None]*np.sin(t)[:, None])).reshape(-1, 3); F = []
    for i in range(len(P)-1):
        for j in range(n): k = (j+1) % n; F += [(i*n+j, i*n+k, i*n+n+k), (i*n+j, i*n+n+k, i*n+n+j)]
    m = len(V); V = np.r_[V, P[:1], P[-1:]]; e = (len(P)-1)*n
    for j in range(n): k = (j+1) % n; F += [(m, k, j), (m+1, e+j, e+k)]
    return V, np.array(F)
def box_mesh(c, h):
    s = np.array([(i, j, k) for k in (-1, 1) for j in (-1, 1) for i in (-1, 1)], np.float32); Q4 = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    V = np.concatenate([s[list(q)] for q in Q4])*A(*h)+A(*c); return V, np.concatenate([[(4*i, 4*i+1, 4*i+2), (4*i, 4*i+2, 4*i+3)] for i in range(6)])
def join(l):
    o = 0; V = []; F = []
    for v, f in l: V.append(v); F.append(np.asarray(f)+o); o += len(v)
    return np.concatenate(V), np.concatenate(F)
def chao(c, mat='plastico', cor='14161c'): c.add('Chao', np.array([(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], np.float32), np.array([(0, 1, 2), (0, 2, 3)]), srgb(cor), mat)
if __name__ == '__main__':
    import sys, time, cv2
    if 'pose' in sys.argv: POSE[:] = [(rot('z', -24)@rot('x', -92)).astype(np.float32), (rot('z', 4)@rot('x', -82)).astype(np.float32)]
    t = time.time(); E.Q = float(sys.argv[2]); c = guaxinim(np.random.default_rng(1), float(sys.argv[3])); print('modelo %.0fs' % (time.time()-t), flush=True); chao(c)
    L = [(-1.2, -1.9, 1.9, .35, 9, 8, 7), (1.6, -1.2, 1.1, .4, 2.2, 2.8, 4.2), (1.1, 1.5, 1.5, .25, 11, 4, 3), (-1.3, 1.4, 1.4, .25, 4, 6, 11)]
    spp = int(sys.argv[4])
    for nome, w, h, eye, at, fov in [('frente', 800, 900, (0, -3.4, .62), (.07, 0, .5), 18.5), ('rosto', 900, 780, (.0, -2.2, .84), (0, 0, .835), 14), ('lado', 700, 900, (-3.2, -1.0, .62), (0, .05, .5), 18.5)]:
        if nome in sys.argv[5:]: cv2.imwrite(sys.argv[1]+nome+'.png', tone(render(c, w, h, spp, eye, at, fov, L, sky=(.02, .022, .03, 0, 0, 0)))[..., ::-1]); print(nome, '%.0fs' % (time.time()-t), flush=True)
