"""O Vigia: farda sem ninguem dentro, lanterna no lugar da cabeca, luvas e botas penduradas so pela costura. 2,1 m.  python3 m_vigia.py saida.glb 1"""
from monstro import *
OM, CO, PU = A(.262, .012, 1.575), A(.335, .040, 1.235), A(.352, -.030, .905); LU = A(.358, -.045, .770)       # ombro, cotovelo, punho da manga; a luva comeca 10 cm abaixo
QU, JO, BA = A(.112, .010, .985), A(.122, -.018, .560), A(.128, .030, .215)                                    # a calca acaba em BA; a bota esta solta mais embaixo
TO = A(.130, .030, .135); PE = A(.03, 0, 1.70); CAB = A(0, -.02, 1.845)
def dobra(p, c, f=60, h=.006, r=.12): return h*np.sin((p[..., 2]+.35*np.abs(p[..., 0])+.25*p[..., 1])*f+noise(p, 7)*2.2)*np.exp(-(ln(p-A(*c))/r)**2)
def jaqueta(p):                                      # o ar segura a forma, mas o peito afundou
    q = mir(p); d = path(p, [(0, .022, 1.02), (0, .020, 1.20), (0, .010, 1.42), (0, .012, 1.56)], [.135, .118, .150, .110], .05); d = ell(p, (0, .012, 1.44), (.205, .118, .19)); d = smin(d, ell(p, (0, .020, 1.18), (.158, .108, .20)), .09); d = smin(d, ell(p, (0, .016, .985), (.192, .135, .13)), .08)
    d = smin(d, path(q, [(.05, .012, 1.625), (.19, .012, 1.605), (.262, .012, 1.585)], [.060, .064, .066], .03), .045); d = smin(d, cone(p, (0, .012, 1.60), (0, .004, 1.72), .082, .074), .035)
    d = d+.030*np.exp(-((p[..., 0]/.10)**2+((p[..., 2]-1.36)/.13)**2))*(p[..., 1] < 0)                             # afundado
    d = d+.0042*np.sin(p[..., 2]*62+q[..., 0]*26+noise(p, 5)*2.6)*sm(1.30, 1.12, p[..., 2])*sm(1.00, 1.08, p[..., 2])+.0036*np.sin(np.arctan2(p[..., 0], p[..., 1])*13+noise(p, 4)*2)*sm(1.06, .98, p[..., 2])-.0030*noise(p*A(1, 1, .6), 17)
    return d
def manga(p): q = mir(p); d = path(q, [OM, OM*.5+CO*.5, CO, CO*.45+PU*.55, PU+A(0, 0, -.03)], [.074, .064, .056, .053, .058], .03); return d+dobra(q, CO, 78, .0075, .11)+dobra(q, PU, 95, .0045, .10)+dobra(q, OM, 55, .005, .10)-.0026*noise(p*A(1, 1, .5), 19)
def rombo(p):                                        # rasgos na barriga e nas costas: da para ver o outro lado
    x, z = p[..., 0], p[..., 2]; n = .016*noise(p*A(1, .1, 1), 26); f = np.hypot((x+.072)/.050, (z-1.205-.4*(x+.072))/.092)-1; t = np.hypot((x+.050)/.075, (z-1.235)/.085)-1; return np.where(p[..., 1] < .02, f, t)*.05+n
def farda(p):
    d = smin(jaqueta(p), manga(p), .028); z = p[..., 2]; q = mir(p); corte = np.maximum(np.where(q[..., 0] < .13, z-1.708-.02*sm(-.02, .05, p[..., 1]), -1), np.where(q[..., 0] > .24, PU[2]-z+.010*np.sin(np.arctan2(q[..., 0]-PU[0], p[..., 1])*5+1)+.016*noise(p, 21), .915+.006*np.sin(q[..., 0]*40)-z))
    gola = smax(np.abs(p[..., 0])-.55*np.maximum(z-1.565, 0), p[..., 1]+.02, .004); return smax(smax(smax(np.abs(d)-.0046, corte, .003), np.where(z > 1.565, -gola, -1), .003), -rombo(p), .003)
def calca(p):
    q = mir(p); z = p[..., 2]; d = smin(ell(p, (0, .016, .975), (.170, .118, .10)), path(q, [QU, QU*.5+JO*.5, JO, JO*.45+BA*.55, BA+A(0, 0, -.04)], [.092, .080, .068, .066, .078], .03), .05); d = d+dobra(q, JO, 70, .007, .12)+dobra(q, BA, 80, .0075, .13)+dobra(q, QU, 50, .004, .12)-.0030*noise(p*A(1, 1, .4), 16)
    return smax(np.abs(d)-.0046, np.maximum(z-1.005, BA[2]-.02-z+.014*np.sin(np.arctan2(q[..., 0]-BA[0], p[..., 1])*4)+.020*noise(p, 20)), .003)
def dedos(s):                                        # luva: (base, meio, ponta, raio)
    w = LU*A(s, 1, 1); o = []
    for i in range(4): L = (.150, .170, .162, .130)[i]; a = w+A(0, -.040+.027*i, -.105); o.append((a, a+A(0, (i-1.5)*.005, -L*.5), a+A(-.012*s, (i-1.5)*.010, -L), .0148))
    a = w+A(-.006*s, -.044, -.045); m = a+A(-.004*s, -.038, -.040); o.append((a, m, m+A(-.004*s, -.014, -.045), .0160)); return o
