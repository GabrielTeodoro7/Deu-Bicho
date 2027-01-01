"""O Repositor: fechado e uma gondola de 2,45 m; em pe tem 3,2 m. As laterais sao os bracos, o rodape sao os pes, o letreiro e a testa.  python3 m_repositor.py saida.glb 1"""
from monstro import *
LG, PF, YF, YT = .80, .30, -.30, .24                    # meia largura util, prateleira: frente e fundo
Z = [.300, .690, 1.080, 1.420, 1.740]; TETO = 2.020; DOBRA = A(0, .12, 1.070); SOBE = .72
QU, JO, TO = A(.150, .08, .360), A(.620, .08, .315), A(.170, .08, .225); OM, CO, PU = A(.865, .150, 2.285), A(.865, 0, .985), A(.865, -.170, 2.210)
N0, N1 = A(0, .140, 2.060), A(0, .080, 2.130); HC = A(0, -.060, 2.215); NP_ = 4
METAL = lambda V, N: mix(tinta('a8a493', '78735f', 5, '3a2616', .9)(V, N), srgb('4a2a18'), .7*sm(.55, 1.4, noise(V*A(1, 1, .5)+7, 9))); ESC = tinta('3c4146', '24282c', 9, '2c1a12', .7); VERM = tinta('841a1c', '561214', 5, '140909', .9)
MD = {l: Mao(PU*A(s, 1, 1)+A(0, -.020, 0), (0, 0, -1), (s, 0, 0), (0, 1, 0), 1.95, .125, .0100, .0145, garra=.045) for s, l in LADOS}
def loc_(p): return (p-HC)/1.30
def bz(x): return -.058+7.5*np.minimum(np.abs(x), .080)**2
def cara(p0):                                        # rosto de quem esta ha 28 anos no turno da noite
    p = loc_(p0); m = mir(p); d = ell(p, (0, .035, .045), (.082, .105, .100)); d = smin(d, ell(p, (0, -.018, -.045), (.062, .066, .086)), .05); d = smin(d, path(m, [(.066, .010, -.040), (.044, -.040, -.112), (0, -.064, -.140)], [.014, .013, .017], .02), .03); d = smin(d, ell(m, (.050, -.050, -.012), (.022, .022, .015)), .02); d = smax(d, -ell(m, (.066, -.050, -.070), (.015, .035, .032)), .025)
    d = smin(d, path(m, [(.006, -.074, .030), (.034, -.072, .046), (.062, -.040, .044)], [.008, .011, .008], .01), .016); d = smin(d, path(p, [(0, -.074, .024), (0, -.094, -.012), (0, -.084, -.026)], [.008, .011, .007], .01), .016); d = smax(d, -ell(m, (.033, -.084, .012), (.0225, .046, .0165), rot('y', -12)), .009)
    fr = p[..., 1] < .0; z = p[..., 2]-bz(p[..., 0]); ab = .0165*np.sqrt(np.clip(1-(p[..., 0]/.078)**4, 0, 1)); d = d-np.where(fr, .0034*np.exp(-((np.abs(z)-ab-.003)/.004)**2)*(np.abs(p[..., 0]) < .082), 0); d = np.where(fr, smax(d, -smax(np.maximum(np.abs(z)-ab, np.abs(p[..., 0])-.078), -(ell(p, (0, -.018, -.045), (.062, .066, .086))+.022), .003), .003), d)
    for k, a in ((.030, .0020), (.040, .0016), (.051, .0011)): d = d+np.where(fr, a*np.exp(-((np.abs(z)-k)/.0030)**2)*sm(.035, .060, np.abs(p[..., 0])), 0)
    d = smin(d, ell(m, (.082, .036, .0), (.010, .020, .030)), .010); return (d-.0008*noise(p, 58)-.0015*np.exp(-(noise(p, 21)/.06)**2)-.0010*np.cos(p[..., 2]*420+noise(p, 12)*2)*sm(.050, .070, p[..., 2])*fr)*1.30
