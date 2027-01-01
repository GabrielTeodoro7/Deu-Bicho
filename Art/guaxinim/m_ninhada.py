"""A Ninhada: um filhote de casca de ovo, 35 cm, olhos demais. A borda quebrada da casca e a dentadura. O jogo espalha varios.  python3 m_ninhada.py saida.glb 1"""
from monstro import *
CX = A(0, 0, .225); RX, RZ = .078, .105                # centro do ovo; a racha fica em RA
RA = .232; QU, JO, TO = A(.034, .006, .150), A(.052, -.026, .086), A(.050, .014, .020); OM, CO, PU = A(.066, -.010, .232), A(.112, .012, .190), A(.112, -.040, .150)
def raio(z): u = np.clip((z-CX[2])/RZ, -1, 1); return RX*np.sqrt(np.maximum(1-u*u, 0))*(1-.16*u)
def dentada(a, s): return .011*np.abs(((a*11/(2*np.pi)+s) % 1)*2-1)+.006*np.abs(((a*19/(2*np.pi)+.3*s) % 1)*2-1)+.004*np.sin(a*3+s*5)
def casca(cima, n=44, m=5):                           # duas faces e a espessura na borda quebrada
    a = np.linspace(0, 2*np.pi, n, endpoint=False); s = .37 if cima else .0; borda = (RA+.013-dentada(a, s)*1.0) if cima else (RA-.012+dentada(a, s)); polo = CX[2]+(RZ if cima else -RZ)*.9995; P = []
    for e in (0, -.0035):
        for t in (np.linspace(0, 1, m) if e == 0 else np.linspace(1, 0, m)): z = polo+(borda-polo)*(1-np.cos(t*np.pi/2))**.95; r = np.maximum(raio(z)+e, .0006); P.append(np.stack([r*np.cos(a), r*np.sin(a), z-e*(-.6 if cima else .6)*(1-t)], 1))
    k = 2*m; i = (np.arange(k-1)[:, None]*n+np.arange(n)).ravel(); j = (np.arange(k-1)[:, None]*n+(np.arange(n)+1) % n).ravel(); F = np.r_[np.c_[i, j, j+n], np.c_[i, j+n, i+n]]; V = np.concatenate(P).astype(np.float32); f = F[:n*(m-1)]; w = np.cross(V[f[:, 1]]-V[f[:, 0]], V[f[:, 2]]-V[f[:, 0]]); F = F if ((V[f[:, 0]]-CX)*w).sum() > 0 else F[:, ::-1]; dentro = np.repeat(np.r_[np.zeros(m), np.ones(m)], n); return V, F, dentro