def luva(p, s):
    w = LU*A(s, 1, 1); D = dedos(s); d = smin(cone(p, w+A(0, 0, .030), w+A(0, 0, -.02), .040, .033), box(p, w+A(0, 0, -.068), (.021, .050, .040), .018), .025); d = d-.004*np.exp(-((p[..., 2]-w[2]-.026)/.006)**2)
    for a, m, t, r in D[:4]: d = smin(d, path(p, [a+A(0, 0, .015), a, m, t], [r*1.05, r*1.08, r*1.02, r*.92], .004), .010)
    a, m, t, r = D[4]; d = smin(d, path(p, [w+A(0, -.018, -.022), a, m, t], [.022, r*1.08, r, r*.9], .006), .014)
    for a, m, t, r in D: d = d+.0016*np.sin((p[..., 2]-m[2])*620)*np.exp(-(ln(p-m)/.016)**2)
    for y in (-.020, .005, .030): d = d+.0022*np.exp(-(np.hypot(p[..., 1]-w[1]-y, (np.abs(p[..., 0]-w[0])-.022)*.6)/.0022)**2)*sm(w[2]-.10, w[2]-.09, p[..., 2])*sm(w[2]-.025, w[2]-.04, p[..., 2])   # as tres costuras do dorso
    return smax(smax(d, -cone(p, w+A(0, 0, .06), w+A(0, 0, -.005), .034, .024), .003), p[..., 2]-w[2]-.036, .003)-.0008*noise(p, 45)
def bota(p):
    q = mir(p); d = path(q, [(.130, .030, .185), (.130, .030, .10), (.131, .025, .065)], [.054, .050, .052], .03); d = smin(d, path(q, [(.131, .035, .055), (.133, -.06, .055), (.137, -.145, .048)], [.053, .050, .050], .03), .04); d = d+.003*np.sin(p[..., 2]*150+p[..., 1]*60)*np.exp(-(ln(q-A(.130, -.01, .115))/.05)**2); d = np.where(p[..., 2] < .024, d-.006, d); d = smax(d, .002-p[..., 2], .002); d = smax(d, p[..., 2]-.168, .003); return smax(d, -cone(q, (.130, .030, .25), (.130, .030, .11), .044, .040), .003)
AZUL = tinta('3a4760', '262f44', 8, '101116', .7)
def cor_farda(f):
    def c(V, N): k = AZUL(V, N); k = mix(k, srgb('56617a'), .45*sm(.9, 2.0, noise(V, 60))*sm(-.2, 1, noise(V+4, 6))); d = f(V); return mix(k, srgb('050506'), 1.*(d < -.0005))       # por dentro nao tem nada
    return c
