"""O Carrinho: fechado e o mesmo carrinho de sempre (mesmas medidas do SM_Carrinho). Os dentes ja estao la dentro quando voce repara.  python3 m_carrinho.py saida.glb 1"""
from monstro import *
BX = [A(-.24, -.42, 0), A(.24, -.42, 0), A(.29, .42, 0), A(-.29, .42, 0)]; ZC = .70; EIXO = A(0, .36, .06); DOB = A(0, .42, ZC); LX = 10; YF = .30-.150*LX
INOX, VERM, PRE = srgb('8d9196'), srgb('8c1b1d'), srgb('08090b')
def aro(k, z, r=0.):                                 # contorno da cesta encolhido de r
    return [A(*(b*k*A(1-r/.26, 1-r/.42, 1)))+A(0, 0, z) for b in BX]
def bolsa(p, z0, z1, folga):                         # caixa afunilada por dentro da grade
    z = p[..., 2]; k = np.interp(z, [.45, .70, .95], [.85, .93, 1.]); y = p[..., 1]; hx = (.265+.03*y/.42)*k-folga; return smax(smax(np.abs(p[..., 0])-hx, np.abs(y)-(.42*k-folga), .07), np.maximum(z-z1, z0-z), .05)
CARNE = lambda V, N: mix(mix(srgb('4a2c34'), srgb('1a0f16'), sm(-.5, 1.0, noise(V, 14)+.4*noise(V, 50))), srgb('8a6a70'), .45*np.exp(-(noise(V, 24)/.08)**2))
def goela(p, cima):
    d = bolsa(p, .44, .97, .022)+.0045*np.sin(np.arctan2(p[..., 0], p[..., 2]-.70)*17+noise(p, 7)*2)+.004*noise(p, 26); d = np.abs(d)-.0065; corte = (.795-p[..., 2]) if cima else (p[..., 2]-.712-.012*np.sin(p[..., 1]*60)); d = smax(d, corte, .006)
    return d if cima else smax(d, -ell(p, (0, .40, .62), (.085, .09, .060)), .010)