def modelo(q_):
    E.Q = q_; b = Bicho('Ninhada'); g = np.random.default_rng(12)
    b.osso('raiz', None, O, (0, 0, .1)).osso('corpo', 'raiz', (0, 0, .165), (0, 0, .22)).osso('miolo', 'corpo', (0, 0, .200), (0, -.02, .27)).osso('cabeca', 'corpo', (0, .066, RA), (0, -.05, .30))
    for s, l in LADOS:
        k = A(s, 1, 1); b.osso('coxa'+l, 'corpo', QU*k, JO*k).osso('canela'+l, 'coxa'+l, JO*k, TO*k).osso('pe'+l, 'canela'+l, TO*k, TO*k+A(0, -.04, -.015)).osso('braco'+l, 'miolo', OM*k, CO*k).osso('antebraco'+l, 'braco'+l, CO*k, PU*k).osso('mao'+l, 'antebraco'+l, PU*k, PU*k+A(0, -.03, -.02)); b.polo['braco'+l] = (s, .4, 0)
    def cor(dentro):
        def c(V, N): k = mix(srgb('b9a184'), srgb('8f6f52'), sm(-.6, 1.2, noise(V, 12))); k = mix(k, srgb('4a3020'), .85*sm(.9, 1.5, noise(V, 70))); k = mix(k, srgb('2f2018'), .8*np.exp(-(noise(V+2, 16)/.035)**2)); return mix(k, mix(srgb('a08c86'), srgb('5a2c30'), sm(-.5, 1, noise(V, 30))), dentro)
        return c
    for cima, o in ((0, 'corpo'), (1, 'cabeca')): V, F, d = casca(cima); b.add(V, F, cor(d), 'papel', o)
    V, F = letras('VAL 12/96', .062, 9); r = .0785; a = V[:, 0]/r-.10; b.add(np.stack([(raio(V[:, 2]+.186)+.0012)*np.sin(a), -(raio(V[:, 2]+.186)+.0012)*np.cos(a), V[:, 2]+.186], 1), F, '6a1a2c', 'papel', 'corpo')
    # miolo: membrana molhada e os olhos
    V, F = bola((0, 0, .222), (.066, .066, .062), n=18, m=11); u = un(V-A(0, 0, .222)); V = V+u*(.0045*noise(V, 30))[:, None]; pele_c = lambda V, N: mix(mix(srgb('6f5a5e'), srgb('3a2830'), sm(-.5, 1, noise(V, 28))), srgb('7a2c34'), .5*np.exp(-(noise(V, 40)/.09)**2)); b.add(V, F, pele_c, 'carne', 'miolo'); b.add(*bola((0, -.004, .272), (.040, .040, .016), n=14, m=6), lambda V, N: mix(srgb('5a1c24'), srgb('140406'), sm(.030, .012, np.hypot(V[:, 0], V[:, 1]+.004))), 'molhado', 'miolo')      # goela, so aparece com a tampa aberta
    ol = [(-.30, .10, .0165), (.34, .16, .0140), (.02, .30, .0115), (.02, -.14, .0125), (-.72, .02, .0105), (.78, -.10, .0110), (-.36, -.32, .0085), (.40, -.30, .0080), (-.62, .40, .0075), (.68, .44, .0080), (-1.12, .24, .0080), (1.18, .20, .0085), (.20, -.46, .0060), (-.08, .56, .0060)]
    for i, (a, e, r) in enumerate(ol):
        d = A(np.sin(a)*np.cos(e), -np.cos(a)*np.cos(e), np.sin(e)); o = A(0, 0, .232)+d*(.066, .066, .050)[0]*A(1, 1, .72); olha = un(d*.55+A(g.normal()*.18, -.7, .10+g.normal()*.15)); Q = mira((0, 0, 1), olha).astype(np.float32); b.add(*bola(o, r, Q, 9 if r > .01 else 7, 6 if r > .01 else 5), lambda V, N: mix(srgb('d2c8b0'), srgb('7a3a34'), .8*sm(.35, -.4, (N@olha))), 'olho', 'miolo')
        n = 11 if r > .01 else 7; t = np.linspace(0, 2*np.pi, n, endpoint=False); ir = np.concatenate([np.stack([r*k_*np.cos(t), r*k_*np.sin(t), 0*t+r*z_], 1) for k_, z_ in ((.60, .84), (.56, .90), (.30, 1.0), (.28, 1.005), (.02, 1.02))])@Q.T+o; i_ = (np.arange(4)[:, None]*n+np.arange(n)).ravel(); j_ = (np.arange(4)[:, None]*n+(np.arange(n)+1) % n).ravel(); k = np.repeat(np.stack([srgb('3a1c04'), srgb('ffb02a'), srgb('ff8a10'), srgb('0a0402'), srgb('0a0402')]), n, 0); b.add(ir, np.r_[np.c_[i_, j_, j_+n], np.c_[i_, j_+n, i_+n]], k, 'luz', 'miolo')
        b.add(*tube([o+Q@A(r*1.06*np.cos(t), r*.95*np.sin(t), r*.30) for t in np.linspace(.15, np.pi-.15, 6)], r*.17, 4), pele_c, 'carne', 'miolo')         # palpebra
    # pernas de passarinho e bracos finos
    pe_c = lambda V, N: mix(srgb('8a6a58'), srgb('4a3436'), sm(-.5, 1, noise(V, 40)))
    for s, l in LADOS:
        k = A(s, 1, 1); b.add(*tube(curva([QU*k+A(0, 0, .012), QU*k, (QU+JO)/2*k, JO*k, (JO+TO)/2*k, TO*k], 9), [.0125, .012, .010, .0075, .0085, .0065, .0055, .0055, .0068], 7), pe_c, 'carne', ['coxa'+l, 'canela'+l])
        for a in (-.62, 0, .62, np.pi): L = .046 if abs(a) < 1 else .024; d = A(np.sin(a), -np.cos(a), 0); p0 = TO*k; b.add(*tube([p0, p0+d*L*.5+A(0, 0, -.004), p0+d*L*.85+A(0, 0, -.0135), p0+d*L*1.18+A(0, 0, -.0185)], [.0062, .0052, .0042, .0006], 6), pe_c, 'carne', 'pe'+l)
        b.add(*tube(curva([OM*k*A(.75, 1, 1), OM*k, CO*k, PU*k], 8), [.0085, .0075, .006, .0055, .0065, .005, .0048, .006], 6), pele_c, 'carne', ['braco'+l, 'antebraco'+l])
        for a in (-.5, 0, .5, 1.5*s*-1): d = un(A(np.sin(a), -np.cos(a)*.8, -.45)); p0 = PU*k; b.add(*tube([p0, p0+d*.022, p0+d*.036+A(0, 0, -.006), p0+d*.045+A(0, 0, -.014)], [.0050, .0044, .0034, .0005], 5), pele_c, 'carne', 'mao'+l)
    return b