def modelo(q_):
    E.Q = q_; b = Bicho('Repositor'); g = np.random.default_rng(17); lado = .20*q_
    b.osso('raiz', None, O, (0, 0, .1)).osso('corpo', 'raiz', (0, .05, .36), (0, .05, 1.0)).osso('tronco', 'corpo', DOBRA, (0, .12, 2.0)).osso('letreiro', 'tronco', (0, YF-.025, 2.435), (0, YF-.025, 2.05)); pn = [N0+(N1-N0)*i/NP_ for i in range(NP_+1)]
    for i in range(NP_): b.osso('pescoco%d' % (i+1), 'pescoco%d' % i if i else 'tronco', pn[i], pn[i+1])
    b.osso('cabeca', 'pescoco%d' % NP_, N1, HC+A(0, 0, .16)).osso('mandibula', 'cabeca', HC+A(0, .02, -.03), HC+A(0, -.07, -.15))
    for i, z in enumerate(Z): b.osso('prat%d' % (i+1), 'corpo' if i < 2 else 'tronco', (0, 0, z), (0, 0, z+.2))
    for s, l in LADOS:
        k = A(s, 1, 1); b.osso('braco'+l, 'tronco', OM*k, CO*k).osso('antebraco'+l, 'braco'+l, CO*k, PU*k).osso('mao'+l, 'antebraco'+l, PU*k, PU*k+A(0, 0, -.18)); MD[l].ossos(b, 'mao'+l, l); b.osso('coxa'+l, 'corpo', QU*k, JO*k).osso('canela'+l, 'coxa'+l, JO*k, TO*k).osso('pe'+l, 'canela'+l, TO*k, TO*k+A(0, -.2, -.15)); b.polo.update({'braco'+l: (0, 0, -1), 'coxa'+l: (s, 0, 0)})
    # movel
    def cx(c, h, cor, o, m='couro', r=.004, Q=None):
        V, F = cxr(c, h, r, Q)
        while callable(cor) and sorted(h)[1] > .03:   # chapa grande ganha pontos para a sujeira aparecer: parte a aresta mais longa
            L = np.stack([ln(V[F[:, i]]-V[F[:, (i+1) % 3]]) for i in range(3)], 1); i = L.argmax(1); g_ = (L.max(1) > lado)&(ln(np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]])) > .012*lado/.17)
            if not g_.any(): break
            q = np.arange(len(F))[g_]; a_, b_, c_ = F[q, i[q]], F[q, (i[q]+1) % 3], F[q, (i[q]+2) % 3]; k = len(V)+np.arange(len(q)); V = np.r_[V, (V[a_]+V[b_])/2]; F = np.r_[F[~g_], np.c_[a_, k, c_], np.c_[k, b_, c_]]
        b.add(V, F, cor, m, o)
    for i, z in enumerate(Z):
        o = 'corpo' if i < 3 else 'tronco'; o = 'corpo' if i < 2 else 'tronco'; f = YF+(.0 if i < 2 else .030*(i-1)); cx((0, (f+YT)/2, z-.012), (LG, (YT-f)/2, .012), METAL, o); cx((0, f-.006, z-.010), (LG, .006, .022), VERM if i % 2 == 0 else tinta('d9b63a', '9a7a2a', 8, '1c140c', .6), o, 'papel')
        for x in np.arange(-.66, .70, .33): x = x+g.normal()*.03; pr = ('9,99', '0,00', '12,96', '1,99', 'GRÁTIS', '9,99')[int(g.integers(6))]; cx((x, f-.0135, z-.010), (.046, .0015, .0175), 'd8d0b4', o, 'papel', .001); V, F = letras(pr, .070, 9); b.add(V+A(x, f-.0158, z-.010), F, '8c1a18' if pr != 'GRÁTIS' else '1c1a18', 'papel', o)
    for o, z0, z1 in (('corpo', .24, 1.060), ('tronco', 1.066, 2.44)): cx((0, YT+.014, (z0+z1)/2), (LG, .010, (z1-z0)/2), METAL, o); [cx((x, YT+.034, (z0+z1)/2), (.022, .012, (z1-z0)/2), ESC, o) for x in (-.74, 0, .74)]
    cx((0, -.03, 2.432), (LG+.10, .285, .014), METAL, 'tronco'); [cx((s*.862, -.03, .610), (.050, .255, .365), METAL, 'corpo', r=.008) for s in (-1, 1)]; [cx((s*.862, YF+.012, .610), (.052, .014, .365), VERM, 'corpo', r=.004) for s in (-1, 1)]
    cx((0, YF-.030, 2.225), (LG+.10, .014, .205), VERM, 'letreiro', r=.008); [cx((0, YF-.046, z), (LG+.085, .003, .007), 'd8b43a', 'letreiro', 'papel', .001) for z in (2.045, 2.405)]; V, F = letras('OFERTA', .86, 34); b.add(V+A(-.28, YF-.0455, 2.225), F, tinta('e6dcc0', 'b0a384', 7, '241a14', .7), 'papel', 'letreiro'); V, F = letras('LEVE 1', .40, 24); b.add(V+A(.52, YF-.0455, 2.282), F, 'd8b43a', 'papel', 'letreiro'); V, F = letras('VOLTE 0', .44, 24); b.add(V+A(.52, YF-.0455, 2.165), F, 'd8b43a', 'papel', 'letreiro')
    for s, l in LADOS:                               # rodape = pes; por baixo, sola e dedos
        cx((s*.440, -.03, .128), (.425, .262, .104), ESC, 'pe'+l, r=.012); [cx((s*(.115+.163*i), YF+.004, .112), (.079, .016, .092), tinta('4a4c4e', '2a2826', 9, '1a120c', .8), 'pe'+l, r=.018) for i in range(5)]; cx((s*.440, -.03, .013), (.415, .255, .013), PRETO, 'pe'+l)
    # produtos: caixas, latas, vidros, garrafas
    CP = ('b5872a', '7a1a1c', '2c5a78', '8a8f94', '3f6a4a', '8a5a8a', 'c9b48a', 'a5481e')
    for i, z in enumerate(Z):
        x = -LG+.05; f = YF+(.0 if i < 2 else .030*(i-1)); h_ = (Z[i+1] if i < 4 else TETO)-z-.05
        while x < LG-.10:
            t = int(g.integers(5)); cor = CP[int(g.integers(len(CP)))]; w = g.uniform(.040, .072); h = min(h_*.5, g.uniform(.09, .15)); n = int(g.integers(1, 4)); tn = tinta(cor, '3a2c22', 11, '100c0a', .55)
            if g.random() < .12: x += .11; continue
            for _ in range(n):
                if x+2*w > LG-.03: break
                y = f+.030+w+g.uniform(0, .03); o = A(x+w, y, z); Q = R(0, 0, g.normal()*7); p_ = 'prat%d' % (i+1)
                if t == 0: b.add(*cxr(o+A(0, 0, h), (w*.95, min(w, .045), h), .004, Q), tn, 'papel', p_); b.add(*cxr(o+A(0, -.0, h*1.1)+Q@A(0, -min(w, .045)-.0008, 0), (w*.62, .0008, h*.38), .0005, Q), 'd0c5a4', 'papel', p_)
                elif t == 1: r = min(w, .044); hh = h*.80; b.add(*torno([(.0005, 0), (r, 0), (r, .012), (r*.985, .014), (r*.985, 2*hh-.014), (r, 2*hh-.012), (r, 2*hh), (.0005, 2*hh-.004)], 14, None, o), lambda V, N, tn=tn, z=z, hh=hh: mix(tn(V, N), CROMO(V, N), 1.*((V[:, 2] < z+.0125)|(V[:, 2] > z+2*hh-.0125))), 'molhado', p_)
                elif t == 2: r = min(w, .040); b.add(*torno([(.0005, 0), (r, .002), (r, h*1.15), (r*.35, h*1.55), (r*.32, h*1.85), (r*.42, h*1.86), (r*.42, h*2), (.0005, h*2)], 12, None, o), tn, 'molhado', p_)
                elif t == 3: r = min(w, .046); hh = h*.72; b.add(*torno([(.0005, 0), (r, .002), (r, 1.55*hh), (r*.86, 1.7*hh), (r*.92, 1.72*hh), (r*.92, 2*hh), (.0005, 2*hh)], 13, None, o), lambda V, N, z=z, hh=hh: mix(tinta('7a7a4a', '3a4a30', 14, '14140c', .6)(V, N), srgb('8c1b1d'), 1.*(V[:, 2] > z+1.705*hh)), 'molhado', p_)
                else: b.add(*cxr(o+A(0, 0, h*.55), (w*.9, min(w, .05), h*.55), .012, Q), tn, 'tecido', p_)
                x += 2*w+.006
            x += .012
    o = A(.26, YF+.115, Z[3]); [b.add(*bola(o+A(x, -.030+.02*(j % 2), zz), .021, R(g.uniform(-30, 30), 0, g.uniform(-40, 40)), 12, 8), lambda V, N, c=o+A(x, -.030+.02*(j % 2), zz): (lambda d: mix(mix(srgb('d6cdb4'), srgb('8a3a34'), .6*sm(.0, .8, noise(V, 60))), srgb('0a0604'), 1.*(d > .90))*1.)(un(V-c)@un(A(-.1, -1, .12))), 'olho', 'prat4') for j, (x, zz) in enumerate(((-.032, .030), (.016, .028), (-.008, .066), (.036, .070), (-.034, .100), (.010, .108)))]      # o pote de azeitona nao e de azeitona
    b.add(*torno([(.0005, 0), (.066, .002), (.066, .003), (.0005, .004)], 16, None, o), 'b09a62', 'molhado', 'prat4').add(*torno([(.066, .150), (.068, .150), (.068, .176), (.0005, .178)], 16, None, o), 'a87a2c', 'molhado', 'prat4')
    # o que segura as prateleiras: espinha e costelas, que aparecem quando ele dobra
    CARNE = lambda V, N: mix(mix(srgb('7c6a66'), srgb('4a3a40'), sm(-.5, 1.1, noise(V, 10))), srgb('6a2430'), .55*np.exp(-(noise(V, 17)/.08)**2))
    def dentro(p):
        m = mir(p); d = path(p, [(0, .185, .40), (0, .165, .90), (0, .160, 1.30), (0, .170, 1.80), (0, .150, 2.05)], [.050, .046, .050, .046, .040], .03); s = np.clip(np.round((p[..., 2]-.42)/.095), 0, 17)*.095+.42; d = smin(d, ell(np.stack([p[..., 0], p[..., 1], p[..., 2]-s], -1), (0, .125, 0), (.020, .050, .024)), .02)
        for z in (.55, .92, 1.26, 1.58, 1.88): d = smin(d, path(m, [(.03, .18, z), (.25, .205, z+.05), (.52, .190, z+.02), (.72, .150, z-.07)], [.017, .020, .015, .010], .01), .02)
        return d-.004*noise(p, 24)
    b.sdf(dentro, (-.76, .05, .33), (.76, .27, 2.12), .0088, 7000/q_**.5, CARNE, 'carne', lambda V: (lambda k: dict(tronco=k, corpo=1-k))(sm(.95, 1.20, V[:, 2])), .8)
    # bracos: montante perfurado por fora, tendao por dentro
    for s, l in LADOS:
        k = A(s, 1, 1); cx(OM*k*A(1, 1, 0)+A(0, .005, 1.650), (.040, .080, .655), METAL, 'braco'+l, r=.008); cx(OM*k*A(1, 0, 0)+A(0, -.055, 1.70), (.010, .105, .56), ESC, 'braco'+l); [cx(OM*k*A(1, 0, 0)+A(s*.041, .155, z), (.0015, .010, .017), PRETO, 'braco'+l, r=.001) for z in np.arange(1.06, 2.28, .075)]
        cx(PU*k*A(1, 1, 0)+A(0, 0, 1.585), (.036, .034, .600), METAL, 'antebraco'+l, r=.008); [cx(PU*k*A(1, 1, 0)+A(s*.037, 0, z), (.0015, .010, .017), PRETO, 'antebraco'+l, r=.001) for z in np.arange(1.03, 2.18, .075)]
        for o, r, n in ((OM*k, .062, 'braco'+l), (CO*k, .058, 'antebraco'+l)): b.add(*torno([(.0005, -.050), (r*.8, -.050), (r, -.040), (r, .040), (r*.8, .050), (.0005, .050)], 18, R(0, 90), o), FERRO, 'molhado', n)
        cx(CO*k+A(0, .075, .035), (.038, .090, .050), METAL, 'braco'+l, r=.01); cx(CO*k+A(0, -.090, .035), (.034, .100, .046), METAL, 'antebraco'+l, r=.01)
        for y, a, c_, n in ((.150, 2.24, 1.03, 'braco'+l), (-.165, 1.03, 2.16, 'antebraco'+l)):
            for j in range(3): x0 = s*(.825-.004*j); b.add(*tube(curva([(x0, y-.03+.03*j, a), (x0-s*.012, y-.02+.02*j+.01, a*.7+c_*.3), (x0-s*.016, y+.02-.02*j, a*.3+c_*.7), (x0, y+.025-.025*j, c_)], 14), [.008]+[.013]*12+[.007], 7), CARNE, 'carne', n)
        nl = MD[l].nomes(l); w = MD[l].w; b.sdf(MD[l].sdf, np.minimum(w+A(-.10, -.09, -.62), w+A(.10, .12, .06)), w+A(.11, .12, .06), .0056, 3600/q_**.5, lambda V, N: mix(mix(PELE_(V, N), METAL(V, N)*.55, .6), srgb('2a2226'), .7*sm(2.02, 1.72, V[:, 2])), 'carne', ['mao'+l]+nl, .6); b.add(*MD[l].unhas(), FERRO, 'molhado', nl)      # unhas: ganchos de gancheira
        cx(w+A(0, .004, .010), (.046, .036, .024), FERRO, 'mao'+l, 'molhado', r=.008)
        # pernas dobradas atras da primeira fileira
        for a, c_, r, n in ((QU*k, JO*k, .052, 'coxa'+l), (JO*k, TO*k, .044, 'canela'+l)): b.sdf(lambda p: smin(cone(p, a, c_, r, r*.72), fibras(p, a, c_, 5, r*.62, r*.30, [r*.26, r*.36, r*.30, r*.2], .012), .012)-.003*noise(p, 22), np.minimum(a, c_)-.09, np.maximum(a, c_)+.09, .0072, 1700/q_**.5, CARNE, 'carne', n, .6)
        b.add(*bola(JO*k, .060, n=14, m=9), CARNE, 'carne', 'canela'+l).add(*bola(QU*k, .064, n=12, m=8), CARNE, 'carne', 'coxa'+l).add(*torno([(.0005, -.03), (.060, -.03), (.060, .03), (.0005, .03)], 16, None, TO*k), FERRO, 'molhado', 'pe'+l)
    # pescoco sanfonado e rosto
    m = 26; t = np.linspace(-.6, 1.15, m); b.add(*tube([N0+(N1-N0)*float(x) for x in t], .058+.010*np.cos(np.arange(m)*np.pi*.9)+.012*np.abs(t-.4), 16), CARNE, 'carne', lambda V: (lambda c: {('tronco' if j < 0 else 'pescoco%d' % (j+1) if j < NP_ else 'cabeca'): np.maximum(1-np.abs(c-j), 0) for j in range(-1, NP_+1)})(np.clip(((V-N0)@un(N1-N0))/ln(N1-N0)*NP_-.5, -1, NP_)))
    def cor_c(V, N):
        p = loc_(V); m = mir(p); k = tinta('a0968a', '7a6e6a', 8, '3c3238', .6)(V, N); k = mix(k, srgb('17100f'), .9*sm(1.35, .80, ln((m-A(.033, -.066, .012))/A(.024, .05, .019)))); z = np.abs(p[:, 2]-bz(p[:, 0])); k = mix(k, srgb('4a2a2c'), .7*sm(.030, .017, z)*sm(.088, .078, m[:, 0])*(p[:, 1] < 0)); return mix(k, srgb('080405'), 1.*(z < .0175)*(m[:, 0] < .079)*(ell(p, (0, -.018, -.045), (.062, .066, .086)) < -.009)*(p[:, 1] < 0))
    b.sdf(cara, HC-A(.15, .16, .22), HC+A(.15, .21, .22), .0042, 7500/q_**.5, cor_c, 'carne', lambda V: (lambda p: (lambda j: dict(mandibula=j, cabeca=1-j))(sm(.004, -.006, p[:, 2]-bz(p[:, 0]))*sm(.040, .0, p[:, 1])))(loc_(V)), .6)
    for up in (1, 0):                                # dentes: etiquetas de preco amareladas, compridas demais
        for i in range(13): x = (i-6)*.0115; th = np.clip(x/.066, -1.25, 1.25); y = -.018-.066*np.cos(th)+.005; h = g.uniform(.0155, .0200); V, F = dente(HC+A(x*.97, y, bz(x)+(.0185 if up else -.0185))*1.30, (np.cos(th), np.sin(th), 0), (np.sin(th), -np.cos(th), 0), -1 if up else 1, .0074, h*1.30, .32, 8, .9); b.add(V, F, DENTE, 'dente', 'cabeca' if up else 'mandibula')
    for s in (-1, 1): o = HC+A(s*.033, -.054, .012)*1.30; b.add(*bola(o, .0200, n=14, m=9), 'a09a86', 'olho', 'cabeca'); b.add(*torno([(.0078, .0185), (.0068, .0200), (.0030, .0206), (.0004, .0208)], 12, R(90), o), lambda V, N, o=o: mix(srgb('ffd070'), srgb('080400'), sm(.0042, .0034, np.hypot(V[:, 0]-o[0], V[:, 2]-o[2]))), 'luz', 'cabeca')
    for x, z, a, t_ in ((-.045, .100, 14, '1,99'), (.066, -.035, -22, '0,50'), (.020, .128, -8, '9,99')):       # a etiquetadora passou por aqui
        y = np.linspace(-.25, 0, 500); y = float(y[np.argmax(cara(np.stack([0*y+x, y, 0*y+z], 1).astype(np.float32)+HC) < 0)]); Q = mira((0, -1, 0), -grad(cara, HC+A(x, y, z)[None], 4e-3)[0]*-1)@R(0, a, 0); o = HC+A(x, y, z)+grad(cara, HC+A(x, y, z)[None], 4e-3)[0]*.003; b.add(*cxr(o, (.027, .0010, .0145), .0006, Q), 'd6bc4a', 'papel', 'cabeca'); V, F = letras(t_, .040, 9); b.add((V+A(0, -.0022, 0))@Q.T.astype(np.float32)+o, F, '1a1410', 'papel', 'cabeca')
    return b