def modelo(q_):
    E.Q = q_; b = Bicho('Carrinho'); g = np.random.default_rng(11); n = 12 if q_ < 1.3 else 8
    b.osso('raiz', None, O, (0, 0, .1)).osso('corpo', 'raiz', EIXO, (0, -.40, .10)).osso('cabeca', 'corpo', DOB, (0, -.42, .95)).osso('dentesC', 'cabeca', (0, -.05, .83), (0, -.2, .83)).osso('dentesB', 'corpo', (0, -.05, .77), (0, -.2, .77)).osso('goelaC', 'cabeca', (0, .10, .80), (0, 0, .9)).osso('goelaB', 'corpo', (0, .10, .66), (0, 0, .5)).osso('olhos', 'corpo', (0, .31, .665), (0, .2, .665))
    for i in range(LX): y = .27-.150*i; b.osso('lingua%d' % (i+1), 'lingua%d' % i if i else 'corpo', (0, y, .630+.044*min(i, 4)), (0, y-.150, .630+.044*min(i+1, 4)))
    for l, s in (('E', 1), ('D', -1)):
        for n_, y in (('F', -.38), ('T', .36)): b.osso('roda'+n_+l, 'corpo', (s*.21, y, .06), (s*.21, y-.06, .06))
    lim = lambda *a, **k: (b.add(*a, **k), b.limpo.add(len(b.c.p)-1))
    def cano(p, q, r, cor, osso, mat='molhado', m=2, nn=None): lim(*tube(np.linspace(A(*p), A(*q), m), r, nn or n), cor, mat, osso)
    for z, k in ((.45, .85), (.70, .93), (.95, 1)): a = aro(k, z); [cano(a[i], a[(i+1) % 4], .011, INOX, 'cabeca' if z > .9 else 'corpo') for i in range(4)]
    for i in range(4):
        for t in np.linspace(0, 1, 9): m = BX[i]*(1-t)+BX[(i+1) % 4]*t; p0, p1, p2 = m*.85+A(0, 0, .45), m*.925+A(0, 0, ZC), m+A(0, 0, .95); cano(p0, p1, .004, INOX, 'corpo', nn=8); lim(*tube([p1, p1*.75+p2*.25, p2], [.0012, .004, .004], 8), INOX, 'molhado', 'cabeca')     # a grade de cima e serrada: vira espeto
    for x in np.linspace(-.2, .2, 7): cano((x, -.35, .45), (x, .35, .45), .004, INOX, 'corpo', nn=8)
    for s in (-1, 1): cano((s*.22, .36, .12), (s*.24, .36, .45), .012, INOX, 'corpo'); cano((s*.22, .36, .12), (s*.20, -.40, .14), .012, INOX, 'corpo'); cano((s*.29, .42, .95), (s*.29, .50, 1.02), .011, INOX, 'cabeca')
    cano((-.3, .5, 1.02), (.3, .5, 1.02), .018, VERM, 'cabeca', 'couro')
    for l, s in (('E', 1), ('D', -1)):
        for n_, y in (('F', -.38), ('T', .36)): lim(*torno([(.0005, -.02), (.054, -.02), (.06, -.015), (.06, .015), (.054, .02), (.0005, .02)], 20, R(0, 90), (s*.21, y, .06)), PRE, 'couro', 'roda'+n_+l)
    # por dentro
    b.sdf(lambda p: goela(p, 0), (-.30, -.43, .42), (.30, .47, .76), .0068, 8500/q_**.5, CARNE, 'carne', 'goelaB', .75); b.sdf(lambda p: goela(p, 1), (-.31, -.45, .71), (.31, .45, 1.0), .0068, 6500/q_**.5, CARNE, 'carne', 'goelaC', .75)
    b.add(*tube([(0, .33, .62), (0, .44, .60), (0, .47, .55)], [.090, .075, .03], 18), 1.*A(.002, .001, .001), 'carne', 'goelaB')
    # dentes de gente, na frente e nos lados, com gengiva; alguns sao caninos
    for up, z, osso in ((1, .800, 'dentesC'), (0, .705, 'dentesB')):
        a = aro(np.interp(z, [.45, .7, .95], [.85, .93, 1]), z, .018 if up else .036); tr = curva([a[3]*A(1, .85, 1), a[3]*.5+a[0]*.5, a[0]+A(.035, .07, 0), a[0]*.75+a[1]*.25, a[0]*.5+a[1]*.5, a[1]*.75+a[0]*.25, a[1]+A(-.035, .07, 0), a[1]*.5+a[2]*.5, a[2]*A(1, .85, 1)], 220); s = np.r_[0, np.cumsum(ln(np.diff(tr, axis=0)))]; m = 35 if up else 33; bo = np.cumsum(np.r_[0, g.uniform(.75, 1.3, m)]); bo = bo/bo[-1]*s[-1]; T = un(np.gradient(tr, axis=0))
        b.sdf(lambda p: path(p, [t3(tr[i]+A(0, 0, .010 if up else -.004)) for i in range(0, 220, 16)]+[t3(tr[-1])], [.0165]*15, .01)-.0035*np.cos(cKDTree(tr).query(p.reshape(-1, 3))[1].reshape(p.shape[:-1])/220.*m*2*np.pi)-.0015*noise(p, 50), tr.min(0)-.04, tr.max(0)+.04, .0060, 3800/q_**.5, lambda V, N: mix(srgb('6a3a40'), srgb('281016'), sm(-.6, 1.1, noise(V, 24))), 'carne', osso, .5)
        for i in range(m):
            x = (bo[i]+bo[i+1])/2; j = int(np.interp(x, s, np.arange(220))); lat = T[j]; nr = un(np.cross(lat, A(0, 0, 1))); nr = nr if nr[1]*(-1 if abs(lat[0]) > .7 else 0)+nr[0]*np.sign(tr[j][0])*(abs(lat[1]) >= .7) > 0 else -nr; can = g.random() < .22; h = (.118 if can else .092)*g.uniform(.86, 1.12)*(1 if up else .85)
            if g.random() < .06: continue
            V, F = dente(tr[j]+A(*g.normal(size=3)*.002), lat, un(nr+A(0, 0, g.normal()*.14)), -1 if up else 1, (bo[i+1]-bo[i])*.47, h, .42, 10, .12 if can else .85); k = np.abs(V[:, 2]-tr[j][2])/h; b.add(V, F, mix(srgb('3a2212'), srgb('b7a06a')*g.uniform(.6, 1.02), sm(.02, .6, k))*(1-.35*sm(.8, 2, noise(V+i, 90)))[:, None], 'dente', osso)
    for s in (-1, 1): b.add(*bola((s*.036, .31, .665), .0125, n=14, m=9), lambda V, N: mix(srgb('ffb030'), srgb('200400'), sm(.0055, .004, np.hypot(V[:, 0]-s*.036, V[:, 2]-.665))*(N[:, 1] < 0)), 'luz', 'olhos')     # no fundo da garganta
    # lingua: esteira de caixa, com roletes, rasgada na ponta e o separador grudado
    ll = ['lingua%d' % (i+1) for i in range(LX)]; yz = lambda y: .630+.044*np.clip((.27-y)/.15, 0, 4)
    def pl(V): k = np.clip((.27-V[:, 1])/.150-.5, 0, LX-1-1e-3); i = k.astype(int); f = k-i; return {ll[j]: (i == j)*(1-f)+(i == j-1)*f for j in range(LX)}
    y = np.linspace(.30, YF, 180); la = .098*(1-.10*sm(YF+.35, YF, y)); cima = np.stack([0*y, y, yz(y)+.026+.0030*(np.sin(y*2*np.pi/.024) > .2)], 1).astype(np.float32); vira = np.stack([0*np.linspace(0, np.pi, 14), YF-.026*np.sin(np.linspace(0, np.pi, 14)), yz(YF)+.026*np.cos(np.linspace(0, np.pi, 14))], 1).astype(np.float32); baixo_ = cima[::-3]*A(1, 1, 1)-A(0, 0, .052)
    P = np.r_[cima, vira[1:-1], baixo_]; N = un(np.r_[np.tile(A(0, 0, 1), (180, 1)), un(vira[1:-1]-A(0, YF, yz(YF))), np.tile(A(0, 0, -1), (len(baixo_), 1))]); V, F, N_ = fita(P, N, np.r_[la, np.full(12, la[-1]), la[::-3]], .0028); b.add(V, F, lambda V, N: mix(mix(srgb('232226'), srgb('5a2a2c'), sm(.045, .010, np.abs(V[:, 0]))*.75), srgb('78706a'), .5*sm(.6, 1.6, noise(V*A(1, .3, 1), 30))), 'molhado', pl, N_)
    for i in range(12): yy = .24-.125*i; b.add(*torno([(.0005, -.108), (.010, -.108), (.010, -.100), (.0205, -.097), (.0205, .097), (.010, .100), (.010, .108), (.0005, .108)], 12, R(0, 90), (0, yy, yz(yy))), CROMO, 'molhado', pl)
    for s in (-1, 1): b.add(*tube([(s*.106, yy, yz(yy)) for yy in np.linspace(.27, YF+.015, 28)], .0055, 6), CARNE, 'carne', pl)          # tendao dos dois lados
    Q = R(0, 0, 9); o = A(0, -.78, yz(-.78)+.046); b.add(*cxr(o, (.088, .017, .016), .004, Q), tinta('b3201c', '6a1412', 24, '1a0c0a', .6), 'couro', pl); V, F = letras('PRÓXIMO CLIENTE', .160, 14); b.add((V@R(-90).T+A(0, 0, .0168))@Q.T+o, F, 'e6dcc4', 'papel', pl)
    b.add(*torno([(.0004, .0), (.019, .0), (.021, -.003), (.0004, -.004)], 16, R(8, 0, 0), (.045, -.58, yz(-.58)+.0325)), '9a7a3a', 'molhado', pl)      # a moeda que alguem perdeu
    for i in range(9): t = g.uniform(.1, .9); a = A(g.uniform(-.17, .17), -.355+g.normal()*.01, .84); b.add(*tube([a, a+A(.002, -.004, -.05), a+A(.004, -.002, -.09-.06*t), a+A(.004, -.002, -.10-.06*t)], [.0022, .0012, .0010, .0026], 5), srgb('a8a08c'), 'molhado', 'dentesC')      # baba
    return b
