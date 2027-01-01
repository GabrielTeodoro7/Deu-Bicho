"""O Faxineiro: feito de esfregao molhado, de pe dentro do proprio balde. Cabeca nao tem: o rosto boia na agua.  python3 m_faxineiro.py saida.glb 1"""
from monstro import *
BL, BC_, ZA = (.180, .250), A(0, -.02, 0), .385       # meia largura e meio comprimento do balde; altura da agua
H = [A(0, .175, .36), A(0, .255, .92), A(0, .150, 1.42), A(0, -.02, 1.76)]; OM, CO, PU = A(.285, .115, 1.475), A(.455, .190, 1.035), A(.430, -.030, .610)
GF = (0., .95, 2.05, -2.05, -.95); GM = (.95, 1.65, 2.55, -2.55, -1.65, -.95); FS = 1.32; FC = A(0, -.055, ZA-.040); FQ = R(-90).astype(np.float32)
def balde(p):
    z = p[..., 2]; q = p-BC_; k = np.interp(z, [.09, .46], [.84, 1.04]); rq = lambda e: smax(np.abs(q[..., 0])-(BL[0]*k-e), np.abs(q[..., 1])-(BL[1]*k-e), .09); d = smax(rq(0), np.maximum(z-.46, .085-z), .012); d = smax(d, -smax(rq(.009), .10-z, .02), .003); b = smax(np.abs(rq(-.006))-.010, np.abs(z-.452)-.010, .006); return np.minimum(d, b)+.0025*np.exp(-((z-.19)/.004)**2)
def cara(p0):                                        # mascara de afogado, olhando para cima
    p = (p0-FC)@FQ/FS; m = mir(p); d = ell(p, (0, .055, .012), (.082, .080, .112)); d = smin(d, ell(p, (0, .030, -.062), (.054, .062, .062)), .04); d = smin(d, path(m, [(.006, -.028, .040), (.030, -.026, .050), (.058, -.002, .040)], [.007, .009, .007], .01), .016); d = smin(d, path(p, [(0, -.024, .036), (0, -.046, -.014), (0, -.034, -.024)], [.008, .013, .008], .01), .014)
    d = smin(d, ell(m, (.046, -.004, -.020), (.022, .020, .018)), .02); d = smax(d, -ell(m, (.031, -.036, .014), (.020, .026, .016)), .008); d = smin(d, np.hypot(np.hypot(p[..., 0]*1.05, (p[..., 2]+.064)*.80)-.0235, p[..., 1]+.024+.25*np.abs(p[..., 0]))-.0062, .010); d = smax(d, -ell(p, (0, -.040, -.064), (.0205, .052, .0265)), .004)
    return smax((d-.0008*noise(p, 55)-.0012*np.exp(-(noise(p, 24)/.06)**2))*FS, .325-p0[..., 2], .004)