# ---- atuacao
NMAO = ('chao', 'frente', 'dobrada', 'lado')
def gm(m, s): return dict(chao=R(-12)@R(0, 0, 0), frente=R(-85), lado=R(0, 0, 62*s)@R(-82), fora=R(0, -58*s, 0)@R(-40))[m]     # em repouso dedos para baixo, palma para tras
def pose(b, sobe=SOBE, inc=(0, 0, 0), dx=(0, 0), tr=(0, 0, 0), let=0., est=0., pes=(0, 0, 0), cab=(0, 0, 0), boca=0., E_=None, D_=None, me='chao', md='chao', cu=(12, 12), lq=0, pr=0., polo=(1, .8, .15)):
    P = dict(corpo=(R(*inc), (dx[0], dx[1], sobe)), tronco=(R(*tr), O), letreiro=(R(-let), O)); ax = un((N1-N0)[None])[0]*.35+np.array((0, -.80, .48))
    for i in range(NP_): P['pescoco%d' % (i+1)] = (R(*(A(*pes)/NP_)), t3(ax*est/(NP_+1)) if i else O)
    P['cabeca'] = (np.eye(3), t3(ax*est*2/(NP_+1)))
    if est > .02: b.mundo_(P, 'cabeca', R(*cab))
    P['mandibula'] = (R(boca), O)
    for i in range(5): P['prat%d' % (i+1)] = (R(0, 0, .35*pr*(-1)**i), (.008*pr*(-1)**i, 0, .012*abs(pr)))
    for (s, l), t, m, c in zip(LADOS, (E_, D_), (me, md), cu):
        if t is not None: b.ik(P, ('braco'+l, 'antebraco'+l, 'mao'+l), t, A(*polo)*A(s, 1, 1), gm(m, s)); MD[l].fecha(P, l, c, c*1.2, lq)
    return P