def pose(ab=0, arf=0, vira=0, tomba=0, d=(0, 0, 0), li=(0,)*LX, lz=(0,)*LX, rd=(0, 0, 0, 0)):   # ab: abertura; arf: empina; li/lz: curva da lingua no osso, em x e z
    P = dict(raiz=(R(0, 0, vira), O), corpo=(R(-arf, tomba), d), cabeca=(R(-ab), O)); [P.__setitem__('lingua%d' % (i+1), (R(li[i], 0, lz[i]), O)) for i in range(LX)]; [P.__setitem__('roda'+k, (R(0, 0, r), O)) for k, r in zip(('FE', 'FD', 'TE', 'TD'), rd)]; return P
def monta(b, ks, n, esc, laco=False, treme=None):    # esc: [(quadro, dentes/goela, lingua)]
    ps = molas(ks, n, laco); escala(ps, {**{o: [(f, a) for f, a, _ in esc] for o in ('dentesC', 'dentesB', 'goelaC', 'goelaB', 'olhos')}, 'lingua1': [(f, l) for f, _, l in esc]})
    for f, (P, r) in enumerate(ps):
        P['cabeca'] = (P['cabeca'][0] if P['cabeca'][0][2, 1] <= 0 else np.eye(3), O)       # fechado e fechado: a grade nao atravessa a grade
        if treme: k = treme(f); P['corpo'] = (P['corpo'][0]@R(.7*np.sin(f*2.7)*k, 1.1*np.sin(f*3.4+1)*k), (P['corpo'][1][0]+.003*k*np.sin(f*4.1), *P['corpo'][1][1:])); P['rodaFE'] = (P['rodaFE'][0]@R(0, 0, 14*k*np.sin(f*2.9)), O)
    if laco: ps[-1] = (dict(ps[0][0]), ps[0][1])
    return ps
