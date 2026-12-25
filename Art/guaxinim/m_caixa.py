"""A Caixa: o balcao cresceu nas costas dela, o pescoco e bobina de recibo e o braco de leitor alcanca 2,5 m.  python3 m_caixa.py saida.glb 1"""
from monstro import *
QD = A(0, .235, .92); PT = A(0, -.055, 1.330); OB = A(.185, -.095, 1.345); CO, PU = A(.315, .02, 1.02), A(.300, -.10, .68)
QU, JO, TO = A(.095, .225, .895), A(.120, .130, .490), A(.115, .205, .095); OD = OB*A(-1, 1, 1); C1, C2, C3 = OD+A(-.80, 0, 0), OD+A(-1.60, 0, 0), OD+A(-2.22, 0, 0)
NP_ = 5; N0, N1 = A(0, -.115, 1.420), A(0, -.475, 1.500); HC = A(0, -.560, 1.545); BZ = 1.475; BY, BL, BW, BH = .215, .66, .285, .40           # balcao: base, centro, meio comprimento, meia largura, altura
MA = Mao(PU, (.05, -.12, -1), (0, -1, .1), (-1, 0, 0), 1.18, .135, .0115, .024, garra=.012)
def corpo_(p):
    q = mir(p); d = path(p, [QD+A(0, 0, -.02), (0, .235, 1.06), (0, .135, 1.24), PT, (0, -.100, 1.385)], [.135, .105, .115, .125, .075], .06); d = smin(d, path(q, [(.03, -.05, 1.38), OB], [.060, .058], .03), .05); d = smin(d, ell(q, (.075, .27, .90), (.085, .085, .10)), .05)
    c, s = np.cos(.9), np.sin(.9); u = p[..., 1]*s+p[..., 2]*c; return d-.0040*np.sin(u*66+noise(p, 5)*2.4)*sm(1.36, 1.2, p[..., 2])-.0028*noise(p, 16)
def carne_(p):
    q = mir(p); d = path(p, [OB, OB*.5+CO*.5, CO, CO*.6+PU*.4, PU], [.050, .038, .033, .034, .023], .02); d = smin(d, sph(p, CO+A(0, .010, 0), .036), .014); d = smin(d, fibras(p, CO, PU, 4, .013, .013, [.008, .010, .008, .006], .008), .008); d = smin(d, MA.sdf(p), .012)
    d = np.minimum(d, path(p, [OD, OD*.5+C1*.5, C1+A(.10, 0, 0), C1], [.050, .036, .029, .034], .02)); d = smin(d, fibras(p, OD, C1, 4, .020, .010, [.010, .012, .009, .007], .008), .009)
    d = np.minimum(d, path(q, [QU, QU*.5+JO*.5, JO, JO*.65+TO*.35+A(0, .018, 0), TO], [.074, .052, .040, .043, .026], .03)); d = smin(d, sph(q, JO+A(0, -.022, .004), .032), .02); return d-.0022*np.exp(-(noise(p*A(1, 1, .4), 20)/.07)**2)-.0014*noise(p, 40)
def tamanco(p): q = mir(p); d = path(q, [(.115, .235, .040), (.120, .13, .045), (.128, .040, .040)], [.050, .048, .052], .03); d = smin(d, cone(q, (.115, .215, .05), (.116, .205, .105), .045, .036), .03); d = smax(d, .002-p[..., 2], .003); return np.where(p[..., 2] < .022, d-.005, d)
# ---- cabeca: sorriso de treinamento, olhos riscados por um codigo de barras
def loc_(p): return p-HC
def bz(x): return -.066+3.6*np.minimum(np.abs(x), .066)**2
def rosto_(p):
    q = loc_(p); m = mir(q); d = ell(q, (0, .022, .048), (.092, .112, .108)); d = smin(d, ell(q, (0, -.030, -.030), (.072, .070, .080)), .05); d = smin(d, path(m, [(.070, .0, -.050), (.045, -.050, -.105), (0, -.078, -.128)], [.018, .016, .020], .02), .035); d = smin(d, ell(m, (.050, -.070, -.022), (.026, .024, .020)), .022)
    d = smin(d, path(q, [(0, -.092, .030), (0, -.118, -.020), (0, -.112, -.034)], [.009, .015, .011], .01), .018); d = smin(d, path(m, [(.008, -.092, .048), (.036, -.088, .060), (.064, -.060, .052)], [.007, .009, .007], .01), .018); d = smax(d, -ell(m, (.037, -.108, .018), (.025, .034, .019)), .010)
    z = q[..., 2]-bz(q[..., 0]); fr = q[..., 1] < -.02; ab = .0115*np.sqrt(np.clip(1-(q[..., 0]/.066)**4, 0, 1)); d = d-np.where(fr, .0042*np.exp(-((np.abs(z)-ab-.004)/.005)**2)*(np.abs(q[..., 0]) < .070), 0); d = np.where(fr, smax(d, -smax(np.maximum(np.abs(z)-ab, np.abs(q[..., 0])-.066), -(ell(q, (0, -.030, -.030), (.072, .070, .080))+.026), .003), .003), d)
    for k, a in ((.078, .0024), (.088, .0018), (.099, .0012)): d = d+np.where(fr, a*np.exp(-((np.abs(q[..., 0])-k+.15*np.abs(z))/.0026)**2)*np.exp(-(z/.030)**2), 0)
    d = smin(d, ell(m, (.092, .030, .000), (.010, .022, .034), rot('z', 20)), .010); d = smin(d, cone(q, (0, .055, -.05), (0, .095, -.055), .050, .056), .03); return d-.0009*noise(p, 60)-.0010*np.cos(q[..., 2]*330+noise(p, 12)*2.5)*sm(.055, .075, q[..., 2])*(q[..., 1] < .02)-.0016*np.exp(-(noise(p, 22)/.06)**2)
