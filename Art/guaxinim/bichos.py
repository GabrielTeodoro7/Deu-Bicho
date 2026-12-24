"""A equipe: Bandit, Chonky, Sneaky e Sparky, um esqueleto so (os 54 clipes servem nos quatro), rosto articulado.
python3 bichos.py Bandit|Chonky|Sneaky|Sparky saida.glb [qualidade] [fracao_do_pelo]      grava tambem saida.pelo (Groom). Bandit com clipes: guaxinim_vivo.py e atuacao.py
python3 bichos.py prova saida.jpg Sneaky.glb amostras [paineis 01234]      ao lado da prancha
Olho no centro dos ossos olhoE/D; palpE/D em X positivo fecha (FECHA graus); a cabeca e o que mora nela crescem com GV.cresce."""
import sys
import guaxinim as G, guaxinim_vivo as GV, escultura as E
from guaxinim import *
from esqueleto import matrizes, posar
S_ = srgb; EX, EY, EZ = G.EYE; J = {}
# ---------------------------------------------------------------- jeito de cada um (metros; z do olho = .838)
# re raio do globo; ab meia abertura; cz centro da abertura; lid (altura, inclinacao, curva) da palpebra em repouso; iris (raio, cor, borda); nar (y, z, tamanho); boca (meia largura, z do meio, z do canto)
BICHOS = dict(
    Bandit=dict(re=.0430, ab=(.0365, .0262), cz=-.0030, lid=(.0185, .22, 5.), iris=(.0205, 'e8501a', '3a0f08'), nar=(-.226, .797, .90), boca=(.072, .756, .777), boch=(.088, .082, .070), foc=(.056, .040), ore=(.125, .915, .045, .095, 16, 2., .6),
        CI='75655a', CC='453b36', BR='ecd3b6', PR='241d1c', masc=1., centro=.9, sob=[(.024, .873), (.055, .888), (.092, .902), (.120, .893)], sob_cor='f0dcc2', sob_r=.0085, bar=.55, tronco=0., manga=1., tr=1.08, aneis=4.3),
    Chonky=dict(re=.0430, ab=(.0370, .0262), cz=-.0030, lid=(.0170, -.06, 8.), iris=(.0215, 'c8441c', '2e0d06'), nar=(-.222, .800, 1.16), boca=(.084, .752, .772), boch=(.102, .096, .078), foc=(.066, .044), ore=(.145, .905, .038, .065, 28, 2., .5),
        CI='8f6248', CC='5a3a28', BR='edd2ae', PR='2a1c17', masc=1., centro=.9, sob=[(.030, .893), (.062, .904), (.098, .897), (.122, .880)], sob_cor='edd6b4', sob_r=.0085, bar=1., tronco=.30, manga=1.12, tr=1.2, aneis=3.6, lingua=True),
    Sneaky=dict(re=.0465, ab=(.0410, .0340), cz=.0025, lid=(.0190, .10, 6.), iris=(.0205, 'e2430c', '4a1206'), nar=(-.234, .787, .80), boca=(.060, .753, .772), boch=(.112, .086, .066), foc=(.047, .036), ore=(.112, .915, .056, .142, 13, 1.75, .66), vira=30,
        CI='86695a', CC='453d42', BR='eccbab', PR='4b3a36', masc=1., desce=.55, centro=1., sob=[(.028, .902), (.056, .916), (.088, .917), (.112, .904)], sob_cor='2c2526', sob_r=.0042, bar=.30, tronco=0., manga=.90, tr=1.18, aneis=4.4, topete=.026, pano='55743a', oculos=True, claro='c09c80'),
    Sparky=dict(re=.0510, ab=(.0410, .0385), cz=.0, lid=(.0330, -.06, 9.), iris=(.0265, 'f08a1c', '7a2a9c'), nar=(-.208, .794, .82), boca=(.058, .756, .776), boch=(.086, .080, .070), foc=(.052, .038), ore=(.122, .915, .046, .100, 22, 2., .6),
        CI='a08468', CC='6b5444', BR='f0d9ba', PR='2c211d', masc=1., centro=.8, sob=[(.022, .929), (.050, .921), (.082, .902), (.108, .880)], sob_cor='241a16', sob_r=.0052, bar=.75, tronco=-.10, manga=.95, tr=1.1, aneis=4.3, topete=.022, cilios=True))
# ---------------------------------------------------------------- cabeca
def zm(x): c, a, b = J['boca']; return a+(b-a)*np.minimum(np.abs(x)/c, 1.25)**1.9                       # linha da boca: sorriso leve
def concha(p): x, z, w, h, g, k, e = J['ore']; q = (mir(p)-A(x, .014, z))@rot('y', g)@rot('z', J.get('vira', 0)); t = np.clip(q[..., 2]/h, 0, 1); return np.abs(q[..., 0])-w*(1-t**k)**e, q[..., 1]+9.*q[..., 0]**2-.012*t, q[..., 2]
def orelha(p): b, y, v = concha(p); return smax(smax(b*.85, np.abs(y)-.0072, .008), -.045-v, .01)
def dentro_(p): b, y, v = concha(p); return (y < .0)&(b < -.007)&(v > -.01)
def abertura(o): (a, b), z = J['ab'], J['cz']; return np.sqrt((o[..., 0]/a)**2+((o[..., 2]-z)/b)**2)       # 1 na borda das palpebras
def cranio(p):                                     # sem furo de boca nem de olho
    q = mir(p); yn, zn, _ = J['nar']; bx, br, bz = J['boch']; fw, fh = J['foc']; o = A(*G.EYE); m = zm(0)
    d = ell(p, (0, .022, .852), (.147, .135, .120)); d = smin(d, ell(q, (bx, .000, .785), (br, .088, bz), rot('y', 14)), .06); d = smin(d, ell(p, (0, -.030, .752), (.098, .092, .052)), .05)
    d = smin(d, ell(q, o+A(.002, .016, .000), (.060, .050, .054)), .035)
    d = smin(d, ell(p, (0, yn+.080, zn-.024), (fw, .080, fh)), .045); d = smin(d, cone(p, (0, -.082, .846), (0, yn+.024, zn+.000), .046, .021), .045)
    d = smin(d, ell(q, (.024, yn+.044, zn-.024), (.032, .040, .026)), .022); d = smin(d, ell(p, (0, yn+.068, m-.021), (.044, .050, .024)), .028)
    d = smin(d, cone(p, (0, .03, .76), (0, .02, .62), .088, .098), .05); d = smin(d, orelha(p), .022)
    return smin(d, smax(sph(q, G.EYE, J['re']+.0078), q[..., 1]+.06, .02), .016)
def mandibula(p):                                  # 1 na divisa com o rosto, menor dentro do queixo
    c = J['boca'][0]; y0, y1 = J['yc']-.045, J['yc']+.045; return ((np.abs(p[..., 0])/c)**4+(np.maximum(p[..., 1]-y0, 0)/(y1-y0))**4)**.25
def cavidade_(p, d): x = p[..., 0]; return smax(d+.0078, np.abs(p[..., 2]-zm(x)+.002)-.017*np.sqrt(np.clip(1-(x/J['boca'][0]/.93)**2, 0, 1)), .003)
def rosto(baixo):
    def f(p):
        q = mir(p); d = d0 = cranio(p); o = q-A(*G.EYE); d = smax(d, -smax(sph(q, G.EYE, J['re']+.0034), o[..., 1]-.02, .002), .0015); d = smax(d, -smax((abertura(o)-1)*J['ab'][1], o[..., 1]+.012, .002), .0025)
        j = np.maximum((mandibula(p)-(1 if baixo else .93))*.055, p[..., 2]-zm(p[..., 0])); return np.maximum(np.maximum(d, j if baixo else -j), -cavidade_(p, d0))
    return f