def pisa(b, ps, pes):
    for f, (P, r) in enumerate(ps):
        for (s, l), v in zip(LADOS, pes(f)): g = v[3] if len(v) > 3 else 0; a = np.radians(g); al = TO*A(s, 1, 1)+A(v[0]*s, v[1], v[2])+A(0, 0, .36*np.sin(abs(a))); d = al-b.onde(P, 'coxa'+l); fechado = ln(d) < .19; b.ik(P, ('coxa'+l, 'canela'+l, 'pe'+l), al, (s, -.55*(not fechado), .05), R(g))
    return ps
def faz(b, ks, n, laco, pes, treme=None):
    ps = pisa(b, molas(ks, n, laco), pes)
    for f, (P, r) in enumerate(ps):
        if P['letreiro'][0][2, 1] > 0: P['letreiro'] = (np.eye(3), O)
        if treme:
            k = treme(f)
            for i in range(5): R0, t0 = P['prat%d' % (i+1)]; P['prat%d' % (i+1)] = (R0, (t0[0]+.006*k*np.sin(f*(2.3+.4*i)+i), t0[1], t0[2]+.006*k*abs(np.sin(f*(2.9+.3*i)+2*i))))
    if laco: ps[-1] = ps[0]
    return ps
def anda(b, corre=False):
    n, v, ap = (24, 3.3, .44) if corre else (46, 1.05, .62); L = v*n/FPS*ap; ps = []; pe = []
    for f in range(n+1):
        t = (f % n)/n; w = 2*np.pi*t; s, c = np.sin(w), np.cos(w); y = [passada(t, L, ap, .20 if corre else .12, 14, -4), passada(t+.5, L, ap, .20 if corre else .12, 14, -4)]; pe.append([(.02, a, z, g) for a, z, g in y]); bate = np.exp(-(((2*t) % 1)/.12)**2)
        if corre: (ye, ze, _), (yd, zd, _) = passada(t+.55, L*.9, .44, .45), passada(t+.05, L*.9, .44, .45); P = pose(b, .56+.05*np.cos(2*w+.8), (24+3*np.sin(2*w), 5*s, 6*c), (0, .12), (22+3*np.sin(2*w+1), -5*s, -9*c), 64+8*np.sin(2*w), .46, (4, 0, 6*s), (8+5*np.sin(2*w), 10*s, 0), 14+9*np.sin(2*w), (.80, -1.15+ye, .56+ze), (-.80, -1.15+yd, .56+zd), 'chao', 'chao', (-10 if ze else 22, -10 if zd else 22), 6, pr=1.6*bate)
        else: P = pose(b, .66-.035*np.cos(2*w-.4), (4+1.5*np.sin(2*w), 6*s, 5*c), (.05*s, 0), (12+2*np.sin(2*w-.6), -4*s, -9*c), 58+3*np.sin(2*w), .34, (2, 0, 8*np.sin(w-.6)), (10+3*np.sin(2*w-1), 7*np.sin(w-1), 6*np.sin(w-.8)), 3, (1.08, -.18+.34*c, .92+.05*s*s), (-1.08, -.18-.34*c, .92+.05*s*s), 'chao', 'chao', (14+8*np.sin(w-.8), 14-8*np.sin(w-.8)), 3, pr=1.2*bate)
        ps.append((P, O))
    return pisa(b, ps[:-1]+[ps[0]], lambda f: pe[f % n])