FIO = lambda V, N: mix(mix(srgb('8b8272'), srgb('57503f'), sm(-.6, 1.1, noise(V*A(1, 1, .35), 14))), srgb('1c1814'), .8*sm(.1, 1.4, noise(V+3, 9)+.5*noise(V, 70)))
def modelo(q_):
    E.Q = q_; b = Bicho('Faxineiro'); g = np.random.default_rng(8); muito = q_ < 1.3; k_ = 1. if muito else .5
    b.osso('raiz', None, O, (0, 0, .1)).osso('balde', 'raiz', (0, 0, .09), (0, 0, .4)).osso('agua', 'balde', (0, -.02, ZA), (0, -.2, ZA)).osso('rosto', 'agua', FC, FC+A(0, -.08, 0)).osso('boca', 'rosto', FC+A(0, .02, .01), FC+A(0, -.09, .02))
    for l, s in (('E', 1), ('D', -1)): [b.osso('roda%s%s' % (n, l), 'balde', (s*.135, y, .085), (s*.135, y+.02, .02)) for n, y in (('F', -.215), ('T', .175))]
    [b.osso('haste%d' % (i+1), 'haste%d' % i if i else 'balde', H[i], H[i+1]) for i in range(3)]; b.osso('cabeca', 'haste3', H[3], (0, -.13, 1.86)); K = A(0, -.115, 1.855)
    for i, a in enumerate(GF): d = A(np.sin(a), -np.cos(a), 0); b.osso('franja%da' % i, 'cabeca', K+d*.09, K+d*.17+A(0, 0, -.20)).osso('franja%db' % i, 'franja%da' % i, K+d*.17+A(0, 0, -.20), K+d*.18+A(0, 0, -.42))
    for i, a in enumerate(GM): d = A(np.sin(a), -np.cos(a)*.7, 0); o = A(0, .10, 1.50)+d*.15; b.osso('manto%da' % i, 'haste2', o, o+d*.09+A(0, 0, -.28)).osso('manto%db' % i, 'manto%da' % i, o+d*.09+A(0, 0, -.28), o+d*.12+A(0, 0, -.60))
    for s, l in LADOS:
        k = A(s, 1, 1); b.osso('braco'+l, 'haste2', OM*k, CO*k).osso('antebraco'+l, 'braco'+l, CO*k, PU*k).osso('mao'+l, 'antebraco'+l, PU*k, PU*k+A(0, 0, -.09)); b.polo['braco'+l] = (0, 1, 0)
        for i in range(4): a = PU*k+A(.012*s*(i % 2), -.048+.032*i, -.075); m = a+A(s*.006*(i-1.5), .010*(i-1.5), -.150); b.osso('dedo%d%s1' % (i, l), 'mao'+l, a, m).osso('dedo%d%s2' % (i, l), 'dedo%d%s1' % (i, l), m, m+A(s*.004*(i-1.5), .008*(i-1.5), -.170))
    # balde
    AM = tinta('b8901c', '7d5f12', 9, '1e1610', .9); b.sdf(balde, (-.22, -.31, .07), (.22, .27, .48), .0062, 7500/q_**.5, lambda V, N: mix(AM(V, N), srgb('1a1610'), .85*sm(.30, .12, V[:, 2]+.06*noise(V, 12))), 'couro', 'balde')
    for s in (-1, 1): V, F = letras('PISO', .19, 22) if s < 0 else letras('LIMPO', .19, 22); Q = R(0, 0, 90*s); v = V@Q.T+A(s*.205, -.02, .30); v[:, 0] = s*(BL[0]*np.interp(v[:, 2], [.09, .46], [.84, 1.04])+.0035); b.add(v, F, '1c1612', 'papel', 'balde')
    for l, s in (('E', 1), ('D', -1)):
        for n, y in (('F', -.215), ('T', .175)): o = A(s*.135, y, 0); b.add(*torno([(.0005, -.013), (.030, -.013), (.036, -.008), (.036, .008), (.030, .013), (.0005, .013)], 16, R(0, 90), o+A(0, .014, .036)), PRETO, 'couro', 'roda'+n+l); [b.add(*cxr(o+A(e*.019, .008, .056), (.0025, .014, .030), .002), FERRO, 'molhado', 'roda'+n+l) for e in (-1, 1)]; b.add(*cxr(o+A(0, 0, .088), (.024, .024, .006), .003), FERRO, 'molhado', 'roda'+n+l)
    zz = .47; b.add(*cxr((0, .150, zz+.03), (.165, .008, .055), .006), AM, 'couro', 'balde').add(*cxr((0, .235, zz+.03), (.165, .008, .055), .006), AM, 'couro', 'balde')      # espremedor
    for s in (-1, 1): b.add(*cxr((s*.165, .192, zz+.03), (.008, .050, .055), .006), AM, 'couro', 'balde'); b.add(*tube([(s*.178, .20, .50), (s*.185, .215, .62), (s*.185, .26, .74)], .010, 8), FERRO, 'molhado', 'balde')
    b.add(*tube([(-.19, .262, .745), (.19, .262, .745)], .013, 10), '8c1b1d', 'couro', 'balde'); [b.add(*tube([(-.15, y, zz+.045), (.15, y, zz+.045)], .018, 10), PRETO, 'couro', 'balde') for y in (.170, .215)]
    t = np.linspace(0, 2*np.pi, 40, endpoint=False); an = [(r, .0022*np.sin(r*150)) for r in np.linspace(.0005, 1, 9)]; Vv = []
    for r, z in an: u = np.sign(np.cos(t))*np.abs(np.cos(t))**.55, np.sign(np.sin(t))*np.abs(np.sin(t))**.55; Vv.append(np.stack([u[0]*r*BL[0]*.985, u[1]*r*BL[1]*.985-.02, 0*t+ZA+z], 1))
    i = (np.arange(8)[:, None]*40+np.arange(40)).ravel(); j = (np.arange(8)[:, None]*40+(np.arange(40)+1) % 40).ravel(); b.add(np.concatenate(Vv), np.r_[np.c_[i, i+40, j+40], np.c_[i, j+40, j]][:, ::-1], lambda V, N: mix(srgb('15181a'), srgb('2c2a22'), sm(-.3, 1.4, noise(V, 20))), 'molhado', 'agua')
    def cor_c(V, N):
        p = (V-FC)@FQ/FS; m = mir(p); k = tinta('9aa396', '6f7f7c', 12, '39434a', .6)(V, N); k = mix(k, srgb('4b5a70'), .5*np.exp(-(noise(V+1, 26)/.06)**2)); k = mix(k, srgb('1a1a20'), .85*sm(1.25, .85, ln((m-A(.031, -.030, .014))/A(.022, .05, .018)))); k = mix(k, srgb('4a3a4c'), .7*sm(1.5, 1.1, ln((p-A(0, -.03, -.064))/A(.030, .06, .036)))); return mix(k, srgb('050406'), 1.*(ln((p-A(0, 0, -.064))/A(.0215, 1, .028)) < 1)*(p[:, 1] > -.022))
    b.sdf(cara, FC-A(.13, .19, .02), FC+A(.13, .18, .10), .0032, 6500/q_**.5, cor_c, 'carne', lambda V: (lambda j: dict(boca=j, rosto=1-j))(sm(-.056, -.070, ((V-FC)@FQ)[:, 2]/FS)), .5)
    for s in (-1, 1): o = FC+FQ@A(s*.031, -.012, .014)*FS; b.add(*bola(o, .0155*FS, FQ, 14, 9), lambda V, N: mix(srgb('d6d8cc'), srgb('7a6a68'), sm(.9, .2, N[:, 2])), 'olho', 'rosto'); b.add(*torno([(.0085, .0190), (.0078, .0202), (.0036, .0210), (.0004, .0212)], 12, None, o+A(s*-.0015, -.0015, 0)), lambda V, N: mix(srgb('bfe8ff'), srgb('02060a'), sm(.0040, .0032, ln((V-o)[:, :2]-A(s*-.0015, -.0015)))), 'luz', 'rosto')
    for i in range(6): V, F = dente(FC+FQ@A(-.0125+.005*i, -.010, -.0400)*FS, (1, 0, 0), (0, 0, 1), 1, .0031, .012, .4, 7, .8); b.add((V-V[0])@R(90).T+V[0], F, DENTE, 'dente', 'rosto')
    # espinha: tres cabos torcidos, abracadeiras, cabide de ombro
    c = curva([H[0]-A(0, 0, .10)]+H, 40); T = un(np.gradient(c, axis=0)); u = np.tile(A(1, 0, 0), (40, 1)); v = np.cross(T, u); a = np.linspace(0, 2.2*np.pi, 40); hs = ['haste1', 'haste2', 'haste3']
    pw = lambda V: (lambda z: dict(balde=0*z, haste1=sm(1.02, .84, z), haste2=sm(.84, 1.02, z)*sm(1.50, 1.34, z), haste3=sm(1.34, 1.50, z)))(V[:, 2])
    for k, cr in enumerate(('7a5a34', '8c2a22', '3a5a6a')): f = a+k*2*np.pi/3; b.add(*tube(c+(np.cos(f)[:, None]*u+np.sin(f)[:, None]*v)*.021, .0150, 9), tinta(cr, '3a2c20', 16, '14100c', .7), 'couro', pw)
    for i in (7, 15, 22, 30, 37): Q = mira((0, 0, 1), T[i]).astype(np.float32); b.add(*torno([(.040, -.012), (.044, -.010), (.044, .010), (.040, .012)], 16, Q, c[i]), FERRO, 'molhado', pw)
    b.add(*tube([OM*A(-1, 1, 1), A(-.12, .150, 1.50), A(0, .160, 1.49), A(.12, .150, 1.50), OM], [.017, .018, .020, .018, .017], 10), tinta('7a5a34', '4a3522', 16, '14100c', .7), 'couro', 'haste2')
    # cabeca: garra de metal e a cabeleira
    b.add(*cxr(K+A(0, 0, .012), (.145, .030, .016), .006, R(8)), FERRO, 'molhado', 'cabeca').add(*tube([H[3]+A(0, .02, -.03), K], [.020, .024], 10), FERRO, 'molhado', 'cabeca'); [b.add(*bola(K+A(s*.12, 0, .032), .013, n=8, m=6), CROMO, 'molhado', 'cabeca') for s in (-1, 1)]
    def fiar(n, raiz_, grupos, nome, base_osso, comp, r, semente, dir_y=1.):
        h = np.random.default_rng(semente); L = {}
        for i in range(int(n*k_)):
            a = h.uniform(-np.pi, np.pi) if dir_y == 1 else h.uniform(.75, 2*np.pi-.75); w = np.array([np.cos((a-x)/2)**2 for x in grupos]); gi = int(np.argmax(w)); d = A(np.sin(a), -np.cos(a)*dir_y, 0); o = raiz_(a, h); c_ = comp*h.uniform(.50, 1.15); fora = h.uniform(.05, .13); e = A(*h.normal(size=3))*.022; pt = curva([o-d*.03+A(0, 0, .004), o+d*fora*.45+A(0, 0, .016), o+d*fora*.95+A(0, 0, -.10*c_), o+d*(fora+.02)+A(0, 0, -.48*c_)+e, o+d*(fora+.025)+A(0, 0, -c_)+e*1.8], 9); esp = r*h.uniform(.75, 1.25); L.setdefault(gi, []).append(tube(pt, [esp*.8, esp, esp*1.1, esp, esp*1.08, esp, esp*1.05, esp*.95, esp*.5], 5))
        for gi, l in L.items():
            V, F = join(l); za, zb = b.B['%s%da' % (nome, gi)][1][2], b.B['%s%db' % (nome, gi)][1][2]
            b.add(V, F, FIO, 'tecido', lambda V, za=za, zb=zb, gi=gi: (lambda p, q: {base_osso: 1-p, '%s%da' % (nome, gi): p*(1-q), '%s%db' % (nome, gi): p*q})(sm(za+.02, za-.07, V[:, 2]), sm(zb+.10, zb-.10, V[:, 2])))
    fiar(135, lambda a, h: K+A(.135*np.sin(a)*h.uniform(.3, 1), -.022*np.cos(a), 0), GF, 'franja', 'cabeca', .46, .0090, 1)
    fiar(150, lambda a, h: A(.215*np.sin(a), .135-.045*np.cos(a), 1.505+h.uniform(-.03, .02)), GM, 'manto', 'haste2', .66, .0100, 2, .8)
    # bracos: cabo, cotovelo de rosca, punho amarrado; dedos sao mechas
    for s, l in LADOS:
        k = A(s, 1, 1); b.add(*tube([OM*k, CO*k], .0165, 10), tinta('7a5a34' if s > 0 else '3f6474', '3a2c20', 16, '14100c', .7), 'couro', 'braco'+l).add(*tube([CO*k, PU*k+A(0, 0, .02)], .0155, 10), tinta('8c2a22' if s > 0 else '7a5a34', '3a2c20', 16, '14100c', .7), 'couro', 'antebraco'+l)
        for o, r, n in ((OM*k, .034, 'braco'+l), (CO*k, .030, 'antebraco'+l)): b.add(*bola(o, r, n=14, m=9), FERRO, 'molhado', n); b.add(*tube([o-A(.05, 0, 0), o+A(.05, 0, 0)], .008, 7), CROMO, 'molhado', n)
        b.sdf(lambda p: smin(cone(p, PU*k+A(0, 0, .03), PU*k+A(0, 0, -.05), .022, .040), box(p, PU*k+A(0, 0, -.060), (.024, .058, .020), .014), .02)-.004*np.sin(p[..., 2]*260+noise(p, 12)*3), PU*k-A(.06, .09, .11), PU*k+A(.06, .09, .07), .0052, 900, FIO, 'tecido', 'mao'+l)
        h = np.random.default_rng(20+s)
        for i in range(4):
            a, m = (A(*b.B['dedo%d%s%d' % (i, l, e)][1]) for e in (1, 2)); f = A(*b.B['dedo%d%s2' % (i, l)][2]); pt = curva([a+A(0, 0, .035), a, (a+m)/2, m, (m+f)/2, f], 11); u = un(np.cross(m-a, A(0, 1, 0))); v = un(np.cross(m-a, u)); x = np.linspace(0, 1, 11)
            for j in range(3): fa = j*2.094+x*9+i; b.add(*tube(pt+(np.cos(fa)[:, None]*u+np.sin(fa)[:, None]*v)*(.0095*(1-.55*x))[:, None], .0105*(1-.68*x**1.5), 6), FIO, 'tecido', ['mao'+l, 'dedo%d%s1' % (i, l), 'dedo%d%s2' % (i, l)])
            no = m+A(0, 0, .004); b.add(*bola(no, .0165, n=9, m=7), FIO, 'tecido', ['dedo%d%s1' % (i, l), 'dedo%d%s2' % (i, l)])
    # placa de piso molhado pendurada no peito
    Q = R(-7); o = A(0, -.045, 1.18); pl = np.float32([(-.060, 0, .21), (.060, 0, .21), (.150, 0, -.21), (-.150, 0, -.21)]); V = np.r_[pl+A(0, -.005, 0), pl+A(0, .005, 0)]; F = np.array([(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7)]+[x for i in range(4) for x in ((i, (i+1) % 4, (i+1) % 4+4), (i, (i+1) % 4+4, i+4))]); V2 = V[F].reshape(-1, 3); b.add(V2@Q.T+o, np.arange(len(V2)).reshape(-1, 3), lambda V, N: AM(V, N)*1.15, 'couro', 'manto0a' if 0 else 'haste2')
    for t_, L, z, al in (('CUIDADO', .135, .130, 18), ('PISO', .130, -.075, 20), ('MOLHADO', .215, -.150, 20)): V, F = letras(t_, L, al); b.add((V+A(0, -.0072, z))@Q.T+o, F, '1a1410', 'papel', 'haste2')
    for V, F in (torno([(.0005, 0), (.017, 0), (.017, .002), (.0005, .002)], 12, R(90), (.030, -.0060, .075)), tube([(.020, -.0072, .058), (-.010, -.0072, .025), (-.045, -.0072, .012)], .0085, 5), tube([(-.010, -.0072, .025), (.040, -.0072, .010)], .0065, 5), tube([(.012, -.0072, .050), (-.030, -.0072, .066)], .0055, 5)): b.add(np.asarray(V)@Q.T+o, F, '1a1410', 'papel', 'haste2')
    for s in (-1, 1): b.add(*tube([A(s*.045, 0, .200)@Q.T+o, (s*.085, .06, 1.50)], .004, 5), '8c1b1d', 'tecido', 'haste2')
    b.add(*tube([A(-.21, .21, .47), A(-.215, .20, .60), A(-.205, .19, .68)], [.040, .038, .012], 10), tinta('7fa8a0', '4f7a78', 14, '20201c', .5), 'molhado', 'balde').add(*cxr((-.207, .175, .70), (.012, .030, .012), .004), '8c1b1d', 'couro', 'balde')       # borrifador
    return b