def malha(f, lo, hi, vox, fino=()):                # malha em grade desigual: fino = [(eixo, de, ate, voxel)]
    eixo = []
    for k in range(3):
        x = [lo[k]]; 
        while x[-1] < hi[k]: x.append(x[-1]+min([vox]+[v for e, a, b, v in fino if e == k and a-vox <= x[-1] <= b]))
        eixo.append(np.array(x, np.float32))
    X, Y, Z = eixo; g = np.empty((len(X), len(Y), len(Z)), np.float32); y, z = np.meshgrid(Y, Z, indexing='ij')
    for i in range(0, len(X), 8): s = X[i:i+8]; p = np.empty((len(s),)+y.shape+(3,), np.float32); p[..., 0] = s[:, None, None]; p[..., 1] = y; p[..., 2] = z; g[i:i+8] = f(p)
    V, F, _, _ = marching_cubes(g, 0, allow_degenerate=False); return np.stack([np.interp(V[:, k], np.arange(len(eixo[k])), eixo[k]) for k in range(3)], 1).astype(np.float32), F.astype(np.int32)
def enxuga(V, F, n):
    import fast_simplification as fs
    return (V, F) if len(F) <= n else tuple(a.astype(t) for a, t in zip(fs.simplify(V.astype(np.float32), F, target_count=int(n)), (np.float32, np.int32)))
def corta(V, F, fora):                             # joga fora o que ninguem ve
    F = F[~fora(V)[F].all(1)]; u, i = np.unique(F, return_inverse=True); return V[u], i.reshape(-1, 3).astype(np.int32)
# ---------------------------------------------------------------- cor do pelo do rosto
def fita(x, z, pts, r0, r1, m):                    # 1 perto de uma linha no plano da cara
    d = np.full(np.shape(x), 9., np.float32); n = len(pts)-1
    for i in range(n): a, b = np.float32(pts[i]), np.float32(pts[i+1]); e = b-a; h = np.clip(((x-a[0])*e[0]+(z-a[1])*e[1])/(e@e), 0, 1); d = np.minimum(d, np.hypot(x-a[0]-h*e[0], z-a[1]-h*e[1])-(r0+(r1-r0)*(i+h)/n))
    return sm(m, -m, d)
def cor_rosto(p):
    CI, CC, BR, PR = (S_(J[k]) for k in ('CI', 'CC', 'BR', 'PR')); q = mir(p); x, y, z = np.moveaxis(q, -1, 0); wob = noise(p, 26)*.004+noise(p, 60)*.002; x = x+wob; z = z+wob; fr = sm(.045, -.02, y); yn, zn, _ = J['nar']
    c = mix(CI, CC, .35+.25*noise(p, 11)); c = mix(c, CC, J['centro']*sm(.055, .012, x)*sm(.865, .90, z)*sm(.10, .0, y)); c = mix(c, CC, .9*J['centro']*np.maximum(sm(.885, .93, z), sm(.03, .09, y)*sm(.80, .86, z)))
    c = mix(c, mix(CI, BR, .10), fr*sm(.030, .012, x)*sm(.90, .86, z)*.8)                                                          # ponte do nariz
    face = fr*sm(.812, .785, z-.35*np.maximum(x-.09, 0)); c = mix(c, BR, face); c = mix(c, BR, sm(yn+.115, yn+.075, y)*sm(zn+.022, zn+.002, z+(x*.10)))   # bochecha, focinho e queixo
    c = mix(c, CI, .55*sm(.03, .09, y)*face); c = mix(c, mix(CI, BR, .35), sm(.725, .69, z)*.7)
    m = fita(x, z, [(EX-.012, EZ+.002), (EX+.010, EZ-.002)], J['re']+.006, J['re']+.008, .010); m = np.maximum(m, fita(x, z, [(EX+.006, EZ-.010), (.125, .808), (.170, .782)], .036, .020, .011)*fr*J.get('desce', 1)); c = mix(c, PR, m*J['masc']*sm(.03, -.02, y))
    c = mix(c, PR*.9, sm(1.35, 1.04, abertura(q-A(*G.EYE)))*(y < -.05)*(.85 if J['masc'] < .6 else 1))
    b = fita(x, z, [(.020, J['sob'][0][1]+.004), (EX, EZ+J['ab'][1]+.036), (.125, .886), (.158, .845)], .010, .017, .007)*sm(.05, .0, y); c = mix(c, BR, b)
    b, yy, v = concha(p); e = sm(.012, .004, orelha(p))*sm(.0, .02, v); fr = sm(.003, -.003, yy); fora = mix(CC*.95, CI, sm(-.012, .0, b)); den = mix(S_('a5674c')*(.62+.45*sm(.0, .09, v))[..., None], mix(CI, BR, .55), sm(-.016, -.004, b)); den = mix(den, BR*.8, .5*sm(.035, .0, v)); return mix(c, mix(fora, den, fr), e)