def modelo(q_):
    E.Q = q_; b = Bicho('Vigia'); g = np.random.default_rng(5); n1 = lambda k: max(5, int(k/q_**.5))
    b.osso('raiz', None, O, (0, 0, .1)).osso('quadril', 'raiz', (0, .01, 1.0), (0, .01, 1.10)).osso('coluna', 'quadril', (0, .02, 1.12), (0, .015, 1.28)).osso('peito', 'coluna', (0, .015, 1.32), (0, .01, 1.58)).osso('pescoco', 'peito', (0, .012, 1.66), (0, 0, 1.76)).osso('cabeca', 'pescoco', (0, 0, 1.77), (0, -.05, 1.95))
    for s, l in LADOS:
        k = A(s, 1, 1); b.osso('braco'+l, 'peito', OM*k, CO*k).osso('antebraco'+l, 'braco'+l, CO*k, PU*k).osso('mao'+l, 'antebraco'+l, LU*k, LU*k+A(0, 0, -.1))
        for i, (a, m, t, r) in enumerate(dedos(s)): b.osso('dedo%d%s1' % (i, l), 'mao'+l, a, m).osso('dedo%d%s2' % (i, l), 'dedo%d%s1' % (i, l), m, t)
        b.osso('coxa'+l, 'quadril', QU*k, JO*k).osso('canela'+l, 'coxa'+l, JO*k, BA*k).osso('pe'+l, 'canela'+l, TO*k, (s*.136, -.13, .02)); b.polo['braco'+l] = (0, 1, 0)
    for i in range(3): z = 1.60-.115*i; b.osso('gravata%d' % (i+1), 'gravata%d' % i if i else 'peito', (0, -.125-.012*(i == 0)+.012, z), (0, -.13, z-.115))
    b.osso('chaves', 'quadril', (-.165, -.05, 1.005), (-.17, -.05, .90))
    # farda
    def pf(V):
        x = np.abs(V[:, 0]); s = V[:, 0] > 0; br = sm(.175, .275, x-.35*np.maximum(1.50-V[:, 2], 0)*0); br = np.where(V[:, 2] < 1.48, 1.*(manga(V) < jaqueta(V)-.0), br); br = np.maximum(br*(x > .17), 0); f = sm(CO[2]+.05, CO[2]-.05, V[:, 2]); p = sm(1.18, 1.38, V[:, 2]); q = sm(1.18, 1.02, V[:, 2]); o = dict(peito=p*(1-br), quadril=q*(1-br), coluna=np.maximum(1-p-q, 0)*(1-br))
        for l, m in (('E', s), ('D', ~s)): o['braco'+l] = br*(1-f)*m; o['antebraco'+l] = br*f*m
        return o
    casca = lambda p: smin(jaqueta(p), manga(p), .028); b.sdf(farda, (-.46, -.17, .86), (.46, .19, 1.76), .0050, 22000/q_**.5, cor_farda(casca), 'tecido', pf)
    def pc(V):
        z = V[:, 2]; e = sm(-.03, .03, V[:, 0]); k = sm(1.0, .86, z); f = sm(JO[2]+.06, JO[2]-.06, z); o = dict(quadril=1-k)
        for l, m in (('E', e), ('D', 1-e)): o['coxa'+l] = k*(1-f)*m; o['canela'+l] = k*f*m
        return o
    vaos = lambda p: smin(ell(p, (0, .016, .975), (.170, .118, .10)), path(mir(p), [QU, QU*.5+JO*.5, JO, JO*.45+BA*.55, BA+A(0, 0, -.04)], [.092, .080, .068, .066, .078], .03), .05)
    b.sdf(calca, (-.24, -.15, .16), (.24, .18, 1.02), .0052, 8500/q_**.5, cor_farda(vaos), 'tecido', pc)
    couro = tinta('241f1d', '141213', 12, '4a3a2a', .35)
    for s, l in LADOS:
        w = LU*A(s, 1, 1); nl = ['mao'+l]+['dedo%d%s%d' % (i, l, k) for i in range(5) for k in (1, 2)]
        b.sdf(lambda p: luva(p, s), w-A(.05, .14, .26), w+A(.05, .07, .045), .0030, 4200/q_**.5, tinta('b9b2a4', '8f8676', 20, '2a1c14', .85), 'couro', nl)
        b.sdf(lambda p: bota(p*A(s, 1, 1)), np.minimum(A(.06, -.21, -.005)*A(s, 1, 1), A(.20, -.21, -.005)*A(s, 1, 1)), np.maximum(A(.06, .10, .19)*A(s, 1, 1), A(.20, .10, .19)*A(s, 1, 1)), .0050, 2300/q_**.5, couro, 'couro', 'pe'+l)
        for k in range(5): z = .060+.022*k; b.add(*tube([(s*.130-.020*(-1)**k, -.045+.012*k, z+.045), (s*.130+.020*(-1)**k, -.036+.012*k, z+.062)], .0024, 5), '6a5a44', 'tecido', 'pe'+l)
        # costura: linha vermelha esticada entre o pano e o que devia estar nele
        def fios(a, ra, c_, rc, ossoa, ossoc, n, semente):
            h = np.random.default_rng(semente)
            for i in range(n):
                t = 2*np.pi*i/n+h.normal()*.12; u = t+h.normal()*.5; p0 = a+A(np.cos(t)*ra, np.sin(t)*ra, h.uniform(-.004, .012)); p1 = c_+A(np.cos(u)*rc, np.sin(u)*rc, h.uniform(-.008, .004)); m = (p0+p1)/2+A(*h.normal(size=3)*.007); pt = curva([p0+A(0, 0, .010), p0, m, p1, p1-A(0, 0, .008)], 8); z0, z1 = p0[2], p1[2]; b.add(*tube(pt, .0019, 5), lambda V, N: mix(srgb('b3201c'), srgb('5a1210'), sm(-.5, 1, noise(V, 40))), 'tecido', lambda V, z0=z0, z1=z1: (lambda k: {ossoa: k, ossoc: 1-k})(np.clip((V[:, 2]-z1)/(z0-z1), 0, 1)))
        fios(PU*A(s, 1, 1)+A(0, 0, .004), .052, w+A(0, 0, .034), .034, 'antebraco'+l, 'mao'+l, 9, 3+s); fios(BA*A(s, 1, 1)+A(0, 0, -.018), .068, A(s*.130, .030, .166), .048, 'canela'+l, 'pe'+l, 9, 7+s)
        # dragona, botoes dela, tarja refletiva
        def superficie(P): 
            for _ in range(10): P = P-grad(casca, P, 2e-3)*(casca(P)-.0062)[:, None]
            return P, grad(casca, P, 4e-3).astype(np.float32)
        P, N = superficie(np.stack([np.linspace(.105, .285, 12)*s, np.full(12, .012), np.full(12, 1.68)], 1).astype(np.float32)); V, F, N_ = fita(P, N, .026, .003); b.add(V, F, tinta('a87a2c', '6a4a1c', 20, '1c1208', .7), 'couro', 'peito', N_); o = P[2]+N[2]*.006; b.add(*bola(o, .008, n=8, m=6), '8d7a3a', 'molhado', 'peito')
        t = np.linspace(0, 2*np.pi, 26); c0 = OM*.42+CO*.58; ax = un(CO-OM); u = un(np.cross(ax, A(0, 1, 0))); v = np.cross(ax, u); P, N = superficie(((c0+(np.cos(t)[:, None]*u+np.sin(t)[:, None]*v)*.066)*A(s, 1, 1)).astype(np.float32)); V, F, N_ = fita(P, N, .017, .0016); b.add(V, F, tinta('c9ccc4', '9aa09a', 26, '1c1a18', .7), 'papel', 'braco'+l, N_)
    def cola(P, L, alt, nome, cor, fora=.0075):       # letras coladas na farda; L metros, sinal de y escolhe frente ou costas
        V, F = letras(nome, L, alt); return V, F
    casca2 = casca
    def nas_costas(t, L, z, alt, cor):
        V, F = letras(t, L, alt); V = V*A(-1, 1, 1)+A(0, .20, z); 
        for _ in range(24): V = V-A(0, 1, 0)*(casca2(V)-.0068)[:, None]*.8
        F = F[:, ::-1]; b.add(V, F, cor, 'papel', 'peito', grad(casca2, V, 4e-3).astype(np.float32))
    claro = tinta('d8d6cc', '9c978a', 22, '1a1614', .75); nas_costas('SEGURANÇA', .290, 1.500, 30, claro); nas_costas('HAPPYMART', .155, 1.425, 20, claro)
    for i in range(6):                               # alguem tentou costurar a barriga
        z = 1.140+.027*i; y = lambda x, z: (lambda v: float(v[np.argmax(casca(np.stack([0*v+x, v, 0*v+z], 1).astype(np.float32)) < .004)]))(np.linspace(-.25, .05, 500)); e = .055+.010*(i % 2); a, c_ = (-.072-e, z), (-.072+e*.9, z+.014*(-1)**i); pa, pc_ = A(a[0], y(*a), a[1]), A(c_[0], y(*c_), c_[1]); b.add(*tube(curva([pa+A(-.004, .008, 0), pa, (pa+pc_)/2+A(0, -.010, -.004), pc_, pc_+A(.004, .008, 0)], 10), .0024, 5), 'a81e1a', 'tecido', pf)
    # gola, gravata, botoes, cracha, cinto
    P = np.stack([.080*np.sin(np.linspace(-2.75, 2.75, 40)), .008+.078*np.cos(np.linspace(-2.75, 2.75, 40)), 1.705-.030*np.abs(np.linspace(-1, 1, 40))**4], 1).astype(np.float32); N = un(P-A(0, .008, 1.66)); V, F, N_ = fita(P, N, .022, .0030); b.add(V, F, cor_farda(lambda V: 0*V[:, 0]+1), 'tecido', 'peito', N_)
    for i in range(3):
        z = 1.60-.115*i; w = (.016, .024, .032, .036); y = -.131-.006*i; pr = [(-w[i], y, z), (w[i], y, z), (w[i+1], y-.004, z-.115), (-w[i+1], y-.004, z-.115)]; V = np.float32(pr+([(0, y-.006, z-.165)] if i == 2 else [])); F = np.array([(0, 2, 1), (0, 3, 2)]+([(3, 4, 2)] if i == 2 else [])); V = np.r_[V, V+A(0, .003, 0)]; k = len(V)//2; F = np.r_[F[:, ::-1], F+k]; b.add(V, F, tinta('7a1a1a', '3a0c0e', 14, '100808', .6), 'tecido', 'gravata%d' % (i+1), np.r_[np.tile(A(0, -1, 0), (k, 1)), np.tile(A(0, 1, 0), (k, 1))])
    b.add(*bola((0, -.128, 1.612), (.020, .014, .018), n=10, m=7), '6a1616', 'tecido', 'peito')
    for z in (1.40, 1.30, 1.20, 1.105, 1.02):
        x = .016; y = np.linspace(-.25, 0, 400); y = y[np.argmax(casca(np.stack([0*y+x, y, 0*y+z], 1).astype(np.float32)) < .005)]; b.add(*bola((x, y-.002, z), (.0085, .005, .0085), n=9, m=6), '9a8438', 'molhado', lambda V, z=z: dict(peito=np.full(len(V), sm(1.18, 1.38, z)), quadril=np.full(len(V), sm(1.18, 1.02, z)), coluna=np.full(len(V), max(0, 1-sm(1.18, 1.38, z)-sm(1.18, 1.02, z)))))
    y = np.linspace(-.25, 0, 400); y = float(y[np.argmax(casca(np.stack([0*y+.098, y, 0*y+1.455], 1).astype(np.float32)) < .006)])-.006; Q = R(-4, 0, 8); o = A(.098, y, 1.455); b.add(*cxr(o, (.040, .003, .026), .003, Q), tinta('d2c7ae', '9a8a6a', 40, '4a2a1a', .8), 'papel', 'peito')
    V, F = letras('VIGIA', .040, 12); b.add((V+A(.012, -.0042, .008))@Q.T.astype(np.float32)+o, F, '8c1a18', 'papel', 'peito'); V, F = letras('TURNO: SEMPRE', .062, 14); b.add((V+A(0, -.0042, -.013))@Q.T.astype(np.float32)+o, F, '1c1a18', 'papel', 'peito'); b.add(*cxr(o+A(-.024, -.0035, .004), (.012, .001, .016), .0008, Q), '241a16', 'papel', 'peito')   # a foto do cracha queimou
    t = np.linspace(0, 2*np.pi, 60); ps = np.stack([.186*np.sin(t), .016-.132*np.cos(t), 1.012+0*t], 1).astype(np.float32); V, F, N_ = fita(ps, un(ps-A(0, .016, 1.012)), .021, .003); b.add(V, F, couro, 'couro', 'quadril', N_); b.add(*cxr((0, -.120, 1.012), (.026, .005, .022), .003), CROMO, 'molhado', 'quadril')
    b.add(*cxr((.175, -.055, 1.005), (.022, .020, .052), .006, R(0, 0, 40)), PRETO, 'couro', 'quadril').add(*tube([(.178, -.060, 1.05), (.182, -.062, 1.16)], [.006, .003], 7), PRETO, 'couro', 'quadril'); b.add(*bola((.196, -.074, 1.035), .005, n=7, m=5), srgb('ff2010')*1., 'luz', 'quadril')   # radio ainda ligado
    t = np.linspace(0, 2*np.pi, 17); b.add(*tube(np.stack([0*t-.182, -.055+.026*np.sin(t), .975+.026*np.cos(t)], 1), .0025, 5), CROMO, 'molhado', 'chaves')
    for i in range(5): Q = R(0, 0, 90)@R(0, -30+15*i); d = lambda v: A(-.182+.004*(i-2), -.055, .952)+A(*(Q@np.float64(v))); b.add(*cxr(d((0, 0, -.012)), (.010, .0014, .011), .001, Q), CROMO, 'molhado', 'chaves').add(*cxr(d((0, 0, -.042)), (.0035, .0014, .024), .001, Q), CROMO, 'molhado', 'chaves').add(*cxr(d((.006, 0, -.055)), (.004, .0014, .006), .001, Q), CROMO, 'molhado', 'chaves')
    # pescoco: cabo espiral saindo da gola; cabeca: lanterna, quepe por cima
    t = np.linspace(0, 1, 90); b.add(*tube(np.stack([.030*np.cos(t*2*np.pi*6), .010-.012*t+.030*np.sin(t*2*np.pi*6), 1.60+.215*t], 1), .0085, 7), PRETO, 'couro', lambda V: (lambda k: dict(peito=np.clip(1-2*k, 0, 1), pescoco=1-np.abs(2*k-1), cabeca=np.clip(2*k-1, 0, 1)))(np.clip((V[:, 2]-1.64)/.15, 0, 1)))
    Q = R(90)@R(0, 0, 0); eixo = lambda L: torno([(r, z) for r, z in L], n1(40), R(90), CAB)               # +z do torno vira -y: a lente olha para a frente
    b.add(*eixo([(.0004, -.205), (.046, -.205), (.050, -.200), (.050, -.170), (.046, -.166), (.046, -.050), (.050, -.046), (.052, .010), (.094, .085), (.100, .092), (.100, .150), (.094, .156), (.086, .156), (.084, .120)]), lambda V, N: mix(FERRO(V, N)*.55, srgb('8a8d92'), .5*sm(.8, 1.7, noise(V, 50))), 'molhado', 'cabeca')
    for a in np.linspace(0, 2*np.pi, 18, endpoint=False): b.add(*cxr(CAB+A(.0465*np.cos(a), .105, .0465*np.sin(a)), (.0035, .055, .0035), .001, R(0, -np.degrees(a))), PRETO, 'couro', 'cabeca')
    for a in np.linspace(0, 2*np.pi, 14, endpoint=False): b.add(*cxr(CAB+A(.100*np.cos(a), -.122, .100*np.sin(a)), (.0045, .024, .007), .0015, R(0, -np.degrees(a))), FERRO, 'molhado', 'cabeca')
    def lente(V, N):                                 # o refletor tem iris: a luz olha
        q = V-CAB; r = np.hypot(q[:, 0], q[:, 2]); a = np.arctan2(q[:, 2], q[:, 0]); k = mix(srgb('fff0c4'), srgb('ffb648'), sm(.050, .084, r)); k = mix(k, srgb('d06a10'), .55*sm(.017, .022, r)*sm(.046, .034, r)*(.6+.4*np.sin(a*23))); return mix(k, srgb('0a0402'), sm(.0185, .0155, r))
    b.add(*torno([(r, .118+.030*(1-(r/.085)**2)*-.6) for r in (.0004, .008, .0155, .0185, .024, .031, .038, .046, .056, .068, .085)], n1(44), R(90), CAB), lente, 'luz', 'cabeca')
    qp = lambda p: p-(CAB+A(0, .045, .100)); Qq = R(-9, 7, 3).astype(np.float32)
    def quepe(p):
        q = qp(p)@Qq; r = np.hypot(q[..., 0], q[..., 1]*.94); a = np.interp(q[..., 2], [-.02, .030, .040, .072, .090], [.098, .101, .108, .148, .128]); d = smax((r-a)*.8, np.abs(q[..., 2]-.032)-.054-.018*sm(.02, -.13, q[..., 1]), .012); d = smax(d, -smax(r-a+.010, q[..., 2]-.070, .004), .003); return d-.0022*noise(p, 24)+.003*np.sin(np.arctan2(q[..., 0], q[..., 1])*8)*sm(.05, .08, q[..., 2])
    b.sdf(quepe, CAB+A(-.18, -.14, .04), CAB+A(.18, .24, .26), .0050, 3200/q_**.5, cor_farda(lambda V: 0*V[:, 0]+1), 'tecido', 'cabeca')
    an = np.linspace(-1.15, 1.15, 22); v = np.linspace(0, 1, 7); U, S = np.meshgrid(an, v); sai = .070*np.cos(U/1.15*np.pi/2)**.55*S; P = np.stack([(.099+sai)*np.sin(U), -(.105+sai)*np.cos(U), -.012-.55*sai], -1).reshape(-1, 3).astype(np.float32); i = (np.arange(6)[:, None]*22+np.arange(21)).ravel(); F = np.r_[np.c_[i, i+1, i+23], np.c_[i, i+23, i+22]]; F = F if normals(P, F)[:, 2].mean() > 0 else F[:, ::-1]; n_ = normals(P, F); V = np.r_[P, P-n_*.004]@Qq.T+CAB+A(0, .045, .100); b.add(V, np.r_[F, F[:, ::-1]+len(P)], '0c0c0e', 'molhado', 'cabeca')
    t = np.linspace(-1.3, 1.3, 24); P = np.stack([.104*np.sin(t), -.110*np.cos(t), .004+0*t], 1).astype(np.float32); b.add(*tube((P@Qq.T+CAB+A(0, .045, .100)), .0042, 6), 'a08238', 'molhado', 'cabeca'); o = A(0, -.118, .046)@Qq.T+CAB+A(0, .045, .100); b.add(*cxr(o, (.019, .004, .022), .003, Qq@R(20)), 'a98d3a', 'molhado', 'cabeca').add(*cxr(o+A(0, -.004, .002), (.010, .003, .012), .002, Qq@R(20)), '7a1a18', 'molhado', 'cabeca')
    return b