def dirs(m, s): return dict(baixo=R(0), chao=R(-18), frente=R(-85), cima=R(-150), garra=R(-75)@R(0, 0, 35*s))[m]
def pose(b, bal=(0, 0, 0), db=(0, 0, 0), h1=(0, 0, 0), h2=(0, 0, 0), h3=(0, 0, 0), cab=(0, 0, 0), nivel=.85, ro=(0, 0, 0), sai=0., boca=0., E_=(.44, -.14, .62), D_=(-.44, -.14, .62), me='baixo', md='baixo', cu=(10, 10), ab=0, giro=0, vert=None):
    P = dict(raiz=(R(0, 0, giro), O), balde=(R(*bal), db)); G = b.giro(P, 'balde'); G0 = R(0, 0, giro); n = mira(G@A(0, 0, 1), A(0, 0, 1)); from scipy.spatial.transform import Rotation as Rt; P['agua'] = (G.T@Rt.from_rotvec(Rt.from_matrix(n).as_rotvec()*nivel).as_matrix()@G, O); P['rosto'] = (R(*ro), (0, 0, sai)); P['boca'] = (R(boca), (0, -.022*boca/20, -.004*boca/20))
    if vert is not None: b.mundo_(P, 'haste1', G0@R(*vert))
    else: P['haste1'] = (R(*h1), O)
    P['haste2'] = (R(*h2), O); P['haste3'] = (R(*h3), O); P['cabeca'] = (R(*cab), O)
    for (s, l), t, m, c in zip(LADOS, (E_, D_), (me, md), cu):
        b.ik(P, ('braco'+l, 'antebraco'+l, 'mao'+l), G0@A(*t), G0@A(.5*s, 1, .3), G0@dirs(m, s))
        for i in range(4): P['dedo%d%s1' % (i, l)] = (R(c*.8+ab*(i-1.5)*.0, -s*ab*.3)@R(-ab*(i-1.5)), O); P['dedo%d%s2' % (i, l)] = (R(c*1.3), O)
    return P