def clipes(b):
    z = lambda *v: tuple(v)+(0,)*(LX-len(v)); fo = lambda *v: (0, 0, 0, 0)+tuple(v)+(0,)*(LX-4-len(v)); F0 = pose()
    # parado: e um carrinho. Uma vez por volta a roda da frente vira sozinha
    parado = monta(b, [(0, F0), (76, F0), (79, pose(rd=(38, 0, 0, 0))), (92, pose(rd=(38, 0, 0, 0))), (100, F0), (120, F0)], 120, [(0, 0, 0), (120, 0, 0)], True)
    # andar: roda sem ninguem empurrar, com a rodinha ruim batendo
    an = []; n = 30
    for f in range(n+1): w = 2*np.pi*(f % n)/n; P = pose(0, .5*np.sin(2*w), 2.2*np.sin(w), .8*np.sin(w+.8), (.004*np.sin(3*w), 0, .0015*np.abs(np.sin(4*w))), rd=(26*np.sin(4*w), 5*np.sin(2*w+1), 0, 0)); P['_esc'] = {o: .002 for o in ('dentesC', 'dentesB', 'goelaC', 'goelaB', 'olhos', 'lingua1')}; an.append((P, O))
    # correr: galope sobre as rodas de tras, mastigando o ar
    co = []; n = 16
    for f in range(n+1):
        t = (f % n)/n; w = 2*np.pi*t; m = .5+.5*np.cos(w); m = m**1.6; ar = 15+11*np.sin(w-.7); P = pose(14+40*m, ar, 3*np.sin(w), 2.5*np.sin(w+1), (0, -.03*np.sin(w), .02+.035*max(0, np.sin(w-.4))), [2 if i < 4 else 7+17*np.sin(w-.75*i-.6)*(.35+.08*i) for i in range(LX)], [7*np.sin(w-.6*i)*(.03 if i < 4 else .9) for i in range(LX)], (12*np.sin(2*w), -12*np.sin(2*w+1), 0, 0)); P['_esc'] = {o: 1. for o in ('dentesC', 'dentesB', 'goelaC', 'goelaB', 'olhos', 'lingua1')}; co.append((P, O))
    # aviso: primeiro os dentes aparecem atras da grade fechada; depois a tampa sobe um dedo
    aviso = monta(b, [(0, F0), (12, F0), (20, pose(0, -1.5, 0, 0, (0, .02, 0))), (30, pose(0, -1.5, 0, 0, (0, .02, 0))), (34, pose(11, 2, 6)), (44, pose(8, 1, 6)), (47, pose(20, 5, -5, 3)), (60, pose(16, 3, -5, 3))], 60, [(0, 0, 0), (10, 0, 0), (17, 1, 0), (60, 1, 0)], False, lambda f: float(sm(8, 16, f)*sm(58, 40, f)))
    # susto: recua um palmo, abre de uma vez e a esteira chicoteia
    susto = monta(b, [(0, F0), (4, pose(0, -3, 0, 0, (0, .16, 0))), (8, pose(0, -3, 0, 0, (0, .18, 0))), (11, pose(74, 34, 0, 0, (0, -.28, .03), (8, 6, 4, 4, 4, 2, 2, 4, 6, 6))), (18, pose(70, 32, 0, 0, (0, -.30, .03), (8, 6, 6, 4, 6, 6, 6, 6, 8, 8), fo(6, 10, 10, 8))), (24, pose(78, 36, 0, -4, (0, -.30, .03), (8, 8, 6, 4, 2, 0, 4, 6, 8, 8), fo(-8, -12, -10, -8))), (36, pose(66, 30, 0, 3, (0, -.28, .03), (8, 6, 6, 6, 8, 8, 8, 8, 6, 6)))], 36, [(0, 0, 0), (7, 0, 0), (10, 1, 1), (36, 1, 1)], False, lambda f: float(sm(9, 12, f)*.8))
    # pegar: lingua desce e enrola, puxa para dentro, a tampa fecha com tudo e ele mastiga duas vezes
    pega = monta(b, [(0, pose(10, 2)), (6, pose(36, 24, 0, 0, (0, .12, 0), (0, 0, 0, 0, -8, -10, -10, -4, 6, 10))), (10, pose(40, 27, 0, 0, (0, .14, 0), (0, 0, 0, 0, -8, -10, -10, -4, 6, 10))), (14, pose(62, 4, 0, 0, (0, -.24, 0), (0, 0, 4, 10, 26, 24, 10, -6, -14, -16))), (18, pose(60, 4, 0, 0, (0, -.24, 0), (0, 0, 4, 10, 26, 10, -30, -46, -50, -50))), (26, pose(52, 18, 0, 0, (0, -.10, 0), (0, -10, -20, -36, -50, -50, -50, -50, -50, -50))), (30, pose(4, -4, 0, 0, (0, 0, 0), (0, -20, -50, -60, -60, -60, -60, -60, -50, -50))), (35, pose(15, 3, 0, 4, (0, .02, 0), (0, -20, -50, -60, -60, -60, -60, -60, -50, -50))), (39, pose(1, -2, 0, -3, (0, .02, 0), (0, -20, -50, -60, -60, -60, -60, -60, -50, -50))), (44, pose(12, 2, 0, -3, (0, .02, 0))), (48, pose(1, -1)), (54, F0)], 54, [(0, 1, .002), (5, 1, 1), (24, 1, 1), (31, 1, .30), (36, 1, .002), (54, 1, .002)], False, lambda f: float(sm(29, 31, f)*sm(54, 44, f)))
    # procurar: gira nas rodas de tras, a lingua fareja o chao
    L1 = (0, 0, 4, 10, 26, 26, 14, -6, -22, -26); L2 = (0, 0, 2, 8, 24, 24, 10, -14, -30, -36); pr = monta(b, [(0, pose(26, 5, 24, 2, li=L1, lz=fo(8, 12, 10, 8))), (16, pose(24, 5, 27, 2, li=L2, lz=fo(8, 12, 10, 8))), (22, pose(22, 3, 28, 2, li=L1, lz=fo(12, 14, 12, 8))), (30, pose(30, 6, 2, -2, li=L2)), (44, pose(24, 5, 0, -2, li=L1)), (52, pose(26, 5, -26, -2, li=L1, lz=fo(-8, -12, -10, -8))), (74, pose(22, 4, -28, -2, li=L2, lz=fo(-12, -14, -12, -8))), (78, pose(36, 12, -28, 0, (0, .04, 0), li=(0, 0, -4, -6, -8, -8, 0, 8, 12, 14))), (90, pose(34, 12, -26, 0, (0, .04, 0), li=(0, 0, -4, -6, -8, -8, 0, 8, 12, 14))), (104, pose(26, 5, 20, 2, li=L1)), (120, pose(26, 5, 24, 2, li=L1))], 120, [(0, 1, 1), (120, 1, 1)], True)
    return [('Parado', parado), ('Andar', an), ('Correr', co), ('Aviso', aviso), ('Susto', susto), ('Pegar', pega), ('Procurar', pr)]
if __name__ == '__main__': b = modelo(float(sys.argv[2])); fecha(b, clipes(b), sys.argv[1])