# ---- atuacao
def palma(l, m, a=0):                                # orientacao da luva no mundo
    s = 1 if l == 'E' else -1; return dict(baixo=R(a), frente=R(0, -90*s)@R(-90+a), pare=R(a)@R(0, 0, 90*s)@R(180), agarra=R(0, 0, 0)@R(-90+a), aponta=R(0, -70*s)@R(-80+a), junta=R(0, 0, 40*s)@R(-60+a))[m]
def pose(b, q=(0, 0, 0), dq=(0, 0, 0), col=(0, 0, 0), pei=(0, 0, 0), cab=(0, 0, 0), alto=0., E_=None, D_=None, me='baixo', md='baixo', ae=0, ad=0, solta=(.0, .0), curl=(14, 14), pe=((0, 0, 0), (0, 0, 0)), polo=((.6, 1, -.2), (-.6, 1, -.2))):
    P = dict(quadril=(R(*q), dq), coluna=(R(*col), O), peito=(R(*pei), O), pescoco=(np.eye(3), (0, 0, alto))); b.mundo_(P, 'cabeca', R(*cab))
    for (s, l), t, m, a, sl, cu, po in zip(LADOS, (E_, D_), (me, md), (ae, ad), solta, curl, polo):
        t = A(s*.40, .02, .93) if t is None else A(*t); b.ik(P, ('braco'+l, 'antebraco'+l, 'mao'+l), t, po); G = b.giro(P, 'antebraco'+l); P['mao'+l] = (G.T@palma(l, m, a), t3(G.T@A(*(sl if np.ndim(sl) else (0, 0, sl)))))
        for i in range(5): c = cu*(1-.08*i) if i < 4 else cu*.5; P['dedo%d%s1' % (i, l)] = (R(0, s*c), O); P['dedo%d%s2' % (i, l)] = (R(0, s*c*1.2), O)
    P['_pe'] = pe; return P