def veste(b, ps):
    for i in range(5): cadeia(ps, b.B, ['franja%da' % i, 'franja%db' % i], 62+7*i, 3.6, .9)
    for i in range(6): cadeia(ps, b.B, ['manto%da' % i, 'manto%db' % i], 46+6*i, 4.2, .8)
    for P, r in ps:                                   # o pano arrasta no chao e nao entra no balde
        for i in range(6):
            z = b.onde(P, 'manto%db' % i, b.B['manto%db' % i][2])[2]
            if z < .06: G = b.giro(P, 'manto%da' % i); a = GM[i]; e = np.array([np.cos(a), np.sin(a), 0]); M = rodr(e, -min(1.2, (.06-z)*3.2)); P['manto%db' % i] = (G.T@M@b.giro(P, 'manto%db' % i), O)
    return ps
def faz(b, ks, n, laco=False, extra=None):
    ps = molas(ks, n, laco)
    if extra: ps = [extra(f, P, r) for f, (P, r) in enumerate(ps)]
    if laco: ps[-1] = ps[0]
    return veste(b, ps)
def anda(b, corre=False):                            # as maos fincam no chao e puxam o balde como quem rema
    n, v, ap = (18, 2.9, .44) if corre else (42, .8, .56); L = v*n/FPS*ap; ps = []
    for f in range(n+1):
        t = (f % n)/n; w = 2*np.pi*t; s, c = np.sin(w), np.cos(w)
        if corre: (ye, ze, _), (yd, zd, _) = passada(t, L, ap, .42), passada(t+.12, L, ap, .42); P = pose(b, (-7+8*np.sin(w-.6), 0, 3*np.sin(2*w)), (0, .04*c, .035+.035*np.sin(w-.4)), vert=(30+9*np.sin(w-.2), 0, 0), h2=(16+8*c, 0, 0), h3=(-16-10*c, 0, 0), cab=(-14, 8*s, 0), nivel=.5, boca=14+8*s, sai=.02, E_=(.44, -.52+ye, .42+ze), D_=(-.44, -.52+yd, .42+zd), me='chao', md='chao', cu=(-20 if ze else 24, -20 if zd else 24), ab=8)
        else: (ye, ze, _), (yd, zd, _) = passada(t, L, ap, .16), passada(t+.5, L, ap, .16); P = pose(b, (1.5*np.sin(2*w), 0, 6*np.sin(w-.5)), (0, 0, 0), vert=(9+3*np.cos(2*w), 5*s, 9*c), h2=(8, 2*s, 5*c), h3=(6, 0, -6*c), cab=(6+4*np.sin(2*w-1), 9*np.sin(w-1), 0), boca=2, E_=(.44, -.30+ye, .405+ze), D_=(-.44, -.30+yd, .405+zd), me='chao', md='chao', cu=(-14 if ze else 18, -14 if zd else 18), ab=5)
        for j, k in enumerate(('FE', 'FD', 'TE', 'TD')): P['roda'+k] = (R(0, 0, (22 if j == 1 else 6)*np.sin(w*(3 if j == 1 else 1)+j)), O)
        ps.append((P, O))
    ps[-1] = ps[0]; return veste(b, ps)