# ---------------------------------------------------------------- pelo: fio de verdade, para o Groom da Unreal
val = lambda q, P: q(P) if callable(q) else np.full(len(P), q, np.float32)
def fios(rng, V, F, N, n, dens, L, flow, cor, lift, clump, pele_, pts=6, solta=.07, tufo=40, raio_=1., cai=.10, sub=.55):
    """curvas (pts, n, 3) com raiz .5 mm dentro da pele. sub: fracao de subpelo, curto e macio; o resto e fio externo, comprido e em mechas finas"""
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; ar = ln(np.cross(b-a, c-a))*np.clip(dens((a+b+c)/3), 0, None); i = rng.choice(len(F), n, p=ar/ar.sum()); u = np.sqrt(rng.random(n))[:, None]; w = rng.random(n)[:, None]; k = [1-u, u*(1-w), u*w]
    P = (k[0]*a[i]+k[1]*b[i]+k[2]*c[i]).astype(np.float32); M = un(sum(k[j]*N[F[i, j]] for j in range(3))).astype(np.float32); ext = rng.random(n) > sub; l = val(L, P)*np.where(ext, rng.uniform(.75, 1.15, n), rng.uniform(.40, .70, n)); ok = l > 6e-4; P, M, l, ext = P[ok], M[ok], l[ok], ext[ok]; n = len(P)
    f = lambda q: val(q, P)[:, None]
    T = flow(P, M)+np.stack([noise(P+o, 28) for o in (0, 3, 7)], 1)*solta*1.6+rng.normal(size=(n, 3))*solta; T = un(T-(T*M).sum(-1, keepdims=True)*M); lf = f(lift)*rng.uniform(.7, 1.25, (n, 1))*np.where(ext, 1, 1.25)[:, None]; D = un(T+M*lf); q = np.linspace(0, 1, pts)[:, None, None]
    cc = P[rng.choice(n, max(8, n//tufo), replace=False)]; ds, ci = cKDTree(cc).query(P); of = (cc[ci]-P)*np.minimum(1, .8*l/(ds+1e-6))[:, None]; X = P-M*.0005+l[:, None]*(D*q-(M*lf*.45+A(0, 0, cai))*q*q)+of*f(clump)*np.where(ext, 1, .35)[:, None]*q**1.4+rng.normal(size=(n, 3))*(l*.05)[:, None]*q*q
    X = X.astype(np.float32); piso = .0004+.0012*q[1:, :, 0]
    if pele_: 
        for _ in range(2): d = pele_(X[1:].reshape(-1, 3)).reshape(pts-1, n); X[1:] += M*np.maximum(piso-d, 0)[..., None]
    C = cor(P)*(1+.10*noise(P, 40)+rng.normal(size=n)*.10)[:, None]; R = (np.float32(rng.uniform(.000095, .000125, n))*raio_)*np.maximum(1-q[:, :, 0]**1.7, .06); return dict(X=X, R=R, C0=C*.82, C1=np.clip(C*np.where(ext, 1.30, 1.05)[:, None]+.012, 0, 1), P=P)
def poda(f, proibido):                             # fio que entra em olho, oculos, roupa ou nariz encurta; se ainda entra, sai
    X, n = f['X'], f['X'].shape[1]; m = len(X); q = np.linspace(0, 1, m); vivo = np.ones(n, bool); alvo = np.arange(n); Y = X.copy()
    for k in (1, .7, .45, .25, 0):
        ruim = (proibido(Y[1:, alvo].reshape(-1, 3)) < .0006).reshape(m-1, -1).any(0); alvo = alvo[ruim]
        if not len(alvo): break
        if k == 0: vivo[alvo] = False; break
        t = q*k*(m-1); a = np.minimum(t.astype(int), m-2); w = np.float32(t-a)[:, None, None]; Y[:, alvo] = X[a][:, alvo]*(1-w)+X[a+1][:, alvo]*w
    return dict({k: v[:, vivo] if k in 'XR' else v[vivo] for k, v in f.items()}, X=Y[:, vivo])
CLAREIA = A(.47, .45, .42)                          # fio entregue a 45% da cor que se quer ver, um pouco mais quente
def grava_pelo(arq, L):                            # centimetros, espaco da malha na Unreal: (x, -y, z)
    n = [f['X'].shape[1] for f in L]; pt = np.concatenate([np.full(k, len(f['X']), '<i4') for k, f in zip(n, L)]); K = lambda f: np.concatenate([f['X']*A(100, -100, 100), f['R'][..., None]*100], 2).transpose(1, 0, 2).reshape(-1, 4)
    with open(arq, 'wb') as o: o.write(b'PELO1\0\0\0'); np.array([len(pt), pt.sum()], '<i4').tofile(o); pt.tofile(o); np.concatenate([K(f) for f in L]).astype('<f4').tofile(o); np.concatenate([np.c_[f['C0']*CLAREIA, f['C1']*CLAREIA] for f in L]).astype('<f4').tofile(o)
    print(arq, 'fios', len(pt), 'pontos', pt.sum())
def le_pelo(arq):
    b = open(arq, 'rb').read(); assert b[:8] == b'PELO1\0\0\0'; n, m = np.frombuffer(b, '<i4', 2, 8); pt = np.frombuffer(b, '<i4', n, 16); K = np.frombuffer(b, '<f4', 4*m, 16+4*n).reshape(-1, 4); C = np.frombuffer(b, '<f4', 6*n, 16+4*n+16*m).reshape(-1, 6); assert len(b) == 16+4*n+16*m+24*n and pt.sum() == m and np.isfinite(K).all(); return pt, K, C
# ---------------------------------------------------------------- roupa
SH, SX = A(.112, .016, .580), un(A(.092, -.007, -.125)); LS = .160
def oculos_():
    """armacao redonda: aros, ponte, hastes"""
    cx, cz, R = .0685, .842, .0520; t = np.linspace(0, 2*np.pi, 25)[:-1]; ys = frente(cranio, cx+R*np.cos(t), cz+R*np.sin(t)); yl = -(J['re']+.0110)+EY-.004; J['yl'] = yl; o = []; T = np.linspace(0, 2*np.pi, 73)[:-1]; y = lambda x: yl+.10*np.maximum(x-.02, 0)
    for r0, prof, k in ((.0066, .0080, 1.),):
        f = np.linspace(0, 2*np.pi, 13)[:-1]; P = np.stack([np.stack([cx+(R+r0*np.cos(a))*np.cos(T), y(cx+R*np.cos(T))+prof*np.sin(a), cz+(R+r0*np.cos(a))*np.sin(T)], 1) for a in f]); V, F = grade(np.concatenate([P, P[:1]])); o.append((V, F))
    e = cx+R; h = A(.158, -.118, .853); o.append(tube([(e-.002, y(e), cz+.008), (.140, y(e)+.008, .851), tuple(h)], [.0052, .0058, .0060], 10)); o.append(box_mesh(tuple(h), (.0065, .0085, .0068))); o.append(tube([tuple(h), (.161, -.06, .855), (.158, .0, .857), (.150, .045, .848)], [.0048, .0046, .0044, .0030], 10))
    V, F = join([(v*A(s, 1, 1), f if s > 0 else f[:, ::-1]) for v, f in o for s in (1, -1)]+[tube([(-.019, y(.019), cz+.006), (-.010, yl-.002, cz+.013), (.010, yl-.002, cz+.013), (.019, y(.019), cz+.006)], .0046, 10)]); return V, F
def mochilinha(p):                                 # bolsa de couro com aba e uma fivela
    d = box(p, (0, .180, .490), (.078, .046, .092), .034); aba_ = smax(box(p, (0, .183, .512), (.084, .053, .078), .040), -(p[..., 2]-.452-.9*np.minimum(np.abs(p[..., 0])-.045, 0)**2*0-.010*np.cos(p[..., 0]*28)), .004); d = np.minimum(d, aba_)
    d = smin(d, box(p, (0, .237, .478), (.011, .006, .058), .003), .002); return np.minimum(d, box(p, (0, .237, .400), (.050, .006, .004), .003))
def miolo(q): r = J['manga']; t = (q-SH)@SX; return smax(cone(q, SH-SX*.01, SH+SX*(LS+.03), .060*r, .062*r), t-LS+.012, .002)
def torso(p):
    q = mir(p); d = cone(p, (0, .020, .565), (0, .012, .395), .098, .150); d = smin(d, ell(p, (0, -.020, .395), (.152, .150, .085)), .05); return smin(d, ell(q, (.072, .018, .580), (.066, .076, .050)), .04)
def tronco_(p):
    d = torso(p); x, y, z = np.moveaxis(p, -1, 0); d = d-.0018*noise(p*A(1, 1, .6), 9)*sm(.33, .38, z)-.0025*np.sin(z*120+np.abs(x)*30+noise(p, 6)*2)*sm(.395, .345, z)*sm(.315, .335, z); ax = np.abs(x); fr = y < 0
    b = np.maximum(ax-.098+.40*np.maximum(z-.375, 0), np.abs(z-.383)-.047); d = d-(.0055*sm(.003, -.003, b)-.0035*np.exp(-(b/.0028)**2))*fr; d = d+(0 if J.get('nome') == 'Chonky' else .004)*np.exp(-(x/.004)**2)*fr
    return smax(smax(d, .315-z, .008), -ell(p, (0, -.014, .69), (.082, .092, .085)), .010)
def bolso(p): x, z = np.abs(p[..., 0]), p[..., 2]; return np.maximum(x-.098+.40*np.maximum(z-.375, 0), np.abs(z-.383)-.047)
def manga(q):
    r = J['manga']; t = (q-SH)@SX; d = cone(q, SH-SX*.01, SH+SX*(LS+.03), .060*r, .062*r); d = d-.0022*np.sin(t*130+noise(q, 7)*1.6)*sm(.02, .10, t); d = smax(d, t-LS, .006); return smax(d, -cone(q, SH+SX*(LS-.02), SH+SX*.3, .046*r, .046*r), .004)
CAPUZ = [(0, -.112, .592), (.050, -.088, .628), (.090, -.030, .655), (.094, .045, .668), (.060, .110, .662), (0, .132, .655)]
def capuz(p):
    q = mir(p); d = path(q, CAPUZ, [.016, .023, .029, .033, .037, .040], .012); d = smin(d, ell(p, (0, .118, .612), (.098, .048, .062)), .03); d = d+.0045*np.exp(-((np.abs(q[..., 0])-.0)/.004)**2)*(p[..., 1] > .05)
    return smax(d-.0015*noise(p, 11), -ell(p, (0, .0, .715), (.080, .085, .075)), .010)
def raio(f, th, z, o=(0, .012)):                   # ate onde a superficie vai na direcao th, na altura z
    r = np.linspace(0, .32, 700, dtype=np.float32); th, z = np.broadcast_arrays(np.atleast_1d(np.float32(th)), np.float32(z)); p = np.stack([o[0]+np.cos(th)[:, None]*r, o[1]+np.sin(th)[:, None]*r, np.repeat(z[:, None], len(r), 1)], -1).astype(np.float32); d = f(p) < 0; return r[len(r)-1-np.argmax(d[:, ::-1], 1)]
def grade(P, fecha=True):                          # P (linhas, colunas, 3) -> triangulos
    n, m = P.shape[:2]; i, j = np.meshgrid(np.arange(n-1), np.arange(m if fecha else m-1), indexing='ij'); k = (j+1) % m; a, b, c, d = i*m+j, i*m+k, (i+1)*m+k, (i+1)*m+j; return P.reshape(-1, 3).astype(np.float32), np.r_[np.stack([a, b, c], -1).reshape(-1, 3), np.stack([a, c, d], -1).reshape(-1, 3)].astype(np.int32)
def canelado(base, sobe_, fora, larg, gordo, nerv, prof=.0021):   # faixa de punho: base (m,3), eixo, direcao para fora por coluna
    m = len(base); s = np.linspace(0, 1, 9); e = np.r_[-.006, gordo*(.45+.55*np.sin(np.pi*np.clip(s[1:-1], .08, .92))), -.006]; c = np.cos(np.arange(m)*2*np.pi*nerv/m); P = np.stack([base+sobe_*larg*(a-.5)+fora*(g+prof*c*(g > 0))[:, None] for a, g in zip(s, e)]); V, F = grade(P); return V, F, np.tile(.80+.20*c, len(s))
def lona(pts, nor, larg, esp):                     # alca: fita grossa ao longo de um caminho
    from scipy.interpolate import CubicSpline
    t = np.linspace(0, len(pts)-1, 60); P, M = CubicSpline(range(len(pts)), pts)(t), un(CubicSpline(range(len(pts)), nor)(t)); T = un(np.gradient(P, axis=0)); S = un(np.cross(T, M)); a = [(-1, 0), (-1, .7), (-.82, 1), (-.7, .85), (.7, .85), (.82, 1), (1, .7), (1, 0)]; V, F = grade(np.stack([P+S*larg*u+M*esp*v for u, v in a], 1)); return V, F, np.tile([.8, 1.1, 1.35, .9, .9, 1.35, 1.1, .8], 60)
BC, BA = (0, .022, .858), (.151, .148, .160)
def bone_b(p):
    d = np.abs(ell(p, BC, BA))-.0036; aba_ = p[..., 2]-(.914-(p[..., 1]-.02)*.27); d = smax(d, -aba_, .003); d = smax(d, -ell(p, (0, -.13, .936), (.056, .09, .046)), .003); d = np.minimum(d, ell(p, (0, .022, 1.0205), (.011, .011, .006)))
    st = smax(np.abs(ell(p, BC, tuple(k+.0028 for k in BA)))-.003, np.abs(aba_-.008)-.008, .002); d = np.minimum(d, smax(st, -ell(p, (0, -.13, .936), (.056, .09, .046)), .003))
    q = p-A(0, .146, .885); q = q@rot('x', -34); br = smax(ln(q[..., :2]*A(1, .90))-.120, np.abs(q[..., 2]+4.6*q[..., 0]**2)-.0045, .003); return smin(d, smax(br, -q[..., 1], .004), .006)
# ---------------------------------------------------------------- montagem
def tronco(gordo):                                 # barriga ou magreza em volta da coluna; os bracos acompanham de lado
    def f(V):
        V = V.copy(); x, y, z = V.T; b = sm(.16, .33, z)*sm(.66, .50, z); c = sm(.70, .60, z)*sm(.10, .2, z); V[:, 0] += np.sign(x)*np.minimum(np.abs(x), .15)*gordo*b*c; V[:, 1] += np.clip(y-.02, -.17, .17)*gordo*1.15*b*c; return V
    return f
def frente(f, x, z, y0=-.33, y1=.05): y = np.linspace(y0, y1, 900, dtype=np.float32); x, z = np.broadcast_arrays(np.atleast_1d(np.float32(x)), np.float32(z)); p = np.stack([np.repeat(x[:, None], 900, 1), np.broadcast_to(y, (len(x), 900)), np.repeat(z[:, None], 900, 1)], -1); d = f(p) < 0; return np.where(d.any(1), y[np.argmax(d, 1)], 9.)
def cria(nome, q=1.5, frac=1.):
    J.clear(); J.update(BICHOS[nome], nome=nome); G.TR = [r*J['tr'] for r in (.036, .066, .090, .100, .090, .040)]; G._TC = None; rng = np.random.default_rng(1); B0 = GV.ossos_(); ix = {n: i for i, n in enumerate(B0)}; q /= 1.5; c, W, T, FI = Cena(), [], [], []
    J['yc'] = 0.; J['yc'] = float(frente(cranio, J['boca'][0]*.97, zm(J['boca'][0]*.97))[0]); CI, CC, BR, PR = (S_(J[k]) for k in ('CI', 'CC', 'BR', 'PR'))
    def so(n, k): w = np.zeros((n, len(ix)), np.float32); w[:, ix[k]] = 1; return w
    def poe(n, V, F, cor, mat, w, N=None, onde='corpo'): c.add(n, V, F, cor, mat, N); W.append(so(len(V), w) if isinstance(w, str) else w); T.append(onde)
    def lados(V, F): return [(s, n, V*A(s, 1, 1), F if s > 0 else F[:, ::-1]) for s, n in ((1, 'E'), (-1, 'D'))]
    def pelo(f, onde): FI.append((f, onde))
    pr = lambda V, baixo=False: GV.rosto_(V, B0, J, orelha, mandibula(V) if baixo else None)
    # cabeca e mandibula: duas pecas que se encostam na linha do sorriso
    b, za, zb = J['boca']; fino = [(2, za-.006, zb+.006,   .0016), (2, EZ-.05, EZ+.05, .0034)]; pele_ = []
    for n, bx, lo, hi in (('Cabeca', False, (-.25, -.27, .585), (.25, .175, 1.10)), ('Mandibula', True, (-.11, -.27, .655), (.11, -.0, zb+.02))):
        V, F = malha(rosto(bx), lo, hi, .0042*q if not bx else .0036*q, fino); V, F = enxuga(*corta(V, F, lambda V: (V[:, 2] < .60)|(cranio(V) < -.03)&(V[:, 1] > -.03)), 14000 if bx else 80000); fund = cranio(V) < -.0022
        N = grad(rosto(bx), V, 1.2e-3); C = cor_rosto(V)*.92; o = mir(V)-A(*G.EYE); olho = fund&(ln(o) < J['re']+.012); C[fund&(mandibula(V) < .90)&(V[:, 2] > zm(V[:, 0])-.024)] = S_('4a1a1e'); C[olho] = S_('0d0909')
        C = mix(C, S_('120b0a'), sm(1.07, 1.01, abertura(o))*(o[:, 1] < -.01)); lab = np.abs(V[:, 2]-zm(V[:, 0])) < .0013; C = np.where((lab&~fund&(np.abs(V[:, 0]) < b*.99)&(V[:, 1] < J['yc']+.012))[:, None], S_('2a1512'), C); w = pr(V, bx); poe(n, V, F, C, 'pele', w, N, 'cabeca'); pele_.append((V, F, N, bx))
    def sem(p):
        o = mir(p)-A(*G.EYE); f = (cranio(p) < -.0015)|((abertura(o) < 1.08)&(o[:, 1] < 0))|((np.abs(p[:, 2]-zm(p[:, 0])) < .0030)&(np.abs(p[:, 0]) < b)&(p[:, 1] < J['yc']+.01))|(ln((p-A(0, J['nar'][0]-.002, J['nar'][1]))/A(.027, .024, .022)/J['nar'][2]) < 1)|(p[:, 2] < .612)
        return f|((nome in ('Bandit', 'Chonky'))&(ell(p, (0, .024, .858), G.CR) < .02)&(p[:, 2]-(.914-(p[:, 1]-.02)*.27) > .002)&((ell(p, (0, -.13, .940), (.056, .09, .046)) > .004)|(nome == 'Chonky'))&(orelha(p) > .004))
    def Lr(p):                                      # metros antes de crescer: focinho 2 mm, testa 5, bochecha ate 26, topete
        x, y, z = mir(p).T; yn = J['nar'][0]; l = .0020+.0035*sm(yn+.05, -.055, y)+.0110*sm(-.02, .07, y); r = sm(.070, .150, x)*sm(.880, .82, z)*sm(.70, .735, z); l = l+.0270*r+.012*sm(.755, .715, z)*sm(-.13, -.05, y); D = abertura(mir(p)-A(*G.EYE)); l = l*np.where(y < 0, .40+.60*sm(1.1, 1.9, D), 1)
        b, yy, v = concha(p); e = sm(.012, .004, orelha(p))*sm(.0, .02, v); l = mix(l[:, None], np.where(yy < 0, .0040+.0060*sm(-.018, -.004, b)+.010*sm(.05, .01, v), .0050)[:, None], e)[:, 0]; return (l+J.get('topete', 0)*sm(.050, .010, x)*sm(.925, .955, z)*sm(.09, .04, y))*~sem(p)
    def Fr(p, n):
        x = np.abs(p[:, 0]); s = np.sign(p[:, 0]); d = p-A(0, J['nar'][0]-.03, J['nar'][1]+.01); f = un(d*A(1.2, 1, .75)); lat = sm(.06, .13, x)*sm(.90, .85, p[:, 2]); f = f+np.stack([s*1.2, .25+0*x, -.75+0*x], 1)*lat[:, None]; baixo = sm(.765, .74, p[:, 2])*sm(-.17, -.11, p[:, 1]); f = f+A(0, .3, -1.2)*baixo[:, None]
        b, yy, v = concha(p); e = (sm(.012, .004, orelha(p))*sm(.0, .02, v))[:, None]; tp = (sm(.05, .02, x)*sm(.93, .955, p[:, 2]))[:, None]*bool(J.get('topete')); f = f*(1-tp)+A(0, -.25, 1.2)*tp; return f*(1-e)+e*np.stack([s*np.where(yy < 0, -.25+1.2*sm(-.02, 0, b), .3), 0*x, 0*x+1], 1)
    ruf = lambda p: sm(.075, .150, np.abs(p[:, 0]))*sm(.880, .82, p[:, 2])*(orelha(p) > .01); tufo_ = lambda p: sm(.040, .015, np.abs(p[:, 0]))*sm(.930, .955, p[:, 2])*sm(.07, .03, p[:, 1])*bool(J.get('topete')); dens = lambda p: (.75+.7*sm(.04, -.04, p[:, 1])+.5*ruf(p))*~sem(p)
    if J.get('oculos'):
        V, F = oculos_(); poe('Oculos', V, F, S_('17130f'), 'plastico', 'oculos', None, 'cabeca')
    def longe(p):                                  # olho, nariz e armacao, no espaco da cabeca antes de crescer
        q = mir(p); o = q-A(*G.EYE); d = np.where(o[:, 1] < -.01, (abertura(o)-1.02)*.03, 1); d = np.minimum(d, (ln((p-A(0, J['nar'][0], J['nar'][1]))/A(.0275, .024, .0225)/J['nar'][2])-1)*.02)
        if J.get('oculos'): a, b_ = np.hypot(q[:, 0]-.0685, q[:, 2]-.842)-.052, q[:, 1]-J['yl']-.10*np.maximum(q[:, 0]-.02, 0); d = np.minimum(d, np.minimum(np.hypot(a, b_)-.0085, cone(q, (.158, -.118, .853), (.156, .02, .857), .0055, .005)))
        return d
    pano_ = lambda p: np.minimum(np.minimum(tronco_(p), capuz(p)), np.minimum(cone(mir(p), SH-SX*.01, SH+SX*(LS+.012), .060*J['manga'], .071*J['manga']), np.maximum(torso(p)-.011, np.abs(p[:, 2]-.321)-.024)))
    for (V, F, N, bx), n in zip(pele_, (int(88000*frac), int(13000*frac))): pelo(poda(fios(rng, V, F, N, n, dens, Lr, Fr, cor_rosto, lambda p: .16+.34*ruf(p)+1.3*tufo_(p), lambda p: .20+.45*ruf(p)+.35*tufo_(p), cranio, 6), longe), 'cabeca')
    # olhos
    ra, ci, cb = J['iris']; ai = np.degrees(np.arcsin(ra/J['re'])); ang = np.r_[0, np.linspace(ai*.2, ai*.50, 3), ai*.535, np.linspace(ai*.60, ai*.86, 5), ai*.91, ai*.985, ai*1.03, np.linspace(ai*1.2, 112, 11)]; t = np.linspace(0, 2*np.pi, 56, endpoint=False); a = np.radians(ang)[:, None]
    base = np.stack([np.sin(a)*np.cos(t), -np.cos(a)+0*t, np.sin(a)*np.sin(t)], -1); aa = np.repeat(ang, 56); tt = np.tile(t, len(ang)); rad = np.random.default_rng(4).random(56)[np.tile(np.arange(56), len(ang))]; r = aa/ai
    K = S_('f6eee4')*np.ones((len(aa), 3), np.float32); K = mix(K, S_('c9a79c'), sm(.0, 1., (aa-45)/45)*.6); iris = mix(S_(ci), S_('ffb03a'), sm(.95, .55, r)*(.25+.55*rad)*(.6+.4*np.sin(tt+np.pi*1.0))); iris = mix(iris, S_(cb), sm(.84, .95, r)); K = np.where((r < 1.0)[:, None], iris, K); K = np.where((r < .52)[:, None], S_('060405'), K)
    for s, n in ((1, 'E'), (-1, 'D')):
        O = A(EX*s, EY, EZ); R = rot('z', -3.5*s); V, F = grade(base*J['re']); V = V@R.T; poe('Olho'+n, V+O, F, K, 'olho', 'olho'+n, un(V), 'cabeca')
        for dx, dz, rr in ((-.42, .46, .20), (.34, -.40, .09)):   # brilho claro, sempre do mesmo lado nos dois olhos
            h = np.float32([(0, 0)]+[(np.cos(k), np.sin(k)) for k in np.arange(16)*np.pi/8]); v = np.stack([(dx+h[:, 0]*rr)*ra, 0*h[:, 0], (dz+h[:, 1]*rr*1.15)*ra], 1); v[:, 1] = -np.sqrt((J['re']+.0005)**2-v[:, 0]**2-v[:, 2]**2); poe('Brilho'+n, v@R.T+O, np.array([(0, 1+k, 1+(k+1) % 16) for k in range(16)]), S_('ffffff'), 'olho', 'olho'+n, None, 'cabeca')
    # palpebra de cima: casca que gira em X no centro do olho
    Rl = J['re']+.0020; u = np.linspace(-.99, .99, 41)*Rl; h0, inc, cur = J['lid']; rr = np.sqrt(Rl**2-u**2); z0 = h0+inc*u-cur*u*u; f0 = np.arcsin(np.clip(z0/rr, -.95, .95)); linhas = [(-.0015, -.6), (.0009, -2.2), (.0013, .3), (.0010, 3.2), (0, 4.4), (0, 9), (.0003, 15)]+[(0, k) for k in range(25, 126, 10)]
    P = np.stack([np.stack([u, -(rr+e)*np.cos(f0+np.radians(g)), (rr+e)*np.sin(f0+np.radians(g))], -1) for e, g in linhas]); V, F = grade(P, False); gr = np.repeat([g for _, g in linhas], 41); Kl = mix(S_('0c0807')*np.ones((len(V), 3)), mix(PR, S_('6a544a'), .5)*1.1, sm(2.5, 5, gr)); FE = J['fecha'] = float(np.degrees(f0[20]+np.arcsin((J['ab'][1]-J['cz'])/Rl)))
    for s, n, v, f in lados(V, F[:, ::-1]): poe('Palpebra'+n, v+A(EX*s, EY, EZ), f, Kl, 'pele', 'palp'+n, un(v), 'cabeca')
    if J.get('cilios'):
        for k in (.30, .48, .64, .78, .88):
            i = int(np.argmin(np.abs(u-k*Rl))); o = P[2, i]; d = un(A(.55*k+.25, -.75, .55)); v, f = tube([o, o+d*.008, o+d*.015+A(.003, .001, .004)], [.0011, .0008, .0002], 5)
            for s, n, v, f in lados(v, f): poe('Cilio'+n, v+A(EX*s, EY, EZ), f, S_('0c0807'), 'pele', 'palp'+n, None, 'cabeca')
    # sobrancelha: tufo proprio, com a mesma regra de peso da pele de baixo
    sx, sz = np.array(J['sob']).T; t = np.linspace(0, 1, 26); from scipy.interpolate import CubicSpline as CS
    x, z = CS(np.linspace(0, 1, 4), sx)(t), CS(np.linspace(0, 1, 4), sz)(t); y = frente(cranio, x, z); rs = J['sob_r']*np.sin(np.pi*np.clip(t*.86+.10, 0, 1))**.6+.0006; Vb, Fb = tube(np.stack([x, y+rs*.45, z], 1), rs, 8); eixo = CS(t, np.stack([x, y, z], 1)); Nb = normals(Vb, Fb); sc = S_(J['sob_cor'])
    tan = lambda p, n: eixo(np.clip((np.abs(p[:, 0])-sx[0])/(sx[-1]-sx[0]), 0, 1), 1)*A(1, 1, 1)+A(0, 0, .012)
    for s, n, v, f in lados(Vb, Fb): poe('Sobrancelha'+n, v, f, sc*.8, 'pele', pr(v), Nb*A(s, 1, 1), 'cabeca'); pelo(fios(rng, v, f, Nb*A(s, 1, 1), int(800*frac), lambda p: 1+0*p[:, 0], .0085, lambda p, k: tan(p, k)*A(s, 1, 1), lambda p: sc+0*p, .30, .3, None, 5), 'cabeca')
    # nariz, dentes, lingua, bigodes
    yn, zn, tn = J['nar']; V, F = sculpt(G.nariz, (-.04, -.28, .78), (.04, -.2, .84), .0017); V, F = enxuga(V, F, 2600); V = (V-A(0, -.243, .811))*A(tn, tn, tn*.94)+A(0, yn, zn); N = normals(V, F); poe('Nariz', V, F, mix(S_('17110f')*np.ones_like(V), S_('8a807c'), sm(.80, .97, N@un(A(-.25, -.62, .74)))*.75), 'nariz', 'cabeca', N, 'cabeca')
    xs = np.linspace(-.42, .42, 9)*b; ys = frente(cranio, xs, zm(xs))+.0125+.012*(xs/xs[-1])**2
    for cima in (1, 0):
        def fil(p):
            d = np.full(p.shape[:-1], 9., np.float32)
            for i in range(len(xs)-1+cima): x = xs[i] if cima else (xs[i]+xs[i+1])/2; e = 1.55 if abs(i-(4 if cima else 3.5)) == (3 if cima else 2.5) else 1.; y = np.interp(x, xs, ys)+(0 if cima else .0035); d = np.minimum(d, ell(p, (x, y, zm(x)+(-.0015 if cima else -.0045)), (.0036, .0030, .0052*e)))
            return d
        V, F = sculpt(fil, (-b, ys.min()-.01, za-.022), (b, ys.max()+.012, zb+.016), .0019); V, F = enxuga(V, F, 1500); poe('DentesCima' if cima else 'DentesBaixo', V, F, S_('f2e8d4'), 'dente', pr(V, not cima), None, 'cabeca')
    V, F = sculpt(lambda p: ell(p, (0, yn+.082, za-.0165), (.030, .058, .0100))+.0022*np.exp(-(p[..., 0]/.0035)**2), (-.05, yn, za-.04), (.05, yn+.16, za+.01), .0035); V, F = enxuga(V, F, 900); poe('Lingua', V, F, S_('c98488'), 'boca', pr(V, True), None, 'cabeca')
    if J.get('lingua'): yl = float(frente(cranio, 0., za-.003)[0]); V, F = sculpt(lambda p: ell(p, (0, yl+.004, za-.0045), (.0155, .0115, .0075))+.0010*np.exp(-(p[..., 0]/.0020)**2), (-.03, yl-.02, za-.02), (.03, yl+.03, za+.01), .0018); V, F = enxuga(V, F, 500); poe('PontaLingua', V, F, S_('d98f90'), 'boca', pr(V, True), None, 'cabeca')
    for s in (-1, 1):                              # bigodes: poucos e finos
        for i in range(6): x0 = .026+.006*(i % 3); z_ = zn-.018-.008*(i//3); p0 = A(s*x0, float(frente(cranio, x0, z_)[0])+.0005, z_); d = un(A(s, .15+.15*(i % 3), .06-.16*(i//3)+rng.normal()*.05)); L = rng.uniform(.045, .070); k = np.linspace(0, 1, 8)[:, None]; pelo(dict(X=(p0+d*L*k+A(0, 0, -.018)*k*k)[:, None].astype(np.float32), R=.00016*np.maximum(1-k**2, .08), C0=S_('8a7a70')[None], C1=S_('f0e6dc')[None], P=p0[None]), 'cabeca')
    # corpo, maos, pes, rabo
    tapa = lambda V: (torso(V) < -.012)&(V[:, 2] > .33)|(miolo(mir(V)) < -.002)|(V[:, 2] > .462)
    def corpo_(p):
        d = G.corpo(p); q = mir(p); d = smin(d, ell(q, (.104, -.004, .245), (.078, .102, .105)), .03); d = smin(d, ell(q, (.144, -.038, .027), (.050, .080, .029)), .02)
        for k in (-1, 0, 1): d = smin(d, ell(q, (.144+k*.031, -.108-.007*(k == 0), .019), (.0175, .026, .018)), .008)
        return d
    def cor_c(p):
        q = mir(p); c = mix(CI*.86, CI*1.12, sm(-1, 1.2, noise(p, 16))); c = mix(c, BR*.80, J['bar']*sm(-.035, -.095, p[:, 1])*sm(.105, .03, q[:, 0])*sm(.12, .22, p[:, 2])); c = mix(c, PR*1.25, sm(.385, .325, p[:, 2])*(q[:, 0] > .185)); return mix(c, PR*1.25, sm(.135, .062, p[:, 2]))
    V, F = enxuga(*corta(*sculpt(corpo_, (-.3, -.18, -.005), (.3, .17, .60), .0046*q), tapa), 26000); N = grad(corpo_, V, 2e-3); poe('Corpo', V, F, cor_c(V)*.92, 'pele', GV.pesos_('Corpo', V, B0), N)
    down = lambda p, n: np.stack([np.sign(p[:, 0])*.12, 0*p[:, 0]+.10, 0*p[:, 0]-1], 1); Lb = lambda p: (.0040+.0105*sm(.07, .17, p[:, 2])-.0040*sm(.40, .33, p[:, 2])*(np.abs(p[:, 0]) > .185))*~tapa(p)
    pelo(poda(fios(rng, V, F, N, int(34000*frac), lambda p: (p[:, 2] > .05)*(.8+.4*(p[:, 1] < .03))*~tapa(p), Lb, down, cor_c, .22, .30, corpo_, 6), pano_), 'corpo')
    V, F = enxuga(*corta(*sculpt(G.mao, (-.31, -.13, .19), (.31, .05, .40), .0025*q), lambda V: V[:, 2] > .37), 16000); poe('Maos', V, F, mix(PR*1.0, PR*1.7, sm(-1, 1.5, noise(V, 30))), 'couro', GV.pesos_('Maos', V, B0), grad(G.mao, V, 1.2e-3))
    for s, n in ((-1, 'D'), (1, 'E')):
        for k in (-1, 0, 1): x = s*(.144+k*.031); poe('Garra', *tube([(x, -.124, .020), (x, -.143, .015), (x, -.153, .004)], [.0066, .0050, .0010], 8), S_('6b5a50'), 'plastico', 'pe'+n, None, 'pe')
        for k in range(4): x, y = .226+.0125*k+.001, -.054+.007*k; z = .212+abs(k-1.4)*.005; poe('Unha', *tube([(s*x, y-.0035, z+.004), (s*x, y-.0055, z-.004), (s*x, y-.0045, z-.0105)], [.0042, .0034, .0008], 6), S_('5a4a42'), 'plastico', 'mao'+n)
    an = J['aneis']; cor_r = lambda p: (lambda s: mix(S_(J.get('claro', 'c0a489')), PR*1.25, np.maximum(sm(-.30, .30, np.sin(s*np.pi*2*an-.4)+.22*noise(p, 22)), sm(.90, .95, s))))(G.rabo_s(p)[0])
    V, F = sculpt(G.rabo, (-.06, .03, .03), (.62, .42, .46), .0070*q); V, F = enxuga(V, F, 14000); poe('Rabo', V, F, cor_r(V)*.88, 'pele', GV.pesos_('Rabo', V, B0), None, 'pe')
    pelo(fios(rng, V, F, c.p[-1][3], int(38000*frac), lambda p: 1+0*p[:, 0], lambda p: .024+.014*sm(.05, .4, G.rabo_s(p)[0]), lambda p, n: G.rabo_s(p)[1], cor_r, .55, .42, None, 8, cai=.05), 'pe')
    # moletom: vermelho so para o material trocar pela cor de cada um (azul acima do verde)
    vm = S_('7e1b25'); vm = S_(J['pano']) if 'pano' in J else vm; pano = lambda V: vm*(1+.16*noise(V, 9)+.20*noise(V, 70)+.12*noise(V, 150))[:, None]; zp = nome != 'Chonky'
    V, F = sculpt(tronco_, (-.19, -.19, .305), (.19, .19, .66), .0046*q); C = pano(V); bb = bolso(V); C = np.where((V[:, 1] < 0)[:, None], C*(1-.45*np.exp(-(bb/.0032)**2))[:, None], C); poe('Moletom', V, F, C, 'tecido', GV.pesos_('Moletom', V, B0), grad(tronco_, V, 2e-3))
    V, F = sculpt(manga, (.04, -.08, .37), (.30, .11, .66), .0042*q); N = grad(manga, V, 2e-3)
    def peso_m(V, n): w = np.zeros((len(V), len(ix)), np.float32); k = sm(-.03, .05, (mir(V)-SH)@SX); w[:, ix['braco'+n]] = k; w[:, ix['peito']] = 1-k; return w
    for s, n, v, f in lados(V, F): poe('Manga', v, f, pano(v), 'tecido', peso_m(v, n), N*A(s, 1, 1))
    e1 = un(np.cross(SX, A(0, 1, 0))[None])[0]; e2 = np.cross(SX, e1); th = np.linspace(0, 2*np.pi, 108, endpoint=False)[:, None]; fora = np.cos(th)*e1+np.sin(th)*e2
    for kt, gd in ((LS-.004, .0075), (LS-.030, .0060)):   # manga curta dobrada: duas voltas
        V, F, k = canelado(SH+SX*kt+fora*.0605*J['manga'], SX, fora, .030, gd, 27 if kt > .13 else 0, .0016)
        for s, n, v, f in lados(V, F[:, ::-1]): poe('Punho', v, f, pano(v)*k[:, None], 'tecido', peso_m(v, n))
    th = np.linspace(0, 2*np.pi, 264, endpoint=False); r = raio(torso, th, .326); d = np.stack([np.cos(th), np.sin(th), 0*th], 1); V, F, k = canelado(d*r[:, None]+A(0, .012, .321), A(0, 0, 1), d, .044, .0080, 66); poe('Barra', V, F, pano(V)*k[:, None]*.9, 'tecido', GV.pesos_('Moletom', V, B0))
    V, F = sculpt(capuz, (-.15, -.15, .54), (.15, .19, .73), .0042*q); poe('Capuz', V, F, pano(V), 'tecido', GV.pesos_('Moletom', V, B0), grad(capuz, V, 2e-3))
    fy = lambda z, x=0: float(np.minimum(frente(tronco_, x, z), frente(capuz, x, z) if z > .56 else 9)[0]) if z < .66 else 0.
    topo = .572 if zp else .575; prata = S_('b9b2a6')
    if zp:
        zs = np.arange(.312, topo, .0058); V, F = join([box_mesh((s*.0022, fy(z)-.0006, z+.0014*s), (.0030, .0028, .0016)) for z in zs for s in (-1, 1)]); poe('Ziper', V, F, S_('a8895a'), 'metal', GV.pesos_('Moletom', V, B0))
    y0 = fy(topo); V, F = join([box_mesh((0, y0-.005, topo), (.0058, .0045, .0080)), tube([(0, y0-.010, topo-.004), (0, y0-.012, topo-.016), (0, y0-.011, topo-.030 if zp else topo-.018)], [.0022, .0052, .0062], 8)]); poe('Puxador', V, F, prata, 'metal', GV.pesos_('Moletom', V, B0))
    for s in (-1, 1):
        x0 = .036; pts = [(x0*s, fy(.608, x0)-.002, .608)]+[((x0+.0015*np.sin(i*1.1))*s, fy(.598-.0115*i, x0)-.0050, .598-.0115*i) for i in range(10)]; V, F = tube(pts, .0036, 8); poe('Cordao', V, F, S_('e2cdb0')*(1+.14*np.sin(V[:, 2]*900+V[:, 0]*600))[:, None], 'tecido', GV.pesos_('Moletom', V, B0))
        e = A(*pts[-1]); V, F = tube([e+A(0, 0, .004), e, e+A(0, 0, -.010), e+A(0, 0, -.015)], [.0040, .0056, .0056, .0030], 8); poe('Ponteira', V, F, S_('d8bf9a'), 'tecido', GV.pesos_('Moletom', V, B0))
    if nome != 'Chonky':                           # mochila
        lonac = S_('2c2826') if nome != 'Sparky' else S_('38332f'); cam = [(-55, .616), (-50, .59), (-46, .55), (-42, .50), (-34, .44), (-18, .395), (5, .380), (32, .39), (52, .41)]; th, z = np.radians([k for k, _ in cam]), np.float32([k for _, k in cam]); r = raio(tronco_, th, z)+.001; d = np.stack([np.cos(th), np.sin(th), 0*th], 1)
        V, F, k = lona(d*r[:, None]+np.stack([0*z, 0*z+.012, z], 1), d, .0170, .0085)
        for s, n, v, f in lados(V, F): poe('Alcas', v, f, lonac*k[:, None], 'couro', GV.pesos_('Moletom', v, B0))
        moch = mochilinha if nome == 'Sneaky' else G.mochila; esc = dict(Bandit=1., Sneaky=1., Sparky=.86)[nome]; V, F = sculpt(moch, (-.15, .13, .31), (.15, .36, .66), .0038*q); V, F = enxuga(V, F, 14000); N = grad(moch, V, 2e-3); m0 = A(0, .175, .485); C = lonac*(1+.12*noise(V, 60))[:, None]*(1-.5*np.exp(-((V[:, 2]-.54)/.0035)**2))[:, None]; poe('Mochila', (V-m0)*esc+m0, F, C, 'couro', 'peito', N)
        yb = .243 if nome == 'Sneaky' else .322
        for s in ((-1, 1) if nome == 'Bandit' else (0,)): V, F = join([box_mesh((s*.045, yb, .545), (.0095, .003, .040)), box_mesh((s*.045, yb+.004, .490), (.0145, .0025, .0125))]); C = np.where((np.arange(len(V)) >= 24)[:, None], S_('b98f45'), lonac*1.5); poe('FivelaMochila', (V-m0)*esc+m0, F, C, 'metal', 'peito')
    if nome == 'Bandit':                           # bone azul-marinho virado para tras, regulador amarelo na testa
        V, F = enxuga(*sculpt(bone_b, (-.19, -.15, .72), (.19, .31, 1.04), .0034*q), 15000); th = np.arctan2(V[:, 0], V[:, 1]-.024); cost = np.exp(-(((th+np.pi/6) % (np.pi/3)-np.pi/6)*ln(V[:, :2]-A(0, .024))/.0022)**2)*(V[:, 2] > .91); C = S_('20304f')*(1+.18*noise(V, 80)+.10*noise(V, 14))[:, None]*(1-.45*cost)[:, None]; poe('Bone', V, F, C, 'tecido', 'cabeca', grad(bone_b, V, 1.5e-3), 'cabeca')
        th = np.radians(np.linspace(-128, -52, 24)); z = .9535; rx, ry = np.array(BA[:2])*np.sqrt(1-((z-.858)/BA[2])**2)+.0015; d = np.stack([np.cos(th), np.sin(th), 0*th], 1)
        for i0, i1, cr, ex, lg in ((0, 24, '182440', 0, .0095), (11, 18, 'f0a81c', .0022, .0105)): V, F, k = lona((d*A(rx, ry, 0)+A(0, .022, z))[i0:i1]+d[i0:i1]*ex, d[i0:i1], lg, .0042); poe('Regulador', V, F, S_(cr)*np.clip(k, .9, 1.05)[:, None], 'plastico', 'cabeca', None, 'cabeca')
    # fecha: barriga, cabeca maior, perna de gente
    gd = tronco(J['tronco']); p_ = []; ch = [ix[n] for n in B0 if n == 'cabeca' or B0[n][0] == 'cabeca']
    for (n, V, F, N, C, m), w, o in zip(c.p, W, T):
        V = GV.cresce(V, w[:, ch].sum(1), .67) if o == 'cabeca' else gd(V) if o == 'corpo' else V
        if o == 'corpo' and m != 'pelo' and J['tronco']: N = normals(V, F)
        p_.append((n, np.c_[V[:, :2], GV.estica(V[:, 2])].astype(np.float32), F, N, np.clip(C, 0, 1)*np.ones_like(V), m))
    c.p = p_; c.fios = []
    for f, o in FI:
        if o == 'cabeca': w = 1-sm(.70, .62, f['P'][:, 2]); f['X'] = np.stack([GV.cresce(x, w, .67) for x in f['X']]); f = poda(f, pano_)
        f['X'] = np.concatenate([f['X'][..., :2], GV.estica(f['X'][..., 2:])], 2).astype(np.float32); c.fios.append(f)
    print(nome, 'tris', sum(len(p[2]) for p in p_), 'fecha', round(FE), {k: sum(len(p[2]) for p in p_ if p[0] == k) for k in dict.fromkeys(p[0] for p in p_)}); return c, W, GV.esticados(B0)
# ---------------------------------------------------------------- prova: os dois arquivos entregues (GLB e .pelo), posados so com os ossos, no enquadramento da prancha
X_ = lambda a: (rot('x', a), (0, 0, 0))
FECHA = dict(Bandit=65, Chonky=65, Sneaky=65, Sparky=85)
def cara(nome, palp=(0, 0), sobe=(0, 0), gira=(0, 0), queixo=0, canto=(0, 0), abre=0, olhar=(0, 0), orelha=0):
    """pares sao (E, D). palp: fracao de fechada; sobe em m; gira > 0 franze (ponta de dentro desce); canto em m (sobe = sorriso); abre em m (< 0 arredonda a boca); olhar em graus (para +X, para cima)"""
    P = {'queixo': X_(queixo)}
    for i, s, n in ((0, 1, 'E'), (1, -1, 'D')): P['olho'+n] = (rot('z', olhar[0])@rot('x', -olhar[1]), (0, 0, 0)); P['palp'+n] = X_(palp[i]*FECHA[nome]); P['sobr'+n] = (rot('y', -gira[i]*s), (0, 0, sobe[i])); P['canto'+n] = (np.eye(3), (s*abre, 0, canto[i])); P['orelha'+n] = (rot('x', orelha)@rot('y', .5*orelha*s), (0, 0, 0))
    return P
CARAS = dict(desconfiada=dict(palp=(.34, .52), sobe=(.010, -.004), gira=(4, 10), canto=(.006, .001), olhar=(24, -2)), surpresa=dict(palp=(-.34, -.34), sobe=(.014, .014), gira=(-8, -8), queixo=20, canto=(.0, .0), abre=-.032, olhar=(10, 0), orelha=-6),
    medo=dict(palp=(-.2, -.2), sobe=(.010, .010), gira=(-18, -18), queixo=14, canto=(-.008, -.008), orelha=40), feliz=dict(palp=(.35, .35), sobe=(.006, .006), gira=(-4, -4), queixo=18, canto=(.010, .010)), fala=dict(queixo=10, canto=(.002, .002)), piscada=dict(palp=(0, 1), sobe=(.004, -.003), canto=(.004, .010)))
def prova(saida, glb, spp, quais='01234', nome='Sneaky'):
    import cv2, titulo as T, fiscal_clipes as FC
    B = FC.B = T.B_; MATS['boca'] = MATS['couro']; malha_ = FC.corpo_glb(glb); pt, K, C6 = le_pelo(glb[:-4]+'.pelo'); K = K/A(100, -100, 100, 100); C6 = C6/np.tile(CLAREIA, 2); ini = np.r_[0, np.cumsum(pt)[:-1]]
    VV, WW = (np.concatenate([p[k] for p in malha_ if p[5] == 'pele']) for k in (0, 4)); W = WW[cKDTree(VV).query(K[ini, :3])[1]]; de = np.setdiff1d(np.arange(len(K)), ini+pt-1); fio = np.repeat(np.arange(len(pt)), pt); t = (np.arange(len(K))-ini[fio])/(pt[fio]-1)
    prancha = cv2.imread('/tmp/ref/Deu_Bicho_Arte_Completa/02_Equipe/03_Sneaky.png'); o = GV.parado(B, 0, 90)[0]; braco = {'braco'+n: (rot('y', -7*s), (0, 0, 0)) for s, n in ((1, 'E'), (-1, 'D'))}
    rabo = {'rabo1': (rot('z', 30)@rot('y', 24), (0, 0, 0)), 'rabo2': (rot('y', 8), (0, 0, 0)), 'rabo3': (rot('y', -4), (0, 0, 0))}; corpo_p = {**braco, **rabo}
    Q_ = [(corpo_p, 0, (193, 0), 0), (corpo_p, 90, (650, 0), 0), (corpo_p, 180, (1106, 0), 0), (cara(nome, **CARAS['desconfiada']), 34, (50, 540), 1), (cara(nome, **CARAS['surpresa']), 34, (440, 540), 1)]; ims, refs = [], []
    for k, (P, giro, (x0, y0), perto) in enumerate(Q_):
        w, h = 380, 385 if perto else 540; refs.append(prancha[y0:y0+h, x0:x0+w])
        if str(k) not in quais: ims.append(np.zeros((h, w, 3), np.uint8)); continue
        d = Cena(); R = rot('z', giro); M = matrizes(B, P)
        for V, N, C, F, w_, m in malha_: V, N = posar(V, N, w_, M); d.add('b', V@R.T, F, C, m if m in E.MI else 'pele', N@R.T)
        X = np.einsum('nij,nj->ni', np.einsum('vb,bij->vij', W, M.astype(np.float32))[fio], np.c_[K[:, :3], np.ones(len(K), np.float32)])[:, :3]@R.T; c = C6[fio, :3]*(1-t[:, None])+C6[fio, 3:]*t[:, None]; d.h = [np.concatenate([X[de], X[de+1], K[de, 3:], K[de+1, 3:], c[de]], 1).astype(np.float32)]
        esc = .00145 if perto else .00235; z = .955 if perto else .60; x = .045 if perto else 0; L = [(-2.2, -3.6, z+1.9, .8, 30, 28, 26), (2.6, -2.6, z+.9, .8, 11, 11.5, 13), (-2.0, 2.0, z+1.2, .5, 20, 15, 11), (2.0, 2.0, z+1.0, .5, 20, 15, 11)]
        im = render(d, w, h, spp, (x, -12, z+(.0 if perto else .25)), (x, 0, z), float(np.degrees(2*np.arctan(h*esc/2/12))), L, sky=(.48, .54, .70, 0, 0, 0), depth=3); ims.append(np.ascontiguousarray(tone(im, .80, 0)[..., ::-1]))
    junta = lambda l: np.vstack([np.hstack(l[:3]), np.hstack([*l[3:], np.full((385, 380, 3), 30, np.uint8)])]); cv2.imwrite(saida, np.hstack([junta(refs), junta(ims)]), [cv2.IMWRITE_JPEG_QUALITY, 93])
if __name__ == '__main__':
    a = sys.argv; MATS['pelo'] = (.65, .04, 0, 0, 0)
    if a[1] == 'prova': prova(a[2], a[3], int(a[4]), *a[5:6])
    else: c, W, B = cria(a[1], *map(float, a[3:5])); GV.pele(a[2], a[1], c, W, B, []); grava_pelo(a[2][:-4]+'.pelo', c.fios); le_pelo(a[2][:-4]+'.pelo')