def pose(b, h=0, inc=(0, 0, 0), dx=(0, 0), tampa=6, mi=(0, 0, 0), sobe=0., E_=(.105, -.060, .165), D_=(-.105, -.060, .165), m=(0, 0), cai=0.):
    P = dict(corpo=(R(*inc), (dx[0], dx[1], h)), miolo=(R(*mi), (0, 0, sobe)), cabeca=(R(-tampa), (0, 0, -cai)))
    for (s, l), t, a in zip(LADOS, (E_, D_), m): b.ik(P, ('braco'+l, 'antebraco'+l, 'mao'+l), t, (s, .5, .4), R(a))
    return P
def faz(b, ks, n, laco, pes):
    ps = molas(ks, n, laco)
    for f, (P, r) in enumerate(ps):
        if P['cabeca'][0][2, 1] > 0: P['cabeca'] = (np.eye(3), P['cabeca'][1])
        for (s, l), v in zip(LADOS, pes(f)): b.ik(P, ('coxa'+l, 'canela'+l, 'pe'+l), TO*A(s, 1, 1)+A(v[0]*s, v[1], v[2]), (.35*s, -1, .1), R(v[3]))
    if laco: ps[-1] = ps[0]
    return ps
def anda(b, corre=False):
    n, ap, v = (8, .42, 1.4) if corre else (12, .6, .5); L = v*n/FPS*ap; ps = []
    for f in range(n+1):
        t = (f % n)/n; w = 2*np.pi*t; s, c = np.sin(w), np.cos(w)
        if corre: P = pose(b, -.012+.012*np.cos(2*w+1), (20, 9*s, 10*c), (0, 0), 14+11*np.sin(2*w), (-8, 6*np.sin(w-.8), 0), .006, (.105, -.095+.02*c, .235+.02*s), (-.105, -.095-.02*c, .235-.02*s), (-20, -20))
        else: P = pose(b, -.010+.005*np.cos(2*w+.6), (5, 13*s, 9*c), (.010*s, 0), 6+3*np.sin(2*w), (0, 8*np.sin(w-.9), 6*c), .002, (.120, -.03+.02*c, .175), (-.120, -.03-.02*c, .175))
        for (q, l), a in zip(LADOS, (t, t+.5)): y, z, g = passada(a, L, ap, .045 if corre else .028, 30, -10); b.ik(P, ('coxa'+l, 'canela'+l, 'pe'+l), TO*A(q, 1, 1)+A(-.010*q, y, z+max(0, .045*np.sin(np.radians(g)))), (.35*q, -1, .1), R(g))
        ps.append((P, O))
    ps[-1] = ps[0]; return ps