def pisa(b, ps, pes=None):                           # pes[f] = ((x,y,z,giro) E, D); a bota puxa a calca pela linha
    for f, (P, r) in enumerate(ps):
        P.pop('_pe', None)
        for (s, l), v in zip(LADOS, pes(f)): x, y, z = v[:3]; g = v[3] if len(v) > 3 else 0; a = np.radians(g); al = TO*A(s, 1, 1)+A(x*s, y, z)+A(0, .16*(np.cos(a)-1)-.135*np.sin(a), .16*np.sin(a)+.135*(np.cos(a)-1))-A(*r); b.ik(P, ('coxa'+l, 'canela'+l, 'pe'+l), al+A(0, 0, .0), (.12*s, -1, .1), R(g)); d = al-b.onde(P, 'pe'+l); P['pe'+l] = (P['pe'+l][0], t3(b.giro(P, 'canela'+l).T@d))
    return ps
def limpa(ks): return [(f, {k: v for k, v in p.items() if k[0] != '_'}) for f, p in ks]
def veste(b, ps): cadeia(ps, b.B, ['gravata1', 'gravata2', 'gravata3'], 90, 6, .75); return cadeia(ps, b.B, ['chaves'], 120, 4, .85)
PASSO, APOIO, VEL = 34, .62, 1.15; PASSOC, APOIOC, VELC = 17, .42, 3.6
def andar(b, corre=False):                           # ronda: botas de quem manda, o resto pendurado atras
    n, ap, v = (PASSOC, APOIOC, VELC) if corre else (PASSO, APOIO, VEL); L = v*n/FPS*ap; ps = []; pe = []
    for f in range(n+1):
        t = (f % n)/n; w = 2*np.pi*t; c, s = np.cos(w), np.sin(w); at = lambda k: np.sin(w-k); y = [passada(t+.0, L, ap, .16 if corre else .085), passada(t+.5, L, ap, .16 if corre else .085)]; pe.append([(0.01, a, z, g) for a, z, g in y])
        if corre: P = pose(b, (24, 0, 9*c), (0, 0, -.085+.030*np.cos(2*w+.9)), (15, 0, -7*c), (12, 0, -10*c), (6+3*np.sin(2*w), 5*s, 4*c), .0, (.30+.03*s, -.66+.07*at(.4), 1.33+.05*np.sin(2*w)), (-.24+.03*s, -.80-.07*at(.4), 1.43+.05*np.sin(2*w+1)), 'frente', 'frente', 30+8*at(1), 38-8*at(1), ((0, -.05, 0), (0, -.07, .01)), (10+10*s, 14-10*s))
        else: P = pose(b, (3, 2.5*s, 6*c), (.012*s, 0, -.022-.012*np.cos(2*w-.5)), (2, -2*s, -5*c), (-2, -1.5*s, -7*c), (10+2*np.sin(2*w+1), 4*np.sin(w-.8), 26*np.sin(w-.5)), 0, (.40, .03+.20*c, .95+.03*c*c), (-.40, .03-.20*c, .95+.03*c*c), 'baixo', 'baixo', -26*at(-1.0)*-1, 26*at(-1.0)*-1, ((0, .03*at(1.2), -.012*abs(s)), (0, -.03*at(1.2), -.012*abs(s))), (18+8*s, 18-8*s))
        ps.append((P, O))
    return veste(b, pisa(b, ps, lambda f: pe[f]))