def cabelo_(p):
    q = loc_(p); m = mir(q); d = ell(q, (0, .034, .064), (.104, .118, .112)); d = smax(d, -np.where(q[..., 1] < .03, q[..., 1]*.7+q[..., 2]*-.72+.098, 1), .008); d = smax(d, .018-q[..., 2]-1.2*np.maximum(q[..., 1], 0), .01); c = q-A(0, .085, .160); co = ell(c, (0, 0, 0), (.062, .058, .058))-.0045*np.sin(np.arctan2(c[..., 0], c[..., 2])*3+ln(c)*95); d = smin(d, co, .012)
    return d-.0024*np.sin(np.arctan2(q[..., 0], q[..., 2]-.02)*38+noise(p, 8)*1.5)-.0014*(np.abs(np.sin(q[..., 0]*210+q[..., 2]*210))*np.abs(np.sin(q[..., 0]*210-q[..., 2]*210)) < .10)     # rede de cabelo
def modelo(q_):
    E.Q = q_; b = Bicho('Caixa'); g = np.random.default_rng(3); n_ = 14 if q_ < 1.3 else 9
    b.osso('raiz', None, O, (0, 0, .1)).osso('quadril', 'raiz', QD, (0, .235, 1.05)).osso('coluna', 'quadril', (0, .22, 1.10), (0, .10, 1.26)).osso('peito', 'coluna', (0, .06, 1.28), (0, -.09, 1.37)).osso('balcao', 'coluna', (0, BY, BZ-.05), (0, BY, BZ+.3)).osso('haste', 'balcao', (.19, BY+.50, BZ+BH), (.19, BY+.50, BZ+BH+.5)).osso('acesa', 'haste', (.19, BY+.50, BZ+BH+.62), (.19, BY+.50, BZ+BH+.7))
    pn = [N0+(N1-N0)*i/NP_ for i in range(NP_+1)]
    for i in range(NP_): b.osso('pescoco%d' % (i+1), 'pescoco%d' % i if i else 'peito', pn[i], pn[i+1])
    b.osso('cabeca', 'pescoco%d' % NP_, HC+A(0, .075, -.04), HC+A(0, 0, .12)).osso('mandibula', 'cabeca', HC+A(0, .020, -.050), HC+A(0, -.08, -.12))
    for i in range(4): b.osso('recibo%d' % (i+1), 'recibo%d' % i if i else 'mandibula', HC+A(0, -.098-.010*(i == 0)*0, -.072-.10*i), HC+A(0, -.098, -.172-.10*i))
    b.osso('bracoE', 'peito', OB, CO).osso('antebracoE', 'bracoE', CO, PU).osso('maoE', 'antebracoE', PU, MA.palma); dn = MA.ossos(b, 'maoE', 'E'); b.osso('bracoD', 'peito', OD, C1).osso('antebracoD', 'bracoD', C1, C2).osso('maoD', 'antebracoD', C2, C3).osso('leitor', 'maoD', C3, C3+A(-.22, 0, 0)); b.polo.update(bracoE=(0, 1, 0), bracoD=(0, 1, 0))
    for s, l in LADOS: k = A(s, 1, 1); b.osso('coxa'+l, 'quadril', QU*k, JO*k).osso('canela'+l, 'coxa'+l, JO*k, TO*k).osso('pe'+l, 'canela'+l, TO*k, (s*.128, .04, .03))
    for i, (x, y) in enumerate(((BW+.02, .05), (-BW-.02, .42), (BW+.02, .60))): b.osso('sacola%d' % (i+1), 'balcao', (x, y, BZ+.10), (x, y, BZ-.20))
    # corpo
    tr = ['quadril', 'coluna', 'peito']; carne = lambda p: carne_(p); V_ = tinta('6e6568', '4d484f', 9, '241c24', .55); veias = lambda V, N: mix(V_(V, N), srgb('3c3a58'), .55*np.exp(-(noise(V+1, 20)/.07)**2)); fora = lambda V: mir(V)[:, 0] > .15
    b.sdf(corpo_, (-.28, -.24, .74), (.28, .42, 1.48), .0062, 8000/q_**.5, lambda V, N: mix(mix(tinta('7a2430', '4a1620', 9, '150a0c', .7)(V, N), srgb('b9b0a0'), 1.*(np.abs(V[:, 0]) < .012)*(N[:, 1] < 0)), srgb('b99a3a'), .8*(np.abs(np.abs(V[:, 0])-.045) < .004)*(N[:, 1] < 0)), 'tecido', tr, .8)
    def saia(p): z = p[..., 2]; t = np.clip((.98-z)/.42, 0, 1); x, y = p[..., 0], p[..., 1]-.215; th = np.arctan2(x, -y); r = np.hypot(x/(.165+.06*t), y/(.150+.075*t)); d = (r-1-(.055*np.sin(th*11+noise(p, 4)*1.5))*t)*.15; return smax(np.abs(d)-.0048, np.maximum(z-.985, .610+.030*noise(np.stack([x, 0*x, y], -1), 12)+.014*np.abs(np.sin(th*15))-z), .003)
    b.sdf(saia, (-.27, -.06, .54), (.27, .49, 1.0), .0060, 4200/q_**.5, tinta('4a2028', '2c141a', 9, '0f080a', .7), 'tecido', lambda V: (lambda k, e: dict(quadril=1-k, coxaE=k*e, coxaD=k*(1-e)))(sm(.95, .62, V[:, 2])*.85, sm(-.08, .08, V[:, 0])), .5)
    def pc(V):
        o = {}; z = V[:, 2]; x = V[:, 0]
        ladoD = (x < -.08)&(z > 1.2); perna = (z < 1.1)&(np.abs(x) < .215); br = ~ladoD&~perna; kd = sm(C1[0]+.06, C1[0]-.06, x); o['bracoD'] = ladoD*(1-kd); o['antebracoD'] = ladoD*kd; f = sm(JO[2]+.06, JO[2]-.06, z)
        for l, m in (('E', x > 0), ('D', x <= 0)): o['coxa'+l] = perna*m*(1-f); o['canela'+l] = perna*m*f
        e = sm(CO[2]+.05, CO[2]-.05, z); h = sm(PU[2]+.03, PU[2]-.015, z); o['bracoE'] = br*(1-e); o['antebracoE'] = br*(e-h)
        c = np.stack([np.maximum(cone(V, b.B[n][1], b.B[n][2], 0, 0), 2e-3)**-5. for n in ['maoE']+dn], 1); c /= c.sum(1, keepdims=True)
        for i, n in enumerate(['maoE']+dn): o[n] = br*h*c[:, i]
        return o
    b.sdf(carne, (-1.02, -.22, .36), (.42, .34, 1.45), .0058, 11500/q_**.5, veias, 'carne', pc, .8); b.sdf(lambda p: np.where(p[..., 2] < .40, carne_(p), .1), (-.18, .10, .08), (.18, .30, .385), .0060, 1500, tinta('8a7466', '6a5850', 12, '2a1c1c', .5), 'carne', lambda V: {('canela'+l): 1.*m for l, m in (('E', V[:, 0] > 0), ('D', V[:, 0] <= 0))}, .6)
    b.add(*MA.unhas(), '8a1420', 'molhado', dn); b.sdf(tamanco, (-.19, -.03, -.004), (.19, .30, .16), .0058, 2600/q_**.5, tinta('b9b4a6', '7a7466', 14, '1c1814', .8), 'couro', lambda V: {('pe'+l): 1.*m for l, m in (('E', V[:, 0] > 0), ('D', V[:, 0] <= 0))})
    # braco de leitor: daqui para a frente e maquina
    b.add(*tube([C1+A(.03, 0, 0), C1+A(-.02, 0, 0), C1+A(-.10, 0, 0), C2+A(.05, 0, 0), C2], [.034, .036, .021, .019, .026], n_), FERRO, 'molhado', 'antebracoD'); b.add(*tube([C2+A(.0, 0, 0), C2+A(-.04, 0, 0), C3], [.027, .017, .014], n_), FERRO, 'molhado', 'maoD')
    for o, k, n in ((C1, .046, 'antebracoD'), (C2, .036, 'maoD')): b.add(*torno([(.0005, -.034), (k*.8, -.034), (k, -.028), (k, .028), (k*.8, .034), (.0005, .034)], n_+4, R(90), o), CROMO, 'molhado', n)
    for i in range(7): x = C1[0]-.14-.092*i; b.add(*torno([(.0215, -.007), (.0245, 0), (.0215, .007)], n_, R(0, 90), (x, C1[1], C1[2])), '8a1420' if i % 3 == 0 else '2a2a2e', 'couro', 'antebracoD')
    t = np.linspace(0, 1, 230); x = OD[0]-.10+(C3[0]-OD[0]+.04)*t; rr = np.interp(x[::-1], [C3[0], C2[0], C1[0], OD[0]], [.024, .030, .043, .052])[::-1]; ce = np.stack([x, OB[1]+rr*np.cos(t*2*np.pi*24), OB[2]+rr*np.sin(t*2*np.pi*24)], 1)
    b.add(*tube(ce, .0052, 5), PRETO, 'couro', lambda V: (lambda a, c: dict(bracoD=1-a, antebracoD=a-c, maoD=c))(sm(C1[0]+.03, C1[0]-.03, V[:, 0]), sm(C2[0]+.03, C2[0]-.03, V[:, 0])))       # cabo espiral, da carne ate a pistola
    def pistola(p): q = p-C3; d = box(q, (-.065, 0, .004), (.090, .032, .026), .014, R(0, -6).astype(np.float32)); d = smin(d, box(q, (-.155, 0, .013), (.030, .050, .032), .014, R(0, -6).astype(np.float32)), .025); d = smin(d, box(q, (-.018, 0, -.060), (.024, .018, .060), .012, R(0, 16).astype(np.float32)), .02); return d+.002*(np.abs(q[..., 0]+.10) < .003)
    b.sdf(pistola, C3+A(-.21, -.07, -.14), C3+A(.05, .07, .07), .0046, 1700, tinta('c9b23a', '7a6a26', 14, '1a1410', .8), 'couro', 'leitor'); b.add(*cxr(C3+A(-.1870, 0, .0165), (.0025, .040, .017), .002, R(0, -6)), '100404', 'molhado', 'leitor'); b.add(*cxr(C3+A(-.1895, 0, .0165), (.0015, .034, .0035), .001, R(0, -6)), srgb('ff1a10')*1., 'luz', 'leitor'); b.add(*tube([C3+A(-.045, 0, -.030), C3+A(-.060, 0, -.052), C3+A(-.045, 0, -.072)], .006, 7), '1a1a1c', 'couro', 'leitor')
    # balcao
    ve, cz = tinta('2a4a42', '1a302c', 8, '0c100e', .75), tinta('5a6066', '3c4046', 12, '3a2014', .7); c0 = A(0, BY, BZ)
    b.add(*cxr(c0+A(0, 0, BH/2), (BW, BL, BH/2), .010), ve, 'couro', 'balcao').add(*cxr(c0+A(0, 0, BH+.012), (BW+.022, BL+.022, .016), .005), cz, 'molhado', 'balcao').add(*cxr(c0+A(-.05, -.12, BH+.030), (.165, .48, .004), .002), PRETO, 'couro', 'balcao').add(*cxr(c0+A(0, 0, .02), (BW+.008, BL+.008, .024), .006), PRETO, 'couro', 'balcao')
    for k in range(8): b.add(*cxr(c0+A(BW*(-1)**k+(-1)**k*.002, -.50+.27*(k//2), .23), (.003, .128, .150), .003), tinta('8c1b1d', '5a1214', 9, '120a0a', .8), 'couro', 'balcao')
    for s in (-1, 1): V, F = letras('HappyMart', .72, 34, 'Pacifico' if 0 else 'Anton'); Q = R(0, 0, 90*s); b.add(V@Q.T+c0+A(s*(BW+.0065), 0, .245), F, tinta('e0d6bc', 'a89a7c', 12, '241a14', .7), 'papel', 'balcao')
    V, F = letras('PRÓXIMO', .40, 30); b.add(V+c0+A(0, -BL-.004, .255), F, 'd8b43a', 'papel', 'balcao'); V, F = letras('SORRIA: É OBRIGATÓRIO', .44, 22); b.add(V+c0+A(0, -BL-.004, .145), F, 'cfc4a6', 'papel', 'balcao')
    for x in (-.215, .115): b.add(*cxr(c0+A(x, -.12, BH+.042), (.007, .50, .016), .003), CROMO, 'molhado', 'balcao')
    b.add(*cxr(c0+A(.02, -.455, BH+.075), (.14, .11, .050), .010), PRETO, 'couro', 'balcao').add(*tube([c0+A(.02, -.44, BH+.10), c0+A(.02, -.43, BH+.24)], .013, 8), FERRO, 'molhado', 'balcao'); Q = R(-10); o = c0+A(.02, -.455, BH+.32); b.add(*cxr(o, (.155, .020, .105), .010, Q), PRETO, 'couro', 'balcao').add(*cxr(o+A(0, -.021, 0), (.138, .002, .088), .002, Q), srgb('061a0c'), 'olho', 'balcao')
    for t_, L, z, al in (('TOTAL: VOCÊ', .235, .030, 20), ('R$ 9,99', .185, -.036, 24)): V, F = letras(t_, L, al); b.add((V+A(0, -.0245, z))@Q.T+o, F, srgb('38ff7a'), 'luz', 'balcao')
    for i, (x, y, h, k, c) in enumerate(((-.12, .05, .085, 0, 'b5872a'), (-.02, .14, .055, 1, '7a1a1c'), (-.13, .24, .110, 0, '2c5a78'), (.03, .28, .060, 1, '8a8f94'), (-.06, -.12, .045, 0, '6a7a3a'))):
        o = c0+A(x, y, BH+.034+h); Q = R(0, 0, 23*i); b.add(*(cxr(o, (.045, .026, h), .004, Q) if not k else torno([(.0005, -h), (.034, -h), (.036, -h+.005), (.036, h-.005), (.034, h), (.0005, h)], n_, None, o)), tinta(c, '3a2a20', 14, '100c0a', .6), 'papel' if not k else 'molhado', 'balcao')
    # haste com a luz do caixa
    hx = c0+A(.19, .50, 0); b.add(*tube([hx+A(0, 0, BH), hx+A(0, 0, BH+.50)], .013, n_), FERRO, 'molhado', 'haste'); lz = hx+A(0, 0, BH+.62); b.add(*cxr(lz, (.150, .050, .120), .012), tinta('8a3a30', '5a2420', 10, '140a0a', .5), 'couro', 'haste')
    for s in (-1, 1): Q = R(0, 0, 0 if s < 0 else 180); V, F = letras('CAIXA', .19, 20); b.add((V+A(0, -.0525, .055))@Q.T+lz, F, 'd8ccb0', 'papel', 'haste'); V, F = letras('1996', .20, 24); b.add((V+A(0, -.0525, -.035))@Q.T+lz, F, 'd8ccb0', 'papel', 'haste')
    def aceso(V, N): return np.broadcast_to(srgb('ff3a1c'), V.shape)
    b.add(*cxr(lz, (.156, .0535, .126), .012), aceso, 'luz', 'acesa')
    for s in (-1, 1): Q = R(0, 0, 0 if s < 0 else 180); V, F = letras('CAIXA', .19, 20); b.add((V+A(0, -.0560, .055))@Q.T+lz, F, '1a0402', 'papel', 'acesa'); V, F = letras('ABERTO', .25, 26); b.add((V+A(0, -.0560, -.035))@Q.T+lz, F, '1a0402', 'papel', 'acesa')
    # sacolas penduradas e a fita que segura o balcao na pele
    for i in range(3):
        x, y = ((BW+.02, .05), (-BW-.02, .42), (BW+.02, .60))[i]; o = A(x, y, BZ+.10); f = lambda p, o=o: (lambda q: ell(q, (0, 0, -.20), (.050, .105, .130))-.007*noise(p, 16)-.004*np.sin(np.arctan2(q[..., 0], q[..., 1])*9+noise(p, 6)*2))(p-o); b.sdf(f, o+A(-.09, -.15, -.36), o+A(.09, .15, -.05), .0085, 900/q_**.5, tinta('b9b8b0', '8a8880', 12, '3a2a20', .6), 'papel', 'sacola%d' % (i+1)); b.add(*tube([o+A(0, -.05, -.10), o+A(0, -.02, 0), o+A(0, .02, 0), o+A(0, .05, -.10)], .007, 6), 'a9a8a0', 'papel', 'sacola%d' % (i+1)); b.add(*tube([o+A(-np.sign(x)*.04, 0, .0), o+A(0, 0, .005), o+A(0, 0, -.012)], .005, 6), FERRO, 'molhado', 'balcao')
    for s in (-1, 1): P = curva([(s*.20, .02, BZ+.06), (s*.21, -.10, BZ+.01), (s*.150, -.205, 1.38), (s*.115, -.185, 1.26), (s*.135, -.05, 1.14), (s*.17, .16, 1.20), (s*.19, .30, BZ+.0)], 46); c_ = A(0, .05, 1.33); V, F, N = fita(P, un(P-c_), .030, .002); b.add(V, F, tinta('9a7c4a', '6a5230', 14, '1c120c', .6), 'couro', lambda V: (lambda k: dict(peito=1-k, balcao=k))(sm(1.43, 1.50, V[:, 2])))
    # pescoco de bobina: helice de papel impresso
    m = 520 if q_ < 1.3 else 300; t = np.linspace(-.04, 1.05, m); vo = 15; ax = un(N1-N0); u = A(1, 0, 0); v = un(np.cross(ax, u)); r = .054-.008*np.sin(np.clip(t, 0, 1)*np.pi)+.002*np.sin(t*40); fa = t*2*np.pi*vo; P = N0+(N1-N0)*t[:, None]+(np.cos(fa)[:, None]*u+np.sin(fa)[:, None]*v)*r[:, None]; N = np.cos(fa)[:, None]*u+np.sin(fa)[:, None]*v; V, F, N_ = fita(P.astype(np.float32), N.astype(np.float32), .0185, .0009)
    lin = np.repeat(np.arange(m), 2); imp = (g.random(m) < .62)[lin]*((lin//3) % 4 != 0); k = mix(mix(srgb('d2cbb6'), srgb('a89a7c'), sm(-.4, 1.4, noise(P, 16)))[lin], srgb('2a2624'), .75*imp); b.add(V, F, np.r_[k, k*.8], 'papel', lambda V: (lambda c: {('peito' if j < 0 else 'pescoco%d' % (j+1) if j < NP_ else 'cabeca'): np.maximum(1-np.abs(c-j), 0) for j in range(-1, NP_+1)})(np.clip(((V-N0)@ax)/ln(N1-N0)*NP_-.5, -.5, NP_)), N_)
    # cabeca
    def pr(V): q = loc_(V); j = sm(.004, -.006, q[:, 2]-bz(q[:, 0]))*sm(.050, .010, q[:, 1])*sm(.085, .070, np.abs(q[:, 0])-.02); n = sm(.06, .10, q[:, 1])*sm(-.02, -.05, q[:, 2]); return dict(mandibula=j, cabeca=(1-j)*(1-n), pescoco5=(1-j)*n)
    def cor_r(V, N):
        q = loc_(V); m = mir(q); k = tinta('a59a90', '857a76', 9, '3a3036', .5)(V, N); barra = sm(-.1, .1, np.sin(q[:, 0]*430+3*np.sin(q[:, 0]*97)))*(np.abs(q[:, 0]) < .072); fa = sm(.036, .030, np.abs(q[:, 2]-.020))*(q[:, 1] < -.035); k = mix(k, srgb('0c0a0c'), .94*barra*fa); z = np.abs(q[:, 2]-bz(q[:, 0])); k = mix(k, srgb('8a1020'), .9*sm(.023, .015, z)*sm(.076, .070, m[:, 0])*(q[:, 1] < -.03)); k = mix(k, srgb('7a3440'), .45*np.exp(-(((m[:, 0]-.055)/.020)**2+((q[:, 2]+.024)/.016)**2))*(q[:, 1] < 0)); return mix(k, srgb('0a0406'), 1.*(ell(q, (0, -.030, -.030), (.072, .070, .080)) < -.012)*(z < .012))
    b.sdf(rosto_, HC-A(.12, .15, .17), HC+A(.12, .17, .18), .0030, 9500/q_**.5, cor_r, 'carne', pr, .6); b.sdf(cabelo_, HC-A(.13, .12, .06), HC+A(.13, .19, .24), .0042, 4200/q_**.5, tinta('4a3a30', '2a201c', 20, '8a8378', .5), 'couro', 'cabeca', .7)
    for up in (1, 0):
        for i in range(11): x = (i-5)*.0112; th = x/.062; y = -.030-.062*np.cos(th)+.004; V, F = dente(HC+A(x*.94, y, bz(x)+(.013 if up else -.013)), (np.cos(th), np.sin(th), 0), (np.sin(th), -np.cos(th), 0), -1 if up else 1, .0056, .0135, .45, 8, .8); b.add(V, F, DENTE, 'dente', 'cabeca' if up else 'mandibula')
    for s in (-1, 1):                                # pupila de leitor, oculos de gatinho com correntinha
        b.add(*bola(HC+A(s*.037, -.074, .018), .0062, n=10, m=7), srgb('ff2a18'), 'luz', 'cabeca'); t = np.linspace(0, 2*np.pi, 33); c = np.stack([s*(.041+.034*np.cos(t)+.004), -.112+.010*np.abs(np.cos(t))+.22*np.maximum(.041+.034*np.cos(t)-.05, 0), .020+.024*np.sin(t)*(1-.15*np.cos(t))+.014*np.maximum(np.cos(t), 0)**2*(np.sin(t) > -.3)], 1)+HC; b.add(*tube(c, .0042, 6), '6a1622', 'molhado', 'cabeca'); b.add(*tube([HC+A(s*.080, -.098, .030), HC+A(s*.102, -.03, .022), HC+A(s*.104, .030, .012)], .0032, 5), '6a1622', 'molhado', 'cabeca')
        c = curva([HC+A(s*.098, -.045, .020), HC+A(s*.118, -.01, -.07), HC+A(s*.108, .055, -.115), HC+A(s*.05, .105, -.09)], 40); b.add(*tube(c+np.stack([0*c[:, 0], 0*c[:, 0], .0012*np.sin(np.arange(40)*2.1)], 1), .0021, 4), 'a88a3a', 'molhado', 'cabeca')
    b.add(*tube([HC+A(-.010, -.114, .022), HC+A(.010, -.114, .022)], .0038, 6), '6a1622', 'molhado', 'cabeca')
    P = curva([HC+A(0, -.03, -.066), HC+A(0, -.080, -.066), HC+A(0, -.102, -.076), HC+A(0, -.102, -.20), HC+A(0, -.100, -.34), HC+A(0, -.102, -.47)], 90); N = un(np.cross(np.tile(A(1, 0, 0), (90, 1)), np.gradient(P, axis=0))); N = N*(-1 if N[60][1] > 0 else 1); V, F, N_ = fita(P, N, .0285, .0009); b.add(V, F, tinta('d8d0ba', 'b0a488', 12, '6a4a3a', .5), 'papel', lambda V: (lambda c: {('mandibula' if j < 0 else 'recibo%d' % (j+1)): np.maximum(1-np.abs(c-j), 0) for j in range(-1, 4)})(np.clip((HC[2]-.072-V[:, 2])/.10-.5, -1, 3)), N_)
    for i in range(15):                              # a conta: so tem um item
        z = -.115-.022*i; 
        if i in (3, 9): V, F = letras('VOLTE SEMPRE' if i == 3 else 'ITEM: VOCÊ', .046, 14); b.add(V+HC+A(0, -.1040, z), F, '1c1a1a', 'papel', 'recibo%d' % (1+min(3, int((-z-.072)/.10)))); continue
        w = g.uniform(.006, .020); b.add(np.float32([(-.024, 0, 0), (-.024+w*1.4, 0, 0), (-.024+w*1.4, 0, .006), (-.024, 0, .006), (.010, 0, 0), (.023, 0, 0), (.023, 0, .006), (.010, 0, .006)])+HC+A(0, -.1040, z), [(0, 1, 2), (0, 2, 3), (4, 5, 6), (4, 6, 7)], '2a2624', 'papel', 'recibo%d' % (1+min(3, int((-z-.072)/.10))))
    return b
# ---- atuacao
DOBRADO = ((-.62, .34, 1.34), (.30, -.92, .10))        # punho do leitor recolhido ao lado do balcao, como pata de louva-a-deus
def pose(b, q=(0, 0, 0), dq=(0, 0, 0), col=(0, 0, 0), pei=(0, 0, 0), bal=(0, 0, 0), pes=(0, 0, 0), est=0., cab=(0, 0, 0), boca=0, E_=(.34, -.30, .62), ge=(R(0), 14), D_=DOBRADO, pd=(-.6, .2, -1), lei=(0, 0, 0), roda=0):
    P = dict(quadril=(R(*q), dq), coluna=(R(*col), O), peito=(R(*pei), O)); b.mundo_(P, 'balcao', R(*bal)); ax = un((N1-N0)[None])[0]
    for i in range(NP_): P['pescoco%d' % (i+1)] = (R(*(A(*pes)/NP_)), t3(ax*est/NP_) if i else O)
    P['cabeca'] = (np.eye(3), t3(ax*est/NP_)); b.mundo_(P, 'cabeca', R(*cab)); P['mandibula'] = (R(boca), O)
    b.ik(P, ('bracoE', 'antebracoE', 'maoE'), E_, (.6, .8, .3), ge[0]); MA.fecha(P, 'E', ge[1]); b.ik(P, ('bracoD', 'antebracoD', 'maoD'), D_[0], pd, rodr(un(np.float64([D_[1]]))[0], np.radians(roda))@mira((-1, 0, 0), D_[1])); P['leitor'] = (R(*lei), O); return P
def pisa(b, ps, pes):
    for f, (P, r) in enumerate(ps):
        for (s, l), v in zip(LADOS, pes(f)): x, y, z = v[:3]; g = v[3] if len(v) > 3 else 0; a = np.radians(g); al = TO*A(s, 1, 1)+A(x*s, y, z)+A(0, .165*(np.cos(a)-1)-.095*np.sin(a), .165*np.sin(a)+.095*(np.cos(a)-1)); b.ik(P, ('coxa'+l, 'canela'+l, 'pe'+l), al, (.25*s, -1, .1), R(g))
    return ps
def apoia(b, ps, mao):                               # a mao esquerda e bengala: fica onde pisou
    for f, (P, r) in enumerate(ps):
        v = mao(f)
        if v is not None: k = v[3]; Q = dict(P); b.ik(Q, ('bracoE', 'antebracoE', 'maoE'), v[:3], (.7, .7, .3), R(-30+8*np.sin(f*.2))); [P.__setitem__(n, (P[n][0]*(1-k)+Q[n][0]*k if k in (0, 1) else rmix(P[n][0], Q[n][0], k), O)) for n in ('bracoE', 'antebracoE', 'maoE')]
    return ps
def rmix(a, b, k): from scipy.spatial.transform import Rotation as Rt; r = Rt.from_matrix(a); return (r*Rt.from_rotvec((r.inv()*Rt.from_matrix(b)).as_rotvec()*k)).as_matrix()
def veste(b, ps): cadeia(ps, b.B, ['recibo%d' % i for i in range(1, 5)], 70, 5, .85); [cadeia(ps, b.B, ['sacola%d' % i], 60+12*i, 2.6, .9) for i in (1, 2, 3)]; return ps
def luz(ps, ks): return escala(ps, dict(acesa=ks))
def anda(b, corre=False):
    n, ap, v = (18, .46, 3.1) if corre else (40, .66, .85); L = v*n/FPS*ap; ps = []; pe = []
    for f in range(n+1):
        t = (f % n)/n; w = 2*np.pi*t; c, s = np.cos(w), np.sin(w); y = [passada(t, L, ap, .13 if corre else .06), passada(t+.5, L, ap, .13 if corre else .06)]; pe.append([(.02, a, z, g) for a, z, g in y])
        if corre: a_, h, _ = passada(t+.62, L*.8, .45, .20); P = pose(b, (16+4*np.sin(2*w), 0, 8*c), (0, 0, -.12+.035*np.cos(2*w+.8)), (12, 0, -6*c), (2, 0, -8*c), (10+4*np.sin(2*w+1), 4*s, -3*c), (-46, 0, 6*s), .16+.03*np.sin(2*w), (4, 6*s, 0), 16+6*np.sin(2*w), (.34, -.62+a_, .16+h), (R(-30), 10-20*(h > 0)), ((-.52, -.62+.10*s, 1.30+.05*np.sin(2*w)), (.12, -1, -.10+.12*s)), (-1, .3, .3), roda=10*s)
        else: a_, h, _ = passada(t+.40, L*.9, .62, .10); P = pose(b, (5+1.5*np.sin(2*w), 3*s, 5*c), (.02*s, 0, -.045-.014*np.cos(2*w-.4)), (5, -2*s, -3*c), (3, 0, -4*c), (3+2*np.sin(2*w-.8), 5*np.sin(w-.6), -2*c), (-14+3*np.sin(2*w-1), 0, 14*np.sin(w-.7)), .02, (6+3*np.sin(2*w), 9*np.sin(w-1), 10*np.sin(w-.9)), 0, (.36, -.42+a_, .16+h), (R(-30), 8+14*(h > 0)), ((-.62, .34+.03*s, 1.36+.03*np.sin(2*w-1)), (.30, -.92, .10+.05*np.sin(2*w-1.5))), roda=0)
        ps.append((P, O))
    ps = veste(b, pisa(b, ps, lambda f: pe[f])); return luz(ps, [(0, 1 if corre else .002), (n, 1 if corre else .002)])
def faz(b, ks, n, laco, pes, acesa, mao=None): ps = pisa(b, molas(ks, n, laco), pes); ps = apoia(b, ps, mao) if mao else ps; ps[-1] = ps[0] if laco else ps[-1]; return luz(veste(b, ps), acesa)
def clipes(b):
    p = lambda **k: pose(b, **k); ch = lambda f: ((.02, .06, 0, 0), (.02, -.08, 0, 0)); M = lambda f: (.36, -.44, .165, 1)
    A0 = p(q=(6, 0, 0), dq=(0, 0, -.050), col=(5, 0, 0), pei=(3, 0, 0), pes=(6, 0, 0), cab=(16, 0, 0)); A1 = p(q=(5, 0, 0), dq=(0, 0, -.036), col=(2, 0, 0), pei=(0, 0, 0), bal=(-2, 1, 0), pes=(2, 0, 0), cab=(14, 4, 0)); A2 = p(q=(5, 0, 0), dq=(0, 0, -.036), col=(2, 0, 0), pei=(0, 0, 0), bal=(-2, 1, 0), pes=(-6, 0, 20), cab=(2, 24, 30), boca=4); A3 = p(q=(6, 0, 0), dq=(0, 0, -.048), col=(5, 0, 0), pei=(3, 0, 0), pes=(-6, 0, 22), cab=(2, 30, 32), lei=(0, 0, 18))
    parado = faz(b, [(0, A0), (24, A0), (48, A1), (60, A1), (63, A2), (80, A2), (84, A3), (96, A3), (112, A0), (120, A0)], 120, True, ch, [(0, .002), (120, .002)], M)
    # aviso: a luz pisca ABERTO, o pescoco desenrola ate em cima e o leitor aponta
    W0 = p(q=(6, 0, 0), dq=(0, 0, -.050), pes=(6, 0, 0), cab=(16, 0, 0)); W1 = p(q=(9, 0, 0), dq=(0, .03, -.09), col=(8, 0, 0), pei=(4, 0, 0), pes=(20, 0, 0), cab=(30, 0, 0)); W2 = p(q=(-2, 0, 0), dq=(0, .03, -.03), col=(-4, 0, 0), pei=(-6, 0, 0), bal=(-6, 0, 0), pes=(-44, 0, 0), est=.40, cab=(4, 0, 0), boca=6, D_=((-.55, -.35, 1.62), (.05, -1, .10)), pd=(-.8, .4, .6)); W3 = p(q=(-2, 0, 0), dq=(0, .03, -.03), col=(-4, 0, 0), pei=(-6, 0, 0), bal=(-6, 0, 0), pes=(-48, 0, 0), est=.46, cab=(8, 38, 0), boca=12, D_=((-.50, -.40, 1.62), (.16, -1, -.12)), pd=(-.8, .4, .6), roda=40)
    aviso = faz(b, [(0, W0), (5, W1), (12, W1), (20, W2), (36, W2), (39, W3), (54, W3)], 54, False, ch, [(0, .002), (3, .002), (4, 1), (6, .002), (9, .002), (10, 1), (54, 1)], M)
    S1 = p(q=(14, 0, 0), dq=(0, .12, -.16), col=(12, 0, 0), pei=(8, 0, 0), bal=(6, 0, 0), pes=(30, 0, 0), cab=(40, 0, 0)); S2 = p(q=(10, 0, 0), dq=(0, -.22, -.04), col=(2, 0, 0), pei=(-10, 0, 0), bal=(-8, 0, 0), pes=(-10, 0, 0), est=.62, cab=(2, -10, 0), boca=34, E_=(.42, -.72, 1.44), ge=(R(-90), -14), D_=((-.62, -.62, 1.70), (.32, -1, -.12)), pd=(-1, .3, .6)); S3 = p(q=(10, 0, 0), dq=(0, -.22, -.04), col=(2, 0, 0), pei=(-10, 0, 0), bal=(-4, 0, 0), pes=(-14, 0, 0), est=.68, cab=(4, 62, 0), boca=42, E_=(.32, -.80, 1.44), ge=(R(-90), 26), D_=((-.62, -.62, 1.70), (.32, -1, -.12)), pd=(-1, .3, .6))
    ps_ = lambda f: (trilho(f, [(0, (.02, .06, 0, 0)), (7, (.02, .06, 0, 0)), (11, (.05, -.40, 0, 0)), (60, (.05, -.40, 0, 0))]), (.02, .10, .05*suave((f-7)/4), 20*suave((f-7)/4))); susto = faz(b, [(0, W0), (4, S1), (8, S1), (11, S2), (17, S2), (21, S3), (36, S3)], 36, False, ps_, [(0, .002), (7, .002), (9, 1), (36, 1)])
    # pegar: o braco inteiro se desdobra, passa por cima, engancha e traz para o scanner da boca
    G1 = p(q=(0, 0, -8), dq=(0, .08, -.06), col=(-2, 0, -6), pei=(-6, 0, -8), pes=(-10, 0, 8), cab=(10, 0, 0), D_=((-.80, .62, 1.62), (.2, -.6, .8)), pd=(-1, 0, 1)); G2 = p(q=(18, 0, 10), dq=(0, -.14, -.12), col=(12, 0, 8), pei=(6, 0, 12), bal=(8, 0, 4), pes=(-20, 0, -4), cab=(14, 0, 0), boca=10, D_=((-.24, -1.62, 1.00), (.12, -.92, -.36)), pd=(-1, 0, .6)); G3 = p(q=(18, 0, 10), dq=(0, -.14, -.12), col=(12, 0, 8), pei=(6, 0, 12), bal=(8, 0, 4), pes=(-20, 0, -4), cab=(16, 0, 0), boca=10, D_=((-.24, -1.56, 1.02), (.70, -.5, -.45)), pd=(-1, 0, .6), lei=(0, -46, 0)); G4 = p(q=(4, 0, 0), dq=(0, .04, -.05), col=(0, 0, 0), pei=(-4, 0, 0), bal=(-4, 0, 0), pes=(-22, 0, 0), est=.12, cab=(18, 14, 0), boca=26, D_=((-.62, -.64, 1.16), (.82, -.40, -.10)), pd=(-1, .5, .3), lei=(0, -46, 0))
    pegar = faz(b, [(0, W0), (6, G1), (11, G1), (16, G2), (19, G2), (22, G3), (27, G3), (38, G4), (48, G4)], 48, False, ch, [(0, 1), (48, 1)], M)
    # procurar: a cabeca vai para um lado e o leitor para o outro
    D1 = p(q=(8, 0, 6), dq=(.02, 0, -.06), col=(6, 0, 6), pei=(4, 0, 8), pes=(-20, 0, 60), est=.20, cab=(12, 0, 58), D_=((-.62, -.72, 1.05), (-.30, -1, -.20)), pd=(-1, .3, .5)); D2 = p(q=(8, 0, 6), dq=(.02, 0, -.06), col=(6, 0, 6), pei=(4, 0, 8), pes=(34, 0, 66), est=.26, cab=(20, 20, 70), D_=((-.62, -.72, .82), (-.55, -1, -.10)), pd=(-1, .3, .5), lei=(0, 0, -16)); D3 = p(q=(8, 0, -8), dq=(-.02, 0, -.06), col=(6, 0, -8), pei=(4, 0, -10), pes=(-30, 0, -50), est=.20, cab=(8, 0, -48), D_=((-.20, -1.0, 1.02), (.60, -1, -.16)), pd=(-1, .3, .5)); D4 = p(q=(8, 0, -8), dq=(-.02, 0, -.06), col=(6, 0, -8), pei=(4, 0, -10), pes=(-52, 0, -56), est=.30, cab=(16, -26, -62), D_=((-.10, -1.02, .74), (.75, -1, -.05)), pd=(-1, .3, .5), lei=(0, 0, 14), boca=6)
    procurar = faz(b, [(0, D1), (14, D1), (30, D2), (44, D2), (62, D3), (72, D3), (76, D4), (96, D4), (114, D1), (120, D1)], 120, True, ch, [(0, 1), (120, 1)], M)
    return [('Parado', parado), ('Andar', anda(b)), ('Correr', anda(b, True)), ('Aviso', aviso), ('Susto', susto), ('Pegar', pegar), ('Procurar', procurar)]
if __name__ == '__main__': b = modelo(float(sys.argv[2])); fecha(b, clipes(b), sys.argv[1])