def clipes(b):
    p = lambda **k: pose(b, **k); q = lambda f: ((0, 0, 0, 0), (0, 0, 0, 0)); F0 = p(h=-.012); fechado = p(h=-.100, tampa=0, cai=.017, sobe=-.004, E_=(.022, .0, .205), D_=(-.022, .0, .205))
    # parado: ovo no chao; uma fresta, muitos olhos, e fecha de novo
    parado = faz(b, [(0, fechado), (34, fechado), (38, p(h=-.070, tampa=15, sobe=.004, E_=(.074, -.055, .215), D_=(-.074, -.055, .215))), (58, p(h=-.070, tampa=13, mi=(0, 0, 24), sobe=.004, E_=(.074, -.055, .215), D_=(-.074, -.055, .215))), (62, p(h=-.070, tampa=17, mi=(0, 0, -22), sobe=.004, E_=(.074, -.055, .215), D_=(-.074, -.055, .215))), (78, p(h=-.070, tampa=15, mi=(0, 0, -22), sobe=.004, E_=(.074, -.055, .215), D_=(-.074, -.055, .215))), (81, fechado), (90, fechado)], 90, True, q)
    escala(parado, dict(miolo=[(0, .74), (34, .74), (40, 1), (77, 1), (83, .74), (90, .74)])); parado[-1] = parado[0]
    treme = [(0, F0), (4, p(h=-.040, tampa=2)), (9, p(h=.006, tampa=20, inc=(0, 16, 0), mi=(0, -14, 0), sobe=.008, E_=(.13, -.05, .29), D_=(-.13, -.05, .29)))]+[(12+3*i, p(h=.004-.006*(i % 2), tampa=(4, 24)[i % 2], inc=(0, 16, 0), mi=(0, -14, 0), sobe=.008, E_=(.13, -.05, .29+.012*(i % 2)), D_=(-.13, -.05, .29-.012*(i % 2)))) for i in range(9)]; aviso = faz(b, treme, 39, False, q)       # bate a casca feito castanhola: chama os irmaos
    pulo = lambda f: tuple((.004, trilho(f, [(0, (0, 0, 0)), (7, (0, 0, 0)), (12, (0, -.16, 0)), (40, (0, -.16, 0))])[1], .13*np.sin(np.pi*float(np.clip((f-7)/7, 0, 1))), 30*np.sin(np.pi*float(np.clip((f-7)/7, 0, 1)))) for _ in 'ED')
    susto = faz(b, [(0, F0), (4, p(h=-.060, inc=(12, 0, 0), tampa=0)), (7, p(h=-.060, inc=(12, 0, 0), tampa=0)), (10, p(h=.130, dx=(0, -.10), inc=(-18, 0, 0), tampa=78, sobe=.022, E_=(.15, -.15, .33), D_=(-.15, -.15, .33), m=(-60, -60))), (14, p(h=-.030, dx=(0, -.17), inc=(4, 0, 0), tampa=66, sobe=.022, E_=(.13, -.17, .27), D_=(-.13, -.17, .27), m=(-50, -50))), (20, p(h=-.004, dx=(0, -.17), inc=(4, 10, 0), tampa=82, sobe=.026, mi=(0, 0, 14), E_=(.14, -.16, .29), D_=(-.14, -.16, .29), m=(-50, -50))), (30, p(h=-.008, dx=(0, -.17), inc=(4, -10, 0), tampa=70, sobe=.024, mi=(0, 0, -14), E_=(.14, -.16, .29), D_=(-.14, -.16, .29), m=(-50, -50)))], 30, False, pulo)
    pegar = faz(b, [(0, F0), (5, p(h=-.045, inc=(-14, 0, 0), tampa=30)), (8, p(h=-.045, inc=(-14, 0, 0), tampa=40)), (11, p(h=.090, dx=(0, -.12), inc=(34, 0, 0), tampa=72, sobe=.012, E_=(.075, -.165, .22), D_=(-.075, -.165, .22), m=(-30, -30))), (14, p(h=.0, dx=(0, -.165), inc=(28, 0, 0), tampa=0, sobe=-.004, E_=(.050, -.150, .20), D_=(-.050, -.150, .20), m=(20, 20))), (20, p(h=-.030, dx=(0, -.16), inc=(4, 16, 0), tampa=12, E_=(.050, -.13, .20), D_=(-.050, -.13, .20), m=(20, 20))), (24, p(h=-.026, dx=(0, -.16), inc=(4, -16, 0), tampa=0, E_=(.050, -.13, .20), D_=(-.050, -.13, .20), m=(20, 20))), (28, p(h=-.030, dx=(0, -.16), inc=(4, 14, 0), tampa=12, E_=(.050, -.13, .20), D_=(-.050, -.13, .20), m=(20, 20))), (33, p(h=-.030, dx=(0, -.16), inc=(2, 0, 0), tampa=0)), (36, p(h=-.030, dx=(0, -.16), inc=(2, 0, 0), tampa=0))], 36, False, pulo)
    C = lambda z, y, h=-.010: p(h=h, inc=(16, y, z), tampa=20, sobe=.008, mi=(0, 0, z*.5), E_=(.110, -.080, .150), D_=(-.110, -.080, .150)); procurar = faz(b, [(0, C(34, 10)), (14, C(38, 14)), (17, C(-4, -12, -.03)), (30, C(-6, -14, -.03)), (33, C(-42, 8)), (48, C(-46, 12)), (51, p(h=.004, inc=(-22, 0, -20), tampa=34, sobe=.014, mi=(0, 0, -10))), (66, p(h=.004, inc=(-24, 0, -18), tampa=30, sobe=.014, mi=(0, 0, 14))), (74, C(34, 10)), (80, C(34, 10))], 80, True, q)
    return [('Parado', parado), ('Andar', anda(b)), ('Correr', anda(b, True)), ('Aviso', aviso), ('Susto', susto), ('Pegar', pegar), ('Procurar', procurar)]
if __name__ == '__main__': b = modelo(float(sys.argv[2])); fecha(b, clipes(b), sys.argv[1], 6000)