def clipes(b):
    p = lambda **k: pose(b, **k); chE, chD = (.42, -.26, .345), (-.42, -.26, .345)
    A0 = p(vert=(10, 0, 0), h2=(16, 0, 0), h3=(26, 0, 0), cab=(22, 0, 0)); A1 = p(vert=(7, 2, 3), h2=(12, 0, 2), h3=(20, 0, 0), cab=(14, 0, 0), boca=7, sai=.004); A2 = p(vert=(6, 2, 3), h2=(10, 0, 2), h3=(16, 0, 0), cab=(4, 0, 0), ro=(0, 0, 32), boca=2, sai=.012); A3 = p(vert=(6, 2, 3), h2=(10, 0, 2), h3=(16, 0, 0), cab=(4, 0, 0), ro=(0, 0, -30), boca=2, sai=.012)
    parado = faz(b, [(0, A0), (26, A0), (56, A1), (66, A1), (69, A2), (84, A2), (88, A3), (102, A3), (118, A0), (128, A0)], 128, True)
    # aviso: torce a cabeca no espremedor de cima do balde, para, e as mechas se abrem: nao tem nada atras
    T1 = p(vert=(26, 0, 0), h2=(26, 0, 0), h3=(22, 0, 0), cab=(20, 0, 0), E_=(.22, -.40, .92), D_=(-.22, -.40, .92), me='frente', md='frente', cu=(40, 40), boca=3); T2 = p(vert=(26, 0, 0), h2=(26, 0, 0), h3=(22, 0, 0), cab=(26, 0, 0), E_=(.12, -.48, .84), D_=(-.12, -.42, .98), me='frente', md='frente', cu=(60, 60), boca=3); T3 = p(bal=(-4, 0, 0), vert=(-6, 0, 0), h2=(-8, 0, 0), h3=(-14, 0, 0), cab=(-26, 0, 0), E_=(.74, -.24, 1.30), D_=(-.74, -.24, 1.30), me='frente', md='frente', cu=(-22, -22), ab=14, boca=20, sai=.03); T4 = p(bal=(-4, 0, 0), vert=(-6, 0, 0), h2=(-8, 0, 0), h3=(-14, 0, 0), cab=(-22, 26, 0), E_=(.74, -.24, 1.30), D_=(-.74, -.24, 1.30), me='frente', md='frente', cu=(-26, -26), ab=16, boca=26, sai=.03)
    aviso = faz(b, [(0, A0), (8, T1), (16, T2), (25, T2), (31, T3), (42, T3), (45, T4), (60, T4)], 60)
    # susto: crava as maos no chao, o balde inteiro vira na sua cara e o rosto sai da agua
    S1 = p(db=(0, .10, 0), vert=(20, 0, 0), h2=(18, 0, 0), h3=(20, 0, 0), cab=(20, 0, 0), E_=(.50, -.10, .42), D_=(-.50, -.10, .42), me='chao', md='chao', cu=(20, 20)); S2 = p(bal=(74, 0, 0), db=(0, -.34, .88), nivel=0, vert=(-44, 0, 0), h2=(-18, 0, 0), h3=(-20, 0, 0), cab=(-20, 0, 0), sai=.20, ro=(0, 0, 0), boca=34, E_=(.52, -.16, .42), D_=(-.52, -.16, .42), me='chao', md='chao', cu=(20, 20), ab=8); S3 = p(bal=(82, 0, 0), db=(0, -.38, .88), nivel=0, vert=(-44, 0, 0), h2=(-18, 0, 0), h3=(-20, 0, 0), cab=(-20, 0, 0), sai=.30, ro=(0, 0, 38), boca=46, E_=(.52, -.16, .42), D_=(-.52, -.16, .42), me='chao', md='chao', cu=(20, 20), ab=8)
    susto = faz(b, [(0, A0), (4, S1), (8, S1), (12, S2), (19, S2), (22, S3), (36, S3)], 36)
    # pegar: as mechas se abrem, enrolam e enfiam na agua
    G1 = p(bal=(-5, 0, 0), db=(0, .06, 0), vert=(-10, 0, -10), h2=(-8, 0, -8), h3=(-4, 0, 0), cab=(-10, 0, 0), E_=(.50, -.30, 1.50), D_=(-.50, .16, 1.62), me='frente', md='cima', cu=(-20, -24), ab=14); G2 = p(bal=(5, 0, 0), db=(0, -.05, 0), vert=(34, 0, 8), h2=(22, 0, 8), h3=(8, 0, 0), cab=(10, 0, 0), E_=(.17, -1.00, .52), D_=(-.17, -1.04, .56), me='frente', md='frente', cu=(-8, -8), ab=12, boca=12); G3 = p(bal=(5, 0, 0), db=(0, -.05, 0), vert=(34, 0, 0), h2=(22, 0, 0), h3=(8, 0, 0), cab=(12, 0, 0), E_=(.11, -.98, .50), D_=(-.11, -1.0, .54), me='frente', md='frente', cu=(68, 68), boca=12); G4 = p(vert=(10, 0, 0), h2=(18, 0, 0), h3=(20, 0, 0), cab=(18, 0, 0), E_=(.12, -.26, .92), D_=(-.12, -.26, .95), me='frente', md='frente', cu=(70, 70), boca=36, sai=.03); G5 = p(bal=(3, 0, 0), vert=(18, 0, 0), h2=(26, 0, 0), h3=(24, 0, 0), cab=(24, 0, 0), E_=(.10, -.14, .70), D_=(-.10, -.14, .74), me='chao', md='chao', cu=(60, 60), boca=8, sai=-.02)
    pegar = faz(b, [(0, A0), (6, G1), (11, G1), (15, G2), (18, G2), (21, G3), (25, G3), (34, G4), (38, G4), (42, G5), (52, G5)], 52)
    # procurar: esfrega o chao de um lado, cheira a agua, esfrega do outro
    def esfrega(f, P, r): return P, r
    Q0 = lambda s, x, y: p(giro=14*s, vert=(18, 6*s, 0), h2=(20, 0, 6*s), h3=(14, 0, 0), cab=(12, 0, 0), boca=3, **{('E_' if s > 0 else 'D_'): (s*x, y, .40), ('D_' if s > 0 else 'E_'): (-s*.42, -.16, .62), ('me' if s > 0 else 'md'): 'chao', 'cu': (22, 22), 'ab': 9})
    procurar = faz(b, [(0, Q0(1, .44, -.62)), (9, Q0(1, .66, -.34)), (18, Q0(1, .38, -.66)), (27, Q0(1, .66, -.36)), (36, Q0(1, .44, -.62)), (46, p(vert=(-4, 0, 0), h2=(-4, 0, 0), h3=(-6, 0, 0), cab=(-10, 0, 0), ro=(0, 0, 40), sai=.02, boca=4)), (60, p(vert=(-4, 0, 0), h2=(-4, 0, 0), h3=(-6, 0, 0), cab=(-10, 0, 0), ro=(0, 0, -40), sai=.02, boca=4)), (72, Q0(-1, .44, -.62)), (81, Q0(-1, .66, -.34)), (90, Q0(-1, .38, -.66)), (99, Q0(-1, .66, -.36)), (108, Q0(-1, .44, -.62)), (122, Q0(1, .44, -.62)), (126, Q0(1, .44, -.62))], 126, True)
    return [('Parado', parado), ('Andar', anda(b)), ('Correr', anda(b, True)), ('Aviso', aviso), ('Susto', susto), ('Pegar', pegar), ('Procurar', procurar)]
if __name__ == '__main__': b = modelo(float(sys.argv[2])); fecha(b, clipes(b), sys.argv[1])