def fica(b, ks, n, laco=False, pes=None):
    ps = molas(limpa(ks), n, laco); pes = pes or (lambda f: ((0, 0, 0), (0, 0, 0))); return veste(b, pisa(b, ps, pes))
def clipes(b):
    p = lambda **k: pose(b, **k); desc = dict(E_=(.39, -.02, .925), D_=(-.39, -.02, .925))
    d1 = ((.0, -.02, 0, 0), (.02, .03, 0, 0))
    # parado: cabide. A farda esvazia e enche; a lanterna cochila e acorda num estalo
    A0 = p(q=(0, 1, 0), dq=(.01, 0, -.012), col=(4, 0, 0), pei=(7, 0, 0), cab=(24, 5, 0), alto=-.022, **desc); A1 = p(q=(0, -1, 0), dq=(-.008, 0, -.010), col=(1, 0, 0), pei=(1, 1, 0), cab=(20, 3, 4), alto=-.010, **desc); A2 = p(q=(0, -1, 0), dq=(-.008, 0, -.008), col=(-1, 0, 0), pei=(-2, 0, 0), cab=(-2, -3, -24), alto=.012, curl=(4, 30), **desc); A3 = p(q=(0, -1, 0), dq=(-.008, 0, -.008), col=(-1, 0, 0), pei=(-2, 0, 0), cab=(-2, -14, -26), alto=.012, curl=(4, 4), **desc)
    parado = fica(b, [(0, A0), (30, A0), (52, A1), (64, A1), (67, A2), (84, A2), (87, A3), (100, A3), (118, A0), (120, A0)], 120, True, lambda f: d1)
    # aviso: para, a cabeca acha voce, o peito enche de ar que nao existe e a luva manda parar
    W0 = p(q=(2, 0, 8), cab=(12, 0, 34), **desc); W1 = p(q=(-3, 0, 4), dq=(0, .03, -.012), col=(-6, 0, 2), pei=(-9, 0, 2), cab=(4, 14, 0), alto=.050, D_=(-.42, .06, 1.10), E_=(.42, .04, .96), curl=(6, 40)); W2 = p(q=(3, 0, -6), dq=(0, -.05, -.020), col=(2, 0, -5), pei=(-4, 0, -8), cab=(2, 14, 0), alto=.055, D_=(-.17, -.66, 1.46), E_=(.42, .05, .95), md='pare', ad=6, solta=(0, (0, -.05, .02)), curl=(24, -10)); W3 = p(q=(3, 0, -6), dq=(0, -.05, -.020), col=(2, 0, -5), pei=(-5, 0, -8), cab=(2, -16, 0), alto=.070, D_=(-.17, -.66, 1.46), E_=(.42, .05, .95), md='pare', ad=6, solta=(0, (0, -.05, .02)), curl=(24, -10))
    aviso = fica(b, [(0, W0), (3, W1), (13, W1), (19, W2), (36, W2), (39, W3), (54, W3)], 54, False, lambda f: ((0, 0, 0, 0), trilho(f, [(0, (0, .06, 0, 0)), (13, (0, .06, 0, 0)), (20, (0, -.18, 0, 0)), (60, (0, -.18, 0, 0))])))
    # susto: encolhe, some no chao, e a lente enche a tela com uma luva de cada lado
    S0 = p(**desc); S1 = p(q=(20, 0, 0), dq=(0, .10, -.16), col=(18, 0, 0), pei=(16, 0, 0), cab=(40, 0, 0), alto=-.03, E_=(.42, -.10, .82), D_=(-.42, -.10, .82), curl=(50, 50)); S2 = p(q=(26, 0, 0), dq=(0, -.30, -.10), col=(14, 0, 0), pei=(4, 0, 0), cab=(3, 0, 0), alto=.12, E_=(.44, -.86, 1.62), D_=(-.44, -.86, 1.62), me='agarra', md='agarra', ae=30, ad=30, solta=((0, -.10, .03), (0, -.10, .03)), curl=(-22, -22)); S3 = p(q=(26, 0, 0), dq=(0, -.30, -.10), col=(14, 0, 0), pei=(4, 0, 0), cab=(3, 38, 0), alto=.15, E_=(.40, -.90, 1.60), D_=(-.40, -.90, 1.60), me='agarra', md='agarra', ae=30, ad=30, solta=((0, -.12, .03), (0, -.12, .03)), curl=(34, 34))
    pes_s = lambda f: (trilho(f, [(0, (0, .02, 0, 0)), (7, (0, .02, 0, 0)), (11, (.02, -.46, 0, 0)), (50, (.02, -.46, 0, 0))]), (0, .20, .06*suave((f-7)/4), 22*suave((f-7)/4))); susto = fica(b, [(0, S0), (4, S1), (8, S1), (11, S2), (17, S2), (20, S3), (36, S3)], 36, False, pes_s)
    # pegar: a luva vai sozinha na frente, a manga chega depois; fecha e puxa pela costura
    G0 = p(cab=(14, 0, 0), **desc); G1 = p(q=(-6, 0, -12), dq=(0, .08, -.03), col=(-5, 0, -8), pei=(-8, 0, -12), cab=(10, 0, 6), D_=(-.46, .24, 1.22), E_=(.36, -.30, 1.10), md='junta', curl=(20, 60)); G2 = p(q=(34, 0, 10), dq=(0, -.16, -.17), col=(22, 0, 8), pei=(14, 0, 14), cab=(26, 0, 0), D_=(-.12, -.92, .72), E_=(.34, -.44, .92), md='frente', ad=10, me='frente', ae=10, solta=((0, -.02, 0), (0, -.17, -.02)), curl=(-6, -20)); G3 = dict(p(q=(34, 0, 10), dq=(0, -.16, -.17), col=(22, 0, 8), pei=(14, 0, 14), cab=(28, 6, 0), D_=(-.12, -.92, .72), E_=(.14, -.86, .72), md='frente', ad=10, me='frente', ae=14, solta=((0, -.08, 0), (0, -.13, -.02)), curl=(58, 62))); G4 = p(q=(4, 0, 4), dq=(0, .06, -.05), col=(-2, 0, 0), pei=(-4, 0, 0), cab=(16, -10, 0), alto=.03, D_=(-.16, -.52, 1.30), E_=(.16, -.52, 1.28), md='aponta', me='aponta', ad=20, ae=20, solta=((0, -.02, -.09), (0, -.02, -.09)), curl=(60, 62))
    pes_g = lambda f: ((0, 0, 0, 0), trilho(f, [(0, (0, .05, 0, 0)), (9, (0, .05, 0, 0)), (14, (0, -.36, 0, 0)), (24, (0, -.36, 0, 0)), (34, (0, .02, 0, 0)), (60, (0, .02, 0, 0))])); pegar = fica(b, [(0, G0), (6, G1), (10, G1), (14, G2), (17, G2), (20, G3), (25, G3), (35, G4), (45, G4)], 45, False, pes_g)
    # procurar: dobra na cintura e varre a luz por baixo da prateleira, aos trancos
    B0 = dict(E_=(.34, -.26, .98), D_=(-.40, .02, .84), curl=(8, 20)); f_ = lambda q, dq, col, pei, cab, **k: p(q=q, dq=dq, col=col, pei=pei, cab=cab, **{**B0, **k}); C = [f_((14, 0, 10), (.03, .06, -.05), (16, 0, 12), (12, 0, 18), (24, 0, 48)), f_((14, 0, 10), (.03, .06, -.05), (16, 0, 12), (12, 0, 18), (30, 0, 60)), f_((22, 0, -4), (0, .10, -.10), (24, 0, -4), (20, 0, -8), (38, 12, -8), alto=.03), f_((14, 0, -12), (-.03, .06, -.05), (16, 0, -14), (12, 0, -20), (22, 0, -46)), f_((8, 0, -8), (-.03, .04, -.03), (8, 0, -10), (4, 0, -14), (-6, -10, -58), alto=.03, D_=(-.30, -.30, 1.20), md='junta')]
    procurar = fica(b, [(0, C[0]), (12, C[0]), (15, C[1]), (28, C[1]), (42, C[2]), (54, C[2]), (66, C[3]), (78, C[3]), (81, C[4]), (96, C[4]), (112, C[0]), (120, C[0])], 120, True, lambda f: ((.04, -.10, 0, 0), (.04, .10, 0, 0)))
    return [('Parado', parado), ('Andar', andar(b)), ('Correr', andar(b, True)), ('Aviso', aviso), ('Susto', susto), ('Pegar', pegar), ('Procurar', procurar)]
if __name__ == '__main__': b = modelo(float(sys.argv[2])); fecha(b, clipes(b), sys.argv[1])