def clipes(b):
    p = lambda **k: pose(b, **k); z4 = lambda f: ((0, 0, 0, 0),)*2; F0 = dict(raiz=(np.eye(3), O)); F0 = pose(b, sobe=0.); fr = pose(b, sobe=0., let=9)
    # parado: gondola. Uma vez por volta o letreiro sobe um dedo e tem gente olhando
    parado = faz(b, [(0, F0), (78, F0), (90, fr), (108, fr), (111, F0), (140, F0)], 140, True, z4)
    chE, chD = (1.02, -.34, .98), (-1.02, -.34, .98)
    S = lambda **k: p(**{**dict(tr=(10, 0, 0), let=60, est=.34, cab=(10, 0, 0), E_=chE, D_=chD), **k})
    # aviso: os produtos tremem, o letreiro abre, os bracos se soltam das laterais e ele levanta
    U1 = p(sobe=0., let=52, est=.03); U2 = p(sobe=.10, let=58, est=.12, cab=(8, 0, 0), E_=(1.40, -.20, 1.72), D_=(-1.40, -.20, 1.72), me='fora', md='fora', cu=(-16, -16), lq=9); U3 = S(sobe=.72, tr=(4, 0, 0), cab=(16, 0, 0), E_=(1.22, -.46, 1.36), D_=(-1.22, -.46, 1.36), me='fora', md='fora', cu=(-10, -10), lq=8); U4 = S(sobe=.70, tr=(14, 0, 0), cab=(18, 26, 0), boca=14, E_=(1.16, -.52, 1.26), D_=(-1.16, -.52, 1.26), me='fora', md='fora', cu=(26, 26), lq=6)
    ab = lambda f: (lambda k: ((.10*k, 0, .05*np.sin(np.pi*np.clip((f-34)/12, 0, 1)), 0), (.10*k, 0, .05*np.sin(np.pi*np.clip((f-42)/12, 0, 1)), 0)))(suave((f-34)/18))
    aviso = faz(b, [(0, F0), (16, F0), (22, U1), (32, U1), (42, U2), (60, U3), (68, U3), (71, U4), (84, U4)], 84, False, ab, lambda f: float(sm(3, 12, f)*sm(26, 18, f)*1.4+.5*sm(34, 40, f)*sm(66, 58, f)))
    # susto: a gondola despenca para a frente e para com o rosto na sua altura
    D1 = p(sobe=.0, let=0, inc=(-3, 0, 0)); D2 = p(sobe=.52, inc=(30, 0, 0), dx=(0, -.10), tr=(44, 0, 0), let=86, est=.62, pes=(-10, 0, 0), cab=(6, 0, 0), boca=34, E_=(.86, -1.30, 1.52), D_=(-.86, -1.30, 1.52), me='lado', md='lado', cu=(-18, -18), lq=9); D3 = p(sobe=.50, inc=(30, 0, 0), dx=(0, -.10), tr=(46, 0, 0), let=90, est=.72, pes=(-10, 0, 0), cab=(8, 48, 0), boca=44, E_=(.72, -1.40, 1.40), D_=(-.72, -1.40, 1.40), me='lado', md='lado', cu=(24, 24), lq=7)
    ps_ = lambda f: (trilho(f, [(0, (0, 0, 0, 0)), (7, (0, 0, 0, 0)), (12, (.12, -.34, 0, 0)), (60, (.12, -.34, 0, 0))]), trilho(f, [(0, (0, 0, 0, 0)), (7, (0, 0, 0, 0)), (12, (.12, .12, 0, 0)), (60, (.12, .12, 0, 0))])); susto = faz(b, [(0, F0), (4, D1), (8, D1), (12, D2), (19, D2), (22, D3), (38, D3)], 38, False, ps_, lambda f: float(2.2*sm(9, 12, f)*sm(26, 14, f)))
    # pegar: os dois bracos fecham como porta e guardam voce na prateleira
    G0 = S(); G1 = S(sobe=.74, inc=(-6, 0, 0), tr=(-4, 0, 0), E_=(1.72, -.50, 1.70), D_=(-1.72, -.50, 1.70), me='fora', md='fora', cu=(-20, -20), lq=10, cab=(20, 0, 0)); G2 = S(sobe=.46, inc=(20, 0, 0), tr=(30, 0, 0), E_=(.34, -1.50, .74), D_=(-.34, -1.50, .74), me='lado', md='lado', cu=(4, 4), lq=8, est=.44, cab=(28, 0, 0), boca=14); G3 = S(sobe=.46, inc=(20, 0, 0), tr=(30, 0, 0), E_=(.20, -1.46, .72), D_=(-.20, -1.46, .72), me='lado', md='lado', cu=(44, 44), lq=4, est=.44, cab=(30, 0, 0), boca=10); G4 = S(sobe=.62, inc=(0, 0, 0), tr=(4, 0, 0), E_=(.24, -.66, 1.52), D_=(-.24, -.66, 1.52), me='lado', md='lado', cu=(48, 48), lq=4, est=.40, cab=(44, 12, 0), boca=22, polo=(1, .5, -.3)); G5 = dict(G4)
    pegar = faz(b, [(0, G0), (8, G1), (14, G1), (19, G2), (22, G2), (25, G3), (31, G3), (44, G4), (56, G5)], 56, False, lambda f: ((.10, 0, 0, 0),)*2, lambda f: float(1.6*sm(18, 20, f)*sm(32, 22, f)+1.8*sm(42, 44, f)*sm(54, 46, f)))
    # procurar: agacha, afasta coisa com uma mao, enfia o rosto no vao
    C1 = S(sobe=.40, inc=(16, 0, 10), tr=(26, 0, 12), est=.50, cab=(24, 0, 42), E_=(1.10, -1.00, .84), D_=(-.94, -.40, .90), me='frente', md='chao', cu=(4, 18), lq=7); C2 = S(sobe=.40, inc=(16, 0, 10), tr=(26, 0, 12), est=.56, cab=(20, 34, 52), E_=(1.52, -.72, .92), D_=(-.94, -.40, .90), me='frente', md='chao', cu=(30, 18), lq=5, boca=8); C3 = S(sobe=.68, tr=(8, 0, 0), est=.30, cab=(4, 0, -8)); C4 = S(sobe=.40, inc=(16, 0, -10), tr=(26, 0, -14), est=.52, cab=(26, 0, -44), D_=(-1.10, -1.00, .84), E_=(.94, -.40, .90), md='frente', me='chao', cu=(18, 4), lq=7); C5 = S(sobe=.40, inc=(16, 0, -10), tr=(26, 0, -14), est=.60, cab=(18, -36, -58), D_=(-1.50, -.74, .92), E_=(.94, -.40, .90), md='frente', me='chao', cu=(18, 30), lq=5, boca=8)
    procurar = faz(b, [(0, C1), (12, C1), (24, C2), (42, C2), (58, C3), (66, C3), (82, C4), (90, C4), (94, C5), (116, C5), (134, C1), (140, C1)], 140, True, lambda f: ((.12, -.08, 0, 0), (.12, .08, 0, 0)))
    return [('Parado', parado), ('Andar', anda(b)), ('Correr', anda(b, True)), ('Aviso', aviso), ('Susto', susto), ('Pegar', pegar), ('Procurar', procurar)]
if __name__ == '__main__': b = modelo(float(sys.argv[2])); fecha(b, clipes(b), sys.argv[1])
