"""A equipe: Bandit, Chonky, Sneaky e Sparky, um esqueleto so (os 54 clipes servem nos quatro), rosto articulado.
python3 bichos.py Bandit|Chonky|Sneaky|Sparky saida.glb [qualidade] [fracao_do_pelo]      grava tambem saida.pelo (Groom). Bandit com clipes: guaxinim_vivo.py e atuacao.py
python3 bichos.py prova saida.jpg Sneaky.glb amostras [paineis 01234]      ao lado da prancha
python3 bichos.py mede Sneaky.glb saida.png                                  silhueta e pontos contra a prancha
python3 bichos.py equipe saida.jpg pasta amostras [nomes]                    cada um embaixo da propria prancha
python3 bichos.py Sneaky nu/Sneaky.glb 1.5 1 nu                              sem roupa; python3 bichos.py nus folha.png nu   os quatro em 120 px
python3 bichos.py patas pasta                                                PataGuaxinim.glb e as outras tres: os bracos da primeira pessoa
python3 bichos.py folgas pasta_dos_glb                                       giro livre das orelhas (folgas.json) e a pior penetracao em todos os clipes
Olho no centro dos ossos olhoE/D; palpE/D em X positivo fecha (FECHA graus); a cabeca e o que mora nela crescem com GV.cresce."""
import sys
import guaxinim as G, guaxinim_vivo as GV, escultura as E
from guaxinim import *
from esqueleto import matrizes, posar
S_ = srgb; EX, EY, EZ = G.EYE; J = {}
# ---------------------------------------------------------------- jeito de cada um (metros; z do olho = .838)
# re raio do globo; ab meia abertura; cz centro da abertura; lid (altura, inclinacao, curva) da palpebra em repouso; iris (raio, cor, borda); nar (y, z, tamanho); boca (meia largura, z do meio, z do canto)
BICHOS = dict(
    Bandit=dict(re=.0430, ab=(.0365, .0262), cz=-.0030, lid=(.0225, .20, 5.), iris=(.0240, 'd80f0f', '3d0303', 'ff6a4a'), nar=(-.226, .797, .90), boca=(.070, .757, .779), boch=(.102, .078, .060), foc=(.052, .036), ore=(.118, .912, .060, .122, 19, 1.7, .62), ore_y=.044, vira=26, desce=1., cima='4a3a33', fenda=(.012, .066), cicatriz=((-.046, .930), (-.080, .862)), larga=.010, rosto_pele='b98a7c',
        cauda=[(-.010, .050, .295), (-.066, .115, .290), (-.128, .175, .240), (-.158, .200, .165), (-.176, .212, .098), (-.246, .232, .112)],
        CI='70625a', CC='292322', BR='ecc5a0', PR='171110', pano='93282a', cab=1.10, tr=1.17, masc=1., centro=.9, sob=[(.026, .876), (.052, .888), (.080, .899), (.100, .898)], sob_cor='e6c6a8', sob_r=.0058, bar=.35, tronco=.24, manga=1.14, perna=1.12, aneis=5., MAO='352a29', claro='bf9f88'),
    Chonky=dict(re=.0430, ab=(.0370, .0262), cz=-.0030, lid=(.0225, -.05, 8.), iris=(.0245, 'e79a00', '5a3200', 'ffd84a'), nar=(-.222, .800, 1.16), boca=(.084, .752, .772), boch=(.112, .096, .070), foc=(.062, .040), ore=(.138, .903, .045, .060, 30, 2., .5), ore_y=.034, vira=20, desce=.9, sardas=[(.027, .789), (.036, .782), (.030, .773), (.043, .791), (.046, .778), (-.029, .786), (-.038, .791), (-.036, .776), (-.047, .784), (-.045, .772)], barriga=(.375, .092, .118), banguela=.0032,
        cauda=[(-.010, .070, .300), (-.060, .140, .298), (-.108, .190, .272), (-.136, .212, .232), (-.144, .216, .192), (-.136, .206, .158)],
        CI='85503a', CC='43261d', BR='edc498', PR='291b16', pano='a86c14', cab=1.20, masc=1., centro=.9, sob=[(.032, .895), (.056, .903), (.082, .902), (.102, .893)], sob_cor='e8c6a0', sob_r=.0058, bar=0., tronco=.72, manga=1.20, perna=1.3, aneis=3.4, MAO='3a2a24', claro='cf9a70', tr=1.12, lingua=True),
    Sneaky=dict(re=.0480, ab=(.0385, .0335), cz=-.0010, lid=(.0255, .10, 6.), iris=(.0250, '2c9a1f', '08330c', 'a6ea58'), nar=(-.238, .789, .77), boca=(.064, .756, .778), boch=(.096, .076, .058), foc=(.046, .029), ore=(.090, .914, .070, .150, 14, 1.35, .82), pincel=True, raio=[(-.004, .990), (.015, .958), (-.011, .946), (.011, .918), (-.001, .892)], ore_y=.050, vira=30, len=(.0745, .8407, .0488),
        CI='876a5a', CC='2b2427', BR='efcaa8', PR='352a29', MAO='352a29', masc=1., desce=.85, centro=1., cima='4d3b36', sob=[(.036, .899), (.056, .911), (.078, .913), (.097, .903)], sob_cor='2c2526', sob_r=.0060, bar=.30, tronco=-.06, perna=.92, tr=.84, manga=1., aneis=7.4, topete=.058, pano='555c3b', oculos=True, claro='bb9880', solto=1.),
    Sparky=dict(re=.0535, ab=(.0430, .0405), cz=.0, lid=(.0375, -.06, 9.), iris=(.0320, '7d22d6', '260748', 'd08cff'), nar=(-.208, .794, .82), boca=(.058, .756, .776), boch=(.096, .076, .060), foc=(.050, .034), ore=(.104, .906, .064, .112, 20, 1.7, .62), ore_y=.042, vira=24, dobra=.047, queimada=True, fones=True, desce=.6,
        CI='bb987a', CC='5e4a3c', BR='f3d2aa', PR='2f2420', pano='6d2f6c', cab=1.28, tr=1.15, masc=1., centro=.8, sob=[(.022, .929), (.050, .921), (.082, .902), (.108, .880)], sob_cor='241a16', sob_r=.0052, bar=.75, tronco=.10, manga=1.06, perna=1., aneis=5., MAO='3b2e2a', claro='e8c9a4', topete=.046, arrepio=.30, cilios=True))
# ---------------------------------------------------------------- cabeca
def zm(x): c, a, b = J['boca']; return a+(b-a)*np.minimum(np.abs(x)/c, 1.25)**1.9                       # linha da boca: sorriso leve
def folhas(p):                                     # orelha em pe e, se dobrada, a aba que cai para a frente; tudo no espaco da folha aberta
    x, z, w, h, g, k, e = J['ore']; q = (mir(p)-A(x, J.get('ore_y', .014), z))@rot('y', g)@rot('z', J.get('vira', 0)); a, b, c = np.moveaxis(q, -1, 0)
    def folha(b, c): t = np.clip(c/h, 0, 1); return np.abs(a)-w*(1-t**k)**e*(.70+.30*sm(-.01, .055, c)), b+9.*a**2-.012*t, c
    cor = lambda f: smax(smax(f[0]*.85, np.abs(f[1])-.0072, .008), -.045-f[2], .01); F = folha(b, c); d = cor(F); aba = np.zeros(d.shape, bool)
    if J.get('fenda'): a0, v0 = J['fenda']; f = np.abs(c-v0)*.88-(a-a0)*.47; d = np.where(p[..., 0] > 0, smax(d, -f, .003), d)
    if J.get('dobra'):
        v0 = J['dobra']; bh = .012*v0/h-.002; C, S = np.cos(np.radians(156)), np.sin(np.radians(156)); D = folha(bh+(b-bh)*C+(c-v0)*S, v0-(b-bh)*S+(c-v0)*C); m = p[..., 0] < 0
        d1, d2 = np.maximum(d, c-v0-.002), np.maximum(cor(D), v0-.002-D[2]); aba = m&(d2 < d1); d = np.where(m, smin(d1, d2, .006), d); F = tuple(np.where(aba, u, v) for u, v in zip(D, F))
    return d, F, aba
def concha(p): return folhas(p)[1]
def orelha(p): return folhas(p)[0]
def fenda(p): x, z, w, h, g, k, e = J['ore']; q = (mir(p)-A(x, J.get('ore_y', .014), z))@rot('y', g)@rot('z', J.get('vira', 0)); return np.where(p[..., 0] > 0, np.abs(q[..., 2]-J['fenda'][1])*.88-(q[..., 0]-J['fenda'][0])*.47, 9) if J.get('fenda') else np.full(p.shape[:-1], 9.)
def corte(p):                                      # distancia da cicatriz, no plano da cara
    if not J.get('cicatriz'): return np.full(p.shape[:-1], 9.)
    a, b = map(np.float32, J['cicatriz']); q = p[..., [0, 2]]-a; e = b-a; t = np.clip((q@e)/(e@e), 0, 1); return np.where(p[..., 1] < -.02, ln(q-t[..., None]*e), 9)
orelha.v = lambda p: concha(p)[2]
def dentro_(p): b, y, v = concha(p); return (y < .0)&(b < -.007)&(v > -.01)
def abertura(o): (a, b), z = J['ab'], J['cz']; return np.sqrt((o[..., 0]/a)**2+((o[..., 2]-z)/b)**2)       # 1 na borda das palpebras
def cranio(p):                                     # sem furo de boca nem de olho
    q = mir(p); yn, zn, _ = J['nar']; bx, br, bz = J['boch']; fw, fh = J['foc']; o = A(*G.EYE); m = zm(0)
    d = ell(p, (0, .018, .826), (.136, .134, .112)); d = smin(d, ell(p, (0, -.058, .882), (.102, .082, .085)), .05); d = smin(d, ell(q, (bx, .002, .800), (br, .086, bz), rot('y', 14)), .06); d = smin(d, ell(p, (0, -.030, .764), (.096, .090, .050)), .05)
    d = smin(d, ell(q, o+A(.002, .016, .000), (.060, .050, .054)), .035)
    d = smin(d, ell(p, (0, yn+.080, zn-.019), (fw, .080, fh)), .045); d = smin(d, cone(p, (0, -.082, .846), (0, yn+.024, zn+.000), .046, .021), .045)
    d = smin(d, ell(q, (.024, yn+.044, zn-.024), (.032, .040, .026)), .022); d = smin(d, ell(p, (0, yn+.086, m-.012), (.042, .052, .018)), .028)
    d = smin(d, cone(p, (0, .012, .765), (0, .0, .62), .080, .072), .05); d = smin(d, orelha(p), .022)
    d = smin(d, smax(sph(q, G.EYE, J['re']+.0078), q[..., 1]+.06, .02), .016)
    if J.get('nu'): return d
    if J.get('oculos'): d = smax(d, .0135-aro(q), .010)
    if J.get('nome') in COM_BONE: e = ell(p, BC, tuple(k-.0095 for k in BA))-3*np.maximum(-aba_bone(p)-.002, 0); d = np.maximum(d, np.minimum(e, orelha(p)-.004)) if (e > -.02).any() else d; d = np.minimum(d, np.maximum(ell(p, BC, tuple(k-.0105 for k in BA)), .012-aba_bone(p)))
    return d
COM_BONE = ('Bandit', 'Chonky')
YL = -.1545                                        # plano das lentes
def aro(q): return np.hypot(np.hypot(q[..., 0]-J['len'][0], q[..., 2]-J['len'][1])-J['len'][2], q[..., 1]-YL-.10*np.maximum(q[..., 0]-.02, 0))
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
    CI, CC, BR, PR = (S_(J[k]) for k in ('CI', 'CC', 'BR', 'PR')); q = mir(p); x, y, z = np.moveaxis(q, -1, 0); wob = noise(p, 26)*.004+noise(p, 60)*.002; x = x+wob; z = z+wob; fr = sm(.045, -.02, y); yn, zn, _ = J['nar']; za_ = J['boca'][1]
    c = mix(CI, CC, .35+.25*noise(p, 11)); c = mix(c, CC, J['centro']*sm(.055, .012, x)*sm(.865, .90, z)*sm(.10, .0, y)); c = mix(c, CC, .9*J['centro']*np.maximum(sm(.885, .93, z), sm(.03, .09, y)*sm(.80, .86, z)))
    c = mix(c, S_(J.get('cima', J['CC'])), fr*sm(.030, .012, x)*sm(.862, .845, z)*.8)                                                          # ponte do nariz
    face = fr*sm(.812, .785, z-.35*np.maximum(x-.09, 0)); c = mix(c, BR, face); c = mix(c, BR, sm(yn+.115, yn+.075, y)*sm(zn+.022, zn+.002, z+(x*.10)))   # bochecha, focinho e queixo
    c = mix(c, S_(J.get('cima', J['CI'])), .75*sm(zn+.004, zn+.020, z)*sm(.034, .018, x)*sm(-.06, -.12, y)); c = mix(c, mix(BR, CI, .22), sm(za_-.010, za_-.030, z)*sm(.0, -.06, y)*.8); c = mix(c, CI, .72*sm(-.045, .05, y)*face); c = mix(c, mix(CI, BR, .35), sm(.725, .69, z)*.7)
    lg = J.get('larga', 0); m = fita(x, z, [(EX-.012, EZ+.002), (EX+.010, EZ-.002)], J['re']+.002+lg*.6, J['re']+.004+lg, .015); m = np.maximum(m, fita(x, z, [(EX+.006, EZ-.010), (.125, .808), (.170, .782)], .034+lg, .018+lg, .018)*fr*J.get('desce', 1)); c = mix(c, PR, m*J['masc']*sm(.03, -.02, y))
    c = mix(c, PR*.9, sm(1.35, 1.04, abertura(q-A(*G.EYE)))*(y < -.05)*(.85 if J['masc'] < .6 else 1))
    b = fita(x, z, [(.020, J['sob'][0][1]+.004), (EX, EZ+J['ab'][1]+.036), (.125, .886), (.158, .845)], .007, .013, .009)*sm(.03, -.03, y); c = mix(c, BR, b)
    if J.get('raio'): c = mix(c, BR*1.05, fita(p[..., 0], p[..., 2], J['raio'], .0075, .0030, .0022)*sm(.05, .02, y))
    for a_, b_ in J.get('sardas', ()): c = mix(c, S_('4a2416'), sm(.0042, .0026, np.hypot(p[..., 0]-a_, p[..., 2]-b_))*(y < -.13))
    if J.get('cicatriz'): c = mix(c, S_(J['rosto_pele']), sm(.0036, .0020, corte(p)))
    b, yy, v = concha(p); e = sm(.012, .004, orelha(p))*sm(.0, .02, v); fr = sm(.003, -.003, yy); fora = mix(CC*.95, CI, sm(-.012, .0, b)); den = mix(S_('8c5842')*(.60+.45*sm(.0, .09, v))[..., None], mix(CI, BR, .55), sm(-.016, -.004, b)); den = mix(den, BR*.8, .5*sm(.035, .0, v)); c = mix(c, mix(fora, den, fr), e); return mix(c, CC*.45, e*sm(.74, .86, v/J['ore'][3])) if J.get('pincel') else c
# ---------------------------------------------------------------- pelo: fio de verdade, para o Groom da Unreal
val = lambda q, P: q(P) if callable(q) else np.full(len(P), q, np.float32)
def fios(rng, V, F, N, n, dens, L, flow, cor, lift, clump, pele_, pts=6, solta=.07, tufo=55, raio_=1., cai=.10, sub=.45, livre=None):
    """curvas (pts, n, 3) com raiz .5 mm dentro da pele. sub: fracao de subpelo, curto e macio; o resto e fio externo, comprido e em mechas finas"""
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; ar = ln(np.cross(b-a, c-a))*np.clip(dens((a+b+c)/3), 0, None); i = rng.choice(len(F), n, p=ar/ar.sum()); u = np.sqrt(rng.random(n))[:, None]; w = rng.random(n)[:, None]; k = [1-u, u*(1-w), u*w]
    P = (k[0]*a[i]+k[1]*b[i]+k[2]*c[i]).astype(np.float32); M = un(sum(k[j]*N[F[i, j]] for j in range(3))).astype(np.float32); ext = rng.random(n) > sub; f = lambda q: val(q, P)[:, None]
    solta = f(solta); m = max(8, n//tufo); cc = P[rng.choice(n, m, replace=False)]; ds, ci = cKDTree(cc).query(P); rumo = np.where(ext, 1, .35)[:, None]*rng.normal(size=(m, 3))[ci]*solta*3.2
    l = val(L, P)*np.where(ext, rng.uniform(.85, 1.1, n)*(.72+.56*rng.random(m)[ci]), rng.uniform(.40, .70, n)); T = flow(P, M)+rumo+rng.normal(size=(n, 3))*solta; T = un(T-(T*M).sum(-1, keepdims=True)*M); lf = f(lift)*rng.uniform(.8, 1.2, (n, 1)); D = un(T+M*lf)
    if livre: w_, d_ = livre(P); D = un(D*(1-w_[:, None])+un(d_+rumo*.6)*w_[:, None]); D = un(D+M*np.maximum(.22-(D*M).sum(1, keepdims=True), 0)*(w_ > .05)[:, None])
    of = (cc[ci]-P)*np.minimum(1, .9*l/(ds+1e-6))[:, None]; q = np.linspace(0, 1, pts)[:, None, None]; X = P-M*.0005+l[:, None]*(D*q-(M*np.minimum(lf, .6)*.40+A(0, 0, cai))*q*q)+of*f(clump)*np.where(ext, 1, .35)[:, None]*q**1.3+rng.normal(size=(n, 3))*(l*.04)[:, None]*q*q
    X = X.astype(np.float32); piso = .0004+.0012*q[1:, :, 0]
    if pele_: 
        for _ in range(2): d = pele_(X[1:].reshape(-1, 3)).reshape(pts-1, n); X[1:] += M*np.maximum(piso-d, 0)[..., None]
    ok = l > 6e-4; X, P, l, ext, ci, q_ = X[:, ok], P[ok], l[ok], ext[ok], ci[ok], q; n = len(P); C = cor(P)*(1+.10*noise(P, 40)+rng.normal(size=n)*.08+(rng.random(len(cc))[ci]-.5)*.60)[:, None]; R = (np.float32(np.where(ext, rng.uniform(.000115, .000150, n), rng.uniform(.000090, .000110, n)))*raio_)*np.maximum(1-q[:, :, 0]**1.7, .06); return dict(X=X, R=R, C0=C*(.62+.26*(P[:, 2] < .775)*(P[:, 2] > .69))[:, None], C1=np.clip(C*np.where(ext, 1.42, 1.05)[:, None]+.012, 0, 1), P=P)
def poda(f, proibido, dentro=False):                             # fio que entra em olho, oculos, roupa ou nariz encurta; se ainda entra, sai
    X, n = f['X'], f['X'].shape[1]; m = len(X); q = np.linspace(0, 1, m); vivo = np.ones(n, bool); alvo = np.arange(n); Y = X.copy()
    if dentro: nasce = proibido(X[0]) < 0; alvo = alvo[~nasce]; vivo[nasce] = proibido(X[-1][nasce]) > -.004   # raiz escondida na roupa: fica se a ponta aparece
    for k in (1, .7, .45, .25, 0):
        ruim = (proibido(Y[1:, alvo].reshape(-1, 3)) < .0006).reshape(m-1, -1).any(0); alvo = alvo[ruim]
        if not len(alvo): break
        if k == 0: vivo[alvo] = False; break
        t = q*k*(m-1); a = np.minimum(t.astype(int), m-2); w = np.float32(t-a)[:, None, None]; Y[:, alvo] = X[a][:, alvo]*(1-w)+X[a+1][:, alvo]*w
    return dict({k: v[:, vivo] if k in 'XR' else v[vivo] for k, v in f.items()}, X=Y[:, vivo])
FORCA = 1.7                                        # o sombreador de cabelo da Unreal clareia e esfria: o fio sai mais escuro, mais saturado e mais quente
def satura(c, p): m = c.mean(-1, keepdims=True)+1e-6; r = (c/m)**p; return r/r.mean(-1, keepdims=True)*m
def para_unreal(c): return np.clip(satura(np.maximum(c, 1e-4), FORCA)*A(.47, .42, .34), 0, 1)
def de_unreal(c): return satura(np.maximum(c, 1e-5)/A(.47, .42, .34), 1/FORCA)      # a previa desfaz a mesma conta
def grava_pelo(arq, L):                            # centimetros, espaco da malha na Unreal: (x, -y, z)
    n = [f['X'].shape[1] for f in L]; pt = np.concatenate([np.full(k, len(f['X']), '<i4') for k, f in zip(n, L)]); K = lambda f: np.concatenate([f['X']*A(100, -100, 100), f['R'][..., None]*100], 2).transpose(1, 0, 2).reshape(-1, 4)
    with open(arq, 'wb') as o: o.write(b'PELO1\0\0\0'); np.array([len(pt), pt.sum()], '<i4').tofile(o); pt.tofile(o); np.concatenate([K(f) for f in L]).astype('<f4').tofile(o); np.concatenate([np.c_[para_unreal(f['C0']), para_unreal(f['C1'])] for f in L]).astype('<f4').tofile(o)
    print(arq, 'fios', len(pt), 'pontos', pt.sum())
def le_pelo(arq):
    b = open(arq, 'rb').read(); assert b[:8] == b'PELO1\0\0\0'; n, m = np.frombuffer(b, '<i4', 2, 8); pt = np.frombuffer(b, '<i4', n, 16); K = np.frombuffer(b, '<f4', 4*m, 16+4*n).reshape(-1, 4); C = np.frombuffer(b, '<f4', 6*n, 16+4*n+16*m).reshape(-1, 6); assert len(b) == 16+4*n+16*m+24*n and pt.sum() == m and np.isfinite(K).all(); return pt, K, C
# ---------------------------------------------------------------- roupa
SH = A(.115, -.018, .616); LS = .196; SX = un(A(.212, .008, .42)-SH); YT = -.055   # ombro, comprimento da manga, eixo do braco, centro do tronco
def haste():                                       # rente ao lado da cabeca, por fora do pelo curto
    x = np.linspace(.08, .19, 400, dtype=np.float32); o = []
    for y, z in ((-.080, .853), (-.045, .853), (-.010, .852), (.022, .848), (.046, .836)): d = cranio(np.stack([x, 0*x+y, 0*x+z], 1)); o.append((max(float(x[np.argmax(d > 0)])+.0125, .150 if y < -.06 else 0), y, z))
    return o
def oculos_():
    """armacao redonda: aros, ponte, hastes"""
    cx, cz, R = J['len']; yl = YL; o = []; T = np.linspace(0, 2*np.pi, 73)[:-1]; y = lambda x: yl+.10*np.maximum(x-.02, 0)
    for r0, prof, k in ((.0046, .0056, 1.),):
        f = np.linspace(0, 2*np.pi, 13)[:-1]; P = np.stack([np.stack([cx+(R+r0*np.cos(a))*np.cos(T), y(cx+R*np.cos(T))+prof*np.sin(a), cz+(R+r0*np.cos(a))*np.sin(T)], 1) for a in f]); V, F = grade(np.concatenate([P, P[:1]])); o.append((V, F))
    e = cx+R; h = A(.153, -.120, .852); o.append(tube([(e-.002, y(e), cz+.008), (.139, y(e)+.008, .850), tuple(h)], [.0052, .0056, .0060], 10)); o.append(box_mesh(tuple(h), (.0064, .0085, .0068))); o.append(tube([tuple(h)]+haste(), [.0062, .0060, .0058, .0056, .0054, .0042], 10))
    V, F = join([(v*A(s, 1, 1), f if s > 0 else f[:, ::-1]) for v, f in o for s in (1, -1)]+[tube([(-.019, y(.019), cz+.006), (-.010, yl-.008, cz+.013), (.010, yl-.008, cz+.013), (.019, y(.019), cz+.006)], .0044, 10)]); return V, F
PALMA = un(A(-.489, .873, 0)[None])[0]             # para onde a palma da mao E olha, parada: para dentro e para tras
def almofadas(q):                                  # uma grande de tres gomos, uma na base e uma na ponta de cada dedo
    c = A(.243, -.032, .284)+PALMA*.0185; l = A(.873, .489, 0); d = np.minimum(np.minimum(sph(q, c+A(0, 0, .010), .0105), sph(q, c+l*.010-A(0, 0, .004), .0095)), sph(q, c-l*.010-A(0, 0, .004), .0095))
    for k in range(4): x, y = .226+.0125*k, -.046+.007*k; d = np.minimum(d, np.minimum(sph(q, A(x+.001, y-.007, .217+abs(k-1.4)*.005)+PALMA*.0028, .0066), sph(q, A(x+.0015, y-.003, .256)+PALMA*.0052, .0074)))
    return np.minimum(d, sph(q, A(.206, -.066, .260)+PALMA*.0030, .0070))
def pata0(q):
    d = G.mao0(q)
    for k in range(4): x, y = .226+.0125*k, -.046+.007*k; d = smin(d, np.minimum(sph(q, A(x+.003, y-.0115, .240)-PALMA*.0010, .0088), sph(q, A(x+.0006, y-.0015, .266)-PALMA*.0030, .0098)), .004)
    d = smin(d, almofadas(q), .0022); return d+.0007*np.sin(q[..., 2]*900)*sm(.262, .250, q[..., 2])*sm(.0, -.004, (q-A(.243, -.045, 0))@PALMA)
def pata(p): return pata0(mir(p))
def cor_pata(V): m = S_(J.get('MAO', J['PR'])); c = mix(m*.75, m*1.6, sm(-1, 1.5, noise(V, 34))); return mix(c, S_('7a544a')*(1+.12*noise(V, 90))[:, None], sm(.0016, -.0006, almofadas(mir(V))))
CM = (0, .087, .508)
def mochilinha(p):                                 # bolsa de couro de canto redondo, bolsos dos lados, aba e lingueta
    q = mir(p); x, y, z = CM; d = box(p, CM, (.084, .050, .098), .044); d = smin(d, box(q, (.088, y+.004, z-.035), (.016, .032, .045), .014), .006); aba_ = smax(box(p, (0, y+.005, z+.012), (.090, .055, .096), .048), (z-.022+.010*np.cos(p[..., 0]*34))-p[..., 2], .004); d = np.minimum(d, smax(aba_, -(p[..., 1]-y+.02), .004))
    return smin(np.minimum(d, box(p, (0, y+.060, z-.020), (.0125, .0045, .048), .003)), path(p, [(-.02, y-.01, z+.098), (0, y-.01, z+.118), (.02, y-.01, z+.098)], [.005]*3), .003)
def miolo(q): t = (q-SH)@SX; return smax(cone(q, SH-SX*.01, SH+SX*LS, .050*J['manga'], .039*J['manga']), t-LS+.012, .002)
def torso(p): q = mir(p); d = cone(p, (0, YT, .600), (0, YT+.004, .400), .110, .145); d = smin(d, ell(p, (0, -.047, .405), (.156, .123, .085)), .05); return smin(d, ell(q, (.066, -.030, .612), (.060, .072, .044)), .04)
def bolso(p): x, z = np.abs(p[..., 0]), p[..., 2]; return np.maximum(x-.104+.55*np.maximum(z-.385, 0), np.abs(z-.388)-.052)
def tronco_(p):
    d = torso(p); x, y, z = np.moveaxis(p, -1, 0); d = d-.0009*noise(p*A(1, 1, .6), 8)*sm(.33, .38, z)-.0045*np.sin(z*110+np.abs(x)*34+noise(p, 6)*2)*sm(.42, .35, z)*sm(.315, .335, z); ax = np.abs(x); fr = y < -.06
    b = bolso(p); d = d-(.0070*sm(.003, -.003, b)-.0035*np.exp(-(b/.0028)**2))*fr; d = d+(0 if J.get('nome') == 'Chonky' else .004)*np.exp(-(x/.004)**2)*fr
    return smax(smax(d, .315-z, .008), -ell(p, (0, -.030, .725), (.066, .072, .085)), .010)
def manga(q):
    r = J['manga']; t = (q-SH)@SX; d = cone(q, SH-SX*.01, SH+SX*(LS+.01), .051*r, .041*r); d = d-.0036*sm(.05, .13, t)*np.sin(t*105+noise(q, 7)*3.0+q[..., 1]*38)-.0008*noise(q, 11); d = smax(d, t-LS, .006); return smax(d, -cone(q, SH+SX*(LS-.012), SH+SX*.3, .0345, .0345), .004)
CAPUZ = [(0, -.160, .640), (.050, -.142, .660), (.098, -.085, .682), (.108, -.015, .692), (.082, .036, .690), (0, .058, .684)]
def capuz(p):                                      # rolo grosso no pescoco e o saco caido nas costas
    q = mir(p); d = path(q, CAPUZ, [.015, .022, .029, .032, .035, .037], .012); d = smin(d, ell(p, (0, .052, .655), (.098, .050, .046)), .025); d = smin(d, path(q, [(.06, -.120, .652), (.108, -.060, .660), (.100, .03, .652), (0, .092, .630)], [.012, .020, .026, .026], .01), .012); d = d+.0040*np.exp(-(q[..., 0]/.004)**2)*(p[..., 1] > .02)
    return smax(d-.0008*noise(p, 9), -ell(p, (0, -.035, .745), (.078, .082, .080)), .010)
def raio(f, th, z, o=(0, YT)):                   # ate onde a superficie vai na direcao th, na altura z
    r = np.linspace(0, .32, 700, dtype=np.float32); th, z = np.broadcast_arrays(np.atleast_1d(np.float32(th)), np.float32(z)); p = np.stack([o[0]+np.cos(th)[:, None]*r, o[1]+np.sin(th)[:, None]*r, np.repeat(z[:, None], len(r), 1)], -1).astype(np.float32); d = f(p) < 0; return r[len(r)-1-np.argmax(d[:, ::-1], 1)]
def grao(V, n=0): g = np.random.default_rng(len(V)).normal(size=(len(V), 3)); return g if n else g[:, 0]   # grao fino: um sorteio por vertice
def la(V, N): return un(N+.09*grao(V, 1)).astype(np.float32)
def grade(P, fecha=True):                          # P (linhas, colunas, 3) -> triangulos
    n, m = P.shape[:2]; i, j = np.meshgrid(np.arange(n-1), np.arange(m if fecha else m-1), indexing='ij'); k = (j+1) % m; a, b, c, d = i*m+j, i*m+k, (i+1)*m+k, (i+1)*m+j; return P.reshape(-1, 3).astype(np.float32), np.r_[np.stack([a, b, c], -1).reshape(-1, 3), np.stack([a, c, d], -1).reshape(-1, 3)].astype(np.int32)
def canelado(base, sobe_, fora, larg, gordo, nerv, prof=.0021):   # faixa de punho: base (m,3), eixo, direcao para fora por coluna
    m = len(base); s = np.linspace(0, 1, 9); e = np.r_[-.006, gordo*(.45+.55*np.sin(np.pi*np.clip(s[1:-1], .08, .92))), -.006]; c = np.cos(np.arange(m)*2*np.pi*nerv/m); P = np.stack([base+sobe_*larg*(a-.5)+fora*(g+prof*c*(g > 0))[:, None] for a, g in zip(s, e)]); V, F = grade(P); return V, F, np.tile(.80+.20*c, len(s))
def lona(pts, nor, larg, esp, redonda=False):                     # alca: fita grossa ao longo de um caminho
    from scipy.interpolate import CubicSpline
    t = np.linspace(0, len(pts)-1, 60); P, M = CubicSpline(range(len(pts)), pts)(t), un(CubicSpline(range(len(pts)), nor)(t)); T = un(np.gradient(P, axis=0)); S = un(np.cross(T, M)); a = [(-1, 0), (-1, .7), (-.82, 1), (-.7, .85), (.7, .85), (.82, 1), (1, .7), (1, 0)]; f = np.maximum(1-np.abs(2*t/t[-1]-1)**(9 if redonda else 400), .02)[:, None]**.5*(1 if redonda else 0)+(0 if redonda else 1); V, F = grade(np.stack([P+S*larg*f*u+M*esp*f*v for u, v in a], 1)); return V, F, np.tile([.8, 1.1, 1.35, .9, .9, 1.35, 1.1, .8], 60)
BC, BA = (0, .022, .858), (.151, .148, .160)
def aba_bone(p): return p[..., 2]-(.914-(p[..., 1]-.02)*.27)     # > 0 acima da barra
def arco_bone(p): return ell(p, (0, -.13, .936), (.056, .09, .046))
PIVO, GIROS = A(.135, 0, .925), (-12, -2, 9, 20)     # osso da orelha antes de crescer; giros em X que o encaixe do bone ja aceita (+ para tras)
def vao(p):                                        # por onde as orelhas saem: a orelha varrida pelos giros e puxada para fora
    d = np.full(p.shape[:-1], 9., np.float32); v = A(*[1, 0, 0])*np.sign(p[..., :1]); perto = (np.abs(p[..., 0]) > .04)&(p[..., 2] > .86); q0, v = p[perto], v[perto]; m = np.full(len(q0), 9., np.float32); pv = PIVO*np.concatenate([np.sign(q0[:, :1]), 0*q0[:, :1]+1, 0*q0[:, :1]+1], 1)
    for g in GIROS:
        for dx in (0, .02, .045): m = np.minimum(m, orelha((q0-v*dx-pv)@rot('x', -g)+pv))
    d[perto] = m; return d
def gomo(p): th = np.arctan2(p[..., 0], p[..., 1]-BC[1]); return np.abs((th+np.pi/6) % (np.pi/3)-np.pi/6)*np.hypot(p[..., 0], p[..., 1]-BC[1])   # distancia ate a costura dos seis gomos
ABA = rot('z', 26)                                 # a aba nao fica reta para tras: aponta para tras e para a direita dele
def bone_b(p):
    d = np.abs(ell(p, BC, BA))-.0036; ab = aba_bone(p); d = smax(d, -ab, .003); d = smax(d, -arco_bone(p), .003); d = np.minimum(d, ell(p, (0, .022, 1.0205), (.011, .011, .006)))
    st = smax(np.abs(ell(p, BC, tuple(k+.0028 for k in BA)))-.003, np.abs(ab-.008)-.008, .002); d = np.minimum(d, smax(st, -arco_bone(p), .003)); corte_ = .0055-vao(p)
    g = gomo(p); d = d+(.0020*np.exp(-(g/.0020)**2)-.0007*np.exp(-((g-.0060)/.0016)**2))*(ab > .018)
    q = (p-A(*BC))@ABA+A(*BC)-A(0, .140, .885); q = q@rot('x', -30); br = smax(ln(q[..., :2]*A(.96, .84))-.120, np.abs(q[..., 2]+4.6*q[..., 0]**2)-.0050, .003); br = smax(br, -q[..., 1], .004); k = br < .02; br[k] = smax(br[k], .0022-cranio(p[k]), .002); return smax(smin(d, br, .006), corte_, .004)   # a raiz da aba nao entra na cabeca
# fones no pescoco: arco por tras da nuca em volta do capuz, conchas deitadas na gola
def veste_fones():
    pano = lambda p: np.minimum(np.minimum(capuz(p), tronco_(p)), manga(mir(p))); n = un(A(.42, -.62, .66)); a = un(np.cross(n, A(0, 0, 1))[None])[0]; b = np.cross(n, a); t = np.linspace(0, 2*np.pi, 25)[:-1]; disco = np.concatenate([k*.050*(np.cos(t)[:, None]*a+np.sin(t)[:, None]*b) for k in (.35, .7, 1)])
    # nuvem da cabeca (ja no tamanho final) nas poses que a gola tem de aguentar
    g_ = np.stack(np.meshgrid(np.linspace(-.17, .17, 60), np.linspace(-.24, .16, 70), np.linspace(.64, .86, 50), indexing='ij'), -1).reshape(-1, 3).astype(np.float32); g_ = g_[np.abs(cranio(g_)) < .004]; k = GV.CAB*J.get('cab', 1); h0 = A(0, .02, .67); U = (g_-h0)*k; U = U[(g_[:, 2] > .70)]
    nuvem = cKDTree(np.concatenate([U@(rot('z', y)@rot('x', x)).T+h0 for y in (0, 30, 60, -30, -60) for x in (-12, 0, 12, 22)]+[U@(rot('z', y)@rot('x', 27)).T+h0 for y in (0, 30, -30)])); melhor = None
    for x0 in (.115, .130, .145):
        for y0 in (-.150, -.120, -.090, -.060):
            for z0 in (.640, .620, .600, .580, .560):
                c = A(x0, y0, z0); passo = 0
                while pano((c+disco).astype(np.float32)).min() < .0005 and passo < 120: c = c+n*.001; passo += 1
                folga = nuvem.query(np.concatenate([(c+n*h+disco) for h in (.01, .037)]))[0].min()
                nota = min(folga, .011)+.05*c[2]          # a mais alta que ainda deixa 1 cm
                if melhor is None or nota > melhor[2]: melhor = folga, c, nota
    c = melhor[1]; pts = []
    for az, z in ((-30, .640), (-6, .650), (22, .654), (52, .654), (90, .652)):   # azimute em volta do pescoco: 90 = nuca; o arco repousa por fora do capuz
        d = A(np.cos(np.radians(az)), np.sin(np.radians(az)), 0); k = .06; o = A(0, -.03, z)
        while pano((o+d*k)[None].astype(np.float32))[0] < .0095 or (np.array([pano((o+d*(k+e))[None].astype(np.float32))[0] for e in (.01, .02, .03)]) < .0095).any(): k += .001
        pts.append(o+d*k)
    J['fo'] = c, n, [c+n*.018+A(.010, .044, .004)]+pts; print('fones: centro da concha', c.round(3), 'folga da concha a cabeca virada/abaixada %.1f cm' % (100*melhor[0]))
def fones_(p):
    c, n, pts = J['fo']; q = mir(p)-c; h = q@n; r = np.sqrt(np.maximum((q*q).sum(-1)-h*h, 0)); return np.minimum(smax(r-.052, np.abs(h-.0185)-.0185, .006), path(mir(p), pts, [.0085]*len(pts)))
# ---------------------------------------------------------------- montagem
def tronco(gordo):                                 # barriga ou magreza em volta da coluna; os bracos acompanham de lado
    def f(V):
        V = V.copy(); x, y, z = V.T; b = sm(.04, .23, z)*sm(.66, .50, z)*(.60+.40*sm(.24, .33, z)); c = sm(.70, .60, z)*sm(.10, .2, z); V[:, 0] += np.sign(x)*np.minimum(np.abs(x), .15)*gordo*b*c; V[:, 1] += np.clip(y-.02, -.17, .17)*gordo*1.15*b*c; return V
    return f
def frente(f, x, z, y0=-.33, y1=.05): y = np.linspace(y0, y1, 900, dtype=np.float32); x, z = np.broadcast_arrays(np.atleast_1d(np.float32(x)), np.float32(z)); p = np.stack([np.repeat(x[:, None], 900, 1), np.broadcast_to(y, (len(x), 900)), np.repeat(z[:, None], 900, 1)], -1); d = f(p) < 0; return np.where(d.any(1), y[np.argmax(d, 1)], 9.)
def cria(nome, q=1.5, frac=1., nu=False):          # nu: sem roupa nem acessorio, para conferir se o bicho se reconhece so pelo pelo
    J.clear(); J.update(BICHOS[nome], nome=nome, nu=nu); J.update(oculos=J.get('oculos') and not nu); G.TP = J.get('cauda', GV.RABO); G.TR = [r*J.get('tr', 1.) for r in (.040, .076, .101, .105, .088, .038)]; G._TC = None; rng = np.random.default_rng(1); B0 = GV.ossos_(); ix = {n: i for i, n in enumerate(B0)}; q /= 1.5; c, W, T, FI = Cena(), [], [], []
    J['yc'] = 0.; J['yc'] = float(frente(cranio, J['boca'][0]*.97, zm(J['boca'][0]*.97))[0]); CI, CC, BR, PR = (S_(J[k]) for k in ('CI', 'CC', 'BR', 'PR'))
    def so(n, k): w = np.zeros((n, len(ix)), np.float32); w[:, ix[k]] = 1; return w
    def poe(n, V, F, cor, mat, w, N=None, onde='corpo'):
        F = np.asarray(F); X = V[F]-V.mean(0); cr = np.cross(X[:, 1]-X[:, 0], X[:, 2]-X[:, 0]); k = ((cr*(X.sum(1) if N is None else np.asarray(N)[F].sum(1))).sum(1))
        if (k.sum() if N is None else (k > 0).mean()-.5) < 0: F = F[:, ::-1]; k = -k
        N = normals(V, F) if N is None else N; m = ((np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]])*N[F].sum(1)).sum(1) > -1e-12).mean(); assert m > .9, 'avesso: %s %.2f' % (n, m); c.add(n, V, F, cor, mat, N); W.append(so(len(V), w) if isinstance(w, str) else w); T.append(onde)
    def lados(V, F): return [(s, n, V*A(s, 1, 1), F if s > 0 else F[:, ::-1]) for s, n in ((1, 'E'), (-1, 'D'))]
    def pelo(f, onde): FI.append((f, onde))
    pr = lambda V, baixo=False: GV.rosto_(V, B0, J, orelha, mandibula(V) if baixo else None)
    # cabeca e mandibula: duas pecas que se encostam na linha do sorriso
    b, za, zb = J['boca']; fino = [(2, za-.006, zb+.006,   .0016), (2, EZ-.05, EZ+.05, .0034)]; pele_ = []
    for n, bx, lo, hi in (('Cabeca', False, (-.25, -.27, .585), (.25, .175, 1.10)), ('Mandibula', True, (-.11, -.27, .655), (.11, -.0, zb+.02))):
        V, F = malha(rosto(bx), lo, hi, .0042*q if not bx else .0036*q, fino); V, F = enxuga(*corta(V, F, lambda V: (V[:, 2] < .60)|(cranio(V) < -.03)&(V[:, 1] > -.03)), 14000 if bx else 80000); fund = cranio(V) < -.0022; V = V.copy(); lb = (np.abs(V[:, 2]-zm(V[:, 0])) < .0024)&(mandibula(V) < .97); V[lb, 2] = zm(V[lb, 0])
        N = grad(rosto(bx), V, 1.2e-3); C = cor_rosto(V)*.92; o = mir(V)-A(*G.EYE); olho = fund&(ln(o) < J['re']+.012); C[fund&(mandibula(V) < .90)&(V[:, 2] > zm(V[:, 0])-.024)] = S_('4a1a1e'); C[olho] = S_('0d0909')
        C = mix(C, S_('120b0a'), sm(1.07, 1.01, abertura(o))*(o[:, 1] < -.01)); lab = lb; C = np.where((lab&~fund&(np.abs(V[:, 0]) < b*.99)&(V[:, 1] < J['yc']+.012))[:, None], S_('4a2c24'), C); w = pr(V, bx); poe(n, V, F, C, 'pele', w, N, 'cabeca'); pele_.append((V, F, N, bx))
    def sem(p):
        o = mir(p)-A(*G.EYE); f = (cranio(p) < -.0015)|((abertura(o) < 1.08)&(o[:, 1] < 0))|((np.abs(p[:, 2]-zm(p[:, 0])) < .0022)&(np.abs(p[:, 0]) < b)&(p[:, 1] < J['yc']+.01))|(ln((p-A(0, J['nar'][0]-.002, J['nar'][1]))/A(.027, .024, .022)/J['nar'][2]) < 1)|(p[:, 2] < .612)
        f = f|(corte(p) < .0024)
        return f if nu or nome not in COM_BONE else f|((ell(p, BC, BA) < .012)&(aba_bone(p) > -.004)&~((arco_bone(p) < -.003)&(p[:, 1] < 0))&(orelha(p) > .004)&(vao(p) > .0015))
    def Lr(p):                                      # metros antes de crescer: focinho 2 mm, testa 5, bochecha ate 26, topete
        x, y, z = mir(p).T; yn = J['nar'][0]; l = .0024+.0052*sm(yn+.05, -.055, y)+.0140*sm(-.02, .07, y); r = sm(.070, .150, x)*sm(.880, .82, z)*sm(.70, .735, z); l = l+.0270*r+.012*sm(.755, .715, z)*sm(-.13, -.05, y); D = abertura(mir(p)-A(*G.EYE)); l = l*np.where(y < 0, .40+.60*sm(1.1, 1.9, D), 1)
        b, yy, v = concha(p); e = sm(.012, .004, orelha(p))*sm(.0, .02, v); l = mix(l[:, None], np.where(yy < 0, .0060+.0110*sm(-.024, -.004, b)+.012*sm(.05, .01, v), .0110)[:, None], e)[:, 0]; l = np.where(fenda(p) < .012, np.minimum(l, .0035), l); l = l+.030*e*sm(.78, .90, v/J['ore'][3]) if J.get('pincel') else l; return (l+J.get('topete', 0)*sm(.078, .015, x)*sm(.915, .950, z)*sm(.09, .04, y)*sm(-.13, -.08, y))*~sem(p)
    def Fr(p, n):
        x = np.abs(p[:, 0]); s = np.sign(p[:, 0]); d = p-A(0, J['nar'][0]-.03, J['nar'][1]+.01); f = un(d*A(1.2, 1, .75)); lat = sm(.06, .13, x)*sm(.90, .85, p[:, 2]); f = f+np.stack([s*1.5, .10+0*x, -.62+0*x], 1)*lat[:, None]; baixo = sm(.765, .74, p[:, 2])*sm(-.17, -.11, p[:, 1]); f = f+A(0, .3, -1.2)*baixo[:, None]
        b, yy, v = concha(p); e = (sm(.012, .004, orelha(p))*sm(.0, .02, v))[:, None]; tp = (sm(.08, .03, x)*sm(.92, .95, p[:, 2]))[:, None]*bool(J.get('topete')); f = f*(1-tp)+A(0, -.25, 1.2)*tp; cima = np.where(folhas(p)[2][:, None], A(0, -.41, -.91), A(0, 0, 1)); return f*(1-e)+e*(cima+np.stack([s*np.where(yy < 0, -.25+1.2*sm(-.02, 0, b), .3), 0*x, 0*x], 1))
    def leque(p):                                   # bochecha abre para o lado e para baixo; nuca para tras e para baixo
        x, y, z = mir(p).T; s = np.sign(p[:, 0]); w = ruf(p)*.85; g = np.clip((z-.800)/.05, -1, 1); n = sm(.03, .10, y)*sm(.93, .88, z)*.55*(1-w); d = np.stack([s*(1.+0*x), .38+0*x, -.24+.30*g], 1)*w[:, None]+np.stack([.35*p[:, 0]/.1, 0*x+1, 0*x-.22], 1)*n[:, None]; return (w+n)*(orelha(p) > .010), un(d+1e-6)
    ruf = lambda p: sm(.075, .150, np.abs(p[:, 0]))*sm(.880, .82, p[:, 2])*(orelha(p) > .01); tufo_ = lambda p: sm(.075, .020, np.abs(p[:, 0]))*sm(.915, .950, p[:, 2])*sm(.09, .04, p[:, 1])*sm(-.13, -.08, p[:, 1])*bool(J.get('topete')); dens = lambda p: (.75+.6*sm(.04, -.04, p[:, 1])+.8*ruf(p))*~sem(p)
    if J.get('oculos'):
        V, F = oculos_(); poe('Oculos', V, F, S_('17130f'), 'plastico', 'oculos', None, 'cabeca')
    HA = [(.153, -.120, .852)]+(haste() if J.get('oculos') else [])
    def longe(p):                                  # olho, nariz e armacao, no espaco da cabeca antes de crescer
        q = mir(p); o = q-A(*G.EYE); d = np.where(o[:, 1] < -.01, (abertura(o)-1.02)*.03, 1); d = np.minimum(d, (ln((p-A(0, J['nar'][0], J['nar'][1]))/A(.0275, .024, .0225)/J['nar'][2])-1)*.02)
        if J.get('oculos'): d = np.minimum(d, np.minimum(aro(q)-.0090, path(q, HA, [.0088]*len(HA))))
        d = np.minimum(d, corte(p)-.0016)
        if not nu and nome in COM_BONE:
            e = ell(p, BC, BA); d = np.where((e > -.006)&(e < .008)&(aba_bone(p) > .002)&(arco_bone(p) > .004)&(orelha(p) > .004)&(vao(p) > .004), -1, np.minimum(d, bone_b(p)-.0010)); v = orelha.v(p); k = (v > .010)&(np.abs(ell(p, BC, BA)) < .05); q = p[k]; pv = PIVO*np.stack([np.sign(q[:, 0]), 0*q[:, 0]+1, 0*q[:, 0]+1], 1); w = sm(.010, .045, v[k])[:, None]
            for g in (-12, 20): d[k] = np.minimum(d[k], bone_b((q+w*((q-pv)@rot('x', g)+pv-q)).astype(np.float32))-.0010)   # o fio da orelha tambem nao entra quando ela gira
        return d
    if J.get('fones') and not nu: veste_fones()
    so_pano = lambda p: np.minimum(np.minimum(tronco_(p), capuz(p)), np.minimum(cone(mir(p), SH-SX*.01, SH+SX*(LS+.010), .055*J['manga'], .054*J['manga']), np.maximum(torso(p)-.011, np.abs(p[:, 2]-.321)-.024)))
    pano_ = (lambda p: np.full(len(p), 9.)) if nu else (lambda p: np.minimum(so_pano(p), fones_(p)-.001)) if J.get('fones') else so_pano
    for (V, F, N, bx), n in zip(pele_, (int(80000*frac), int(15000*frac))): pelo(poda(fios(rng, V, F, N, n, dens, Lr, Fr, cor_rosto, lambda p: .24+.62*ruf(p)+.38*sm(-.01, .08, p[:, 1])+1.4*tufo_(p)+.25*(orelha(p) < .008), lambda p: np.minimum(.38+.45*ruf(p)+.3*sm(.0, .08, p[:, 1])+.5*tufo_(p), .88), cranio, 8, livre=leque, solta=lambda p: .07+J.get('arrepio', 0)*tufo_(p)), longe), 'cabeca')
    # olhos
    ra, ci, cb, cc_ = J['iris']; ai = np.degrees(np.arcsin(ra/J['re'])); nt = 128; t = np.linspace(0, 2*np.pi, nt, endpoint=False)
    # cada cor e um anel solto, de cor quase lisa, lado a lado com o vizinho: a reducao de LOD nao mistura as cores nem cruza uma camada na outra. Um fundo escuro por dentro tapa as frestas
    def calota(r0, r1, n, alt): a = np.radians(np.linspace(r0, r1, n))[:, None]; b = np.stack([np.sin(a)*np.cos(t), -np.cos(a)+0*t, np.sin(a)*np.sin(t)], -1); b[0] = b[0] if r0 else b[0]*0+A(0, -1, 0); V, F = grade(b*(J['re']+alt)); return V, F, np.repeat(np.degrees(a[:, 0])/ai, nt), np.tile(t, n)
    camadas = []; V, F, r_, tt = calota(0, ai*1.15, 6, -.0016); camadas.append((V, F, S_(cb)*np.ones_like(V))); V, F, r_, tt = calota(ai*.985, 112, 26, 0); camadas.append((V, F, mix(S_('ece3d8')*np.ones_like(V), S_('5c4540'), sm(1.05, 2.45, r_)*.92)))
    V, F, r_, tt = calota(ai*.815, ai, 4, .0001); camadas.append((V, F, S_(cb)*np.ones_like(V)))
    V, F, r_, tt = calota(ai*.49, ai*.83, 7, .0002); raios = np.interp(tt/(2*np.pi)*64 % 64, np.arange(65), np.r_[np.random.default_rng(4).random(64), .5]); camadas.append((V, F, mix(S_(ci)*np.ones_like(V), S_(cc_), sm(.84, .56, r_)*(.35+.40*raios)*(.75-.25*np.sin(tt)))))
    V, F, r_, tt = calota(0, ai*.50, 7, .0003); camadas.append((V, F, S_('050304')*np.ones_like(V)))
    for s, n in ((1, 'E'), (-1, 'D')):
        O = A(EX*s, EY, EZ); R = rot('z', -3*s)
        for V, F, K in camadas: v = V@R.T; poe('Olho'+n, v+O, F, K, 'olho', 'olho'+n, un(v), 'cabeca')
    # contorno do olho: anel liso que esconde o recorte da pele
    th = np.linspace(0, 2*np.pi, 161)[:-1]; ab, zc = J['ab'], J['cz']; linha = []
    for esc_, prof in ((.930, -.0030), (.950, .0006), (.975, .0016), (1., None), (1.030, None), (1.065, None), (1.10, None)):
        x, z = ab[0]*esc_*np.cos(th), ab[1]*esc_*np.sin(th)+zc; fr_ = frente(cranio, EX+x, EZ+z)-EY; y = -np.sqrt(np.maximum((J['re']+(prof or 0))**2-x*x-z*z, 1e-6)) if prof is not None else fr_-{1.: .0004, 1.030: .0009, 1.065: .0004, 1.10: -.0022}[esc_]; linha.append(np.stack([x, y, z], 1))
    m_ = (linha[2][:, 1]+linha[3][:, 1])/2; linha.insert(3, np.stack([(linha[2][:, 0]+linha[3][:, 0])/2, m_-.0006, (linha[2][:, 2]+linha[3][:, 2])/2], 1)); V, F = grade(np.stack(linha)); k = np.repeat(np.arange(8), 160); Kb = mix(S_('0c0807')*np.ones((len(V), 3)), cor_rosto((V+A(*G.EYE)).astype(np.float32))*.9, sm(3.4, 6.5, k)); Nb = normals(V, F); Nb = Nb*np.sign((Nb*un(V)).sum(1).mean())
    for s, n, v, f in lados(V, F): poe('Borda'+n, v+A(EX*s, EY, EZ), f, Kb, 'pele', 'cabeca', Nb*A(s, 1, 1), 'cabeca')
    # palpebra de cima: casca que gira em X no centro do olho
    Rl = J['re']+.0012; u = np.sin(np.linspace(-1, 1, 81)*np.pi/2*.93)*Rl; h0, inc, cur = J['lid']; rr = np.sqrt(Rl**2-u**2); z0 = h0+inc*u-cur*u*u; f0 = np.arcsin(np.clip(z0/rr, -.95, .95)); linhas = [(-.0009, -.4), (.0006, -1.3), (.0009, .2), (.0007, 1.8), (.0001, 2.8), (0, 5), (0, 9), (.0002, 14)]+[(0, k) for k in range(20, 127, 6)]
    P = np.stack([np.stack([u, -(rr+e)*np.cos(f0+np.radians(g)), (rr+e)*np.sin(f0+np.radians(g))], -1) for e, g in linhas]); V, F = grade(P, False); nu_ = len(u); gr = np.repeat([g for _, g in linhas], nu_); em_volta = cor_rosto((P[0]*A(1.12, 1, 0)+A(EX, EY-.004, EZ+J['cz']+J['ab'][1]*1.18)).astype(np.float32)); em_volta = np.tile(mix(em_volta, mix(PR, CI, .22), .85), (len(linhas), 1)); Kl = mix(S_('0c0807')*np.ones((len(V), 3)), em_volta, sm(1.6, 4.5, gr)); FE = J['fecha'] = float(np.degrees(f0[nu_//2]+np.arcsin((J['ab'][1]-J['cz'])/Rl)))
    for s, n, v, f in lados(V, F[:, ::-1]): poe('Palpebra'+n, v+A(EX*s, EY, EZ), f, Kl, 'pele', 'palp'+n, un(v), 'cabeca')
    Fl = F[:, ::-1]; so_ = (gr[Fl].min(1) > 3)&(gr[Fl].max(1) < 88)&(np.abs(V[Fl][:, :, 0]).max(1) < Rl*.93)
    for s, n, v, f in lados(V, Fl[so_]):          # rente: por dentro da pele quando o olho esta aberto
        o = A(EX*s, EY, EZ); q_ = fios(rng, v, f, un(v), int(2600*frac), lambda p: 1+0*p[:, 0], .0042, lambda p, k, s=s: np.stack([.5*s+0*p[:, 0], 0*p[:, 0], 0*p[:, 0]+.8], 1), lambda p: em_volta[np.abs(u[None]-p[:, :1]*s).argmin(1)], .16, .2, None, 5, solta=.12, raio_=.8); q_['X'] = q_['X']+o; q_['P'] = q_['P']+o; pelo(q_, 'cabeca')
    if J.get('cilios'):
        for s in (1, -1):                         # cilios: fios curvos que nascem na borda e abrem para fora
            for k in np.linspace(.12, .93, 26)+rng.normal(size=26)*.008:
                i = int(np.argmin(np.abs(u-k*Rl))); o = P[2, i]; L = .0075+.0085*k**1.5; g = np.linspace(0, 1, 7)[:, None]; d0, d1 = un(A(.25+.7*k, -.95, .10)), un(A(.35+.9*k, -.25, .95)); X = o+L*(d0*g*(1-g*.5)+d1*g*g*.75); X = (X*A(s, 1, 1)+A(EX*s, EY, EZ))[:, None].astype(np.float32)
                pelo(dict(X=X, R=.00026*np.maximum(1-g**1.6, .06), C0=S_('0a0706')[None], C1=S_('0a0706')[None], P=X[0]), 'cabeca')
    # sobrancelha: tufo proprio, com a mesma regra de peso da pele de baixo
    sx, sz = np.array(J['sob']).T; t = np.linspace(0, 1, 26); from scipy.interpolate import CubicSpline as CS
    x, z = CS(np.linspace(0, 1, 4), sx)(t), CS(np.linspace(0, 1, 4), sz)(t); y = frente(cranio, x, z); rs = J['sob_r']*np.sin(np.pi*np.clip(t*.86+.10, 0, 1))**.6+.0006; Vb, Fb = tube(np.stack([x, y+rs*.45, z], 1), rs, 8); eixo = CS(t, np.stack([x, y, z], 1)); Nb = normals(Vb, Fb); sc = S_(J['sob_cor'])
    tan = lambda p, n: eixo(np.clip((np.abs(p[:, 0])-sx[0])/(sx[-1]-sx[0]), 0, 1), 1)*A(1, 1, 1)+A(0, 0, .012)
    for s, n, v, f in lados(Vb, Fb):
        f = f[corte(v[f].mean(1)) > .0046]; poe('Sobrancelha'+n, v, f, sc*.8, 'pele', pr(v), Nb*A(s, 1, 1), 'cabeca'); pelo(poda(fios(rng, v, f, Nb*A(s, 1, 1), int(800*frac), lambda p: 1+0*p[:, 0], .0085, lambda p, k: tan(p, k)*A(s, 1, 1), lambda p: sc+0*p, .30, .3, None, 5), longe), 'cabeca')
    # nariz, dentes, lingua, bigodes
    yn, zn, tn = J['nar']; V, F = sculpt(G.nariz, (-.04, -.28, .78), (.04, -.2, .84), .0017); V, F = enxuga(V, F, 2600); V = (V-A(0, -.243, .811))*A(tn, tn, tn*.94)+A(0, yn, zn); N = normals(V, F); poe('Nariz', V, F, mix(S_('17110f')*np.ones_like(V), S_('8a807c'), sm(.80, .97, N@un(A(-.25, -.62, .74)))*.75), 'nariz', 'cabeca', N, 'cabeca')
    xs = np.linspace(-.42, .42, 9)*b; ys = frente(cranio, xs, zm(xs))+.0125+.012*(xs/xs[-1])**2
    fil = lambda p: smax(np.abs(p[..., 1]-np.interp(p[..., 0], xs, ys))-.0028, smax(np.abs(p[..., 2]-zm(p[..., 0])+.0012)-.0040, np.abs(p[..., 0])-.36*b, .004), .0028)
    if J.get('banguela'): cheio = fil; fil = lambda p: smax(cheio(p), J['banguela']-np.abs(p[..., 0]), .002)
    V, F = sculpt(fil, (-.5*b, ys.min()-.01, za-.022), (.5*b, ys.max()+.012, zb+.016), .0015); V, F = enxuga(V, F, 1500); poe('DentesCima', V, F, S_('eee2cc'), 'dente', pr(V, False), None, 'cabeca')
    V, F = sculpt(lambda p: ell(p, (0, yn+.074, za-.0135), (.030, .054, .0095))+.0022*np.exp(-(p[..., 0]/.0035)**2), (-.05, yn, za-.04), (.05, yn+.16, za+.01), .0035); V, F = enxuga(V, F, 900); poe('Lingua', V, F, S_('c98488'), 'boca', pr(V, True), None, 'cabeca')
    if J.get('lingua'): yl = float(frente(cranio, 0., za-.003)[0]); V, F = sculpt(lambda p: ell(p, (0, yl+.003, za-.0060), (.0145, .0115, .0072)), (-.03, yl-.02, za-.02), (.03, yl+.03, za+.01), .0018); V, F = enxuga(V, F, 500); poe('PontaLingua', V, F, S_('d98f90'), 'boca', pr(V, True), None, 'cabeca')
    for s in (-1, 1):                              # bigodes: poucos e finos
        for i in range(6): x0 = .026+.006*(i % 3); z_ = zn-.018-.008*(i//3); p0 = A(s*x0, float(frente(cranio, x0, z_)[0])+.0005, z_); d = un(A(s, .15+.15*(i % 3), .06-.16*(i//3)+rng.normal()*.05)); L = rng.uniform(.045, .070); k = np.linspace(0, 1, 8)[:, None]; pelo(dict(X=(p0+d*L*k+A(0, 0, -.018)*k*k)[:, None].astype(np.float32), R=.00016*np.maximum(1-k**2, .08), C0=S_('8a7a70')[None], C1=S_('f0e6dc')[None], P=p0[None]), 'cabeca')
    # corpo, maos, pes, rabo
    ponta_ = lambda V: (mir(V)-SH)@SX
    tapa = (lambda V, d=0: np.zeros(len(V), bool)) if nu else lambda V, d=0: (V[:, 2] > .350+d)&((np.abs(V[:, 0]) < .165)|(ponta_(V) < LS-.040-d))
    def corpo_(p):
        q = mir(p); g = J.get('perna', 1.); d = ell(p, (0, -.036, .315), (.128, .106, .078)); d = smin(d, cone(q, (.080, -.042, .250), (.104, -.026, .160), .083*g, .058*g), .04); d = smin(d, cone(q, (.108, -.022, .165), (.139, .006, .055), .053*g, .032*g), .03)
        d = smin(d, ell(q, (.143, -.034, .025), (.052, .076, .026)), .025)
        for k, y in zip((-1.5, -.5, .5, 1.5), (-.086, -.097, -.095, -.082)): d = smin(d, ell(q, (.143+k*.0250, y, .019), (.0135, .026, .0170)), .007)
        if nu: d = smin(d, torso(p)+.010, .03); d = smin(d, cone(q, (.100, -.020, .600), (.212, .008, .42), .050, .036), .03)
        return smin(d, smin(cone(q, (.15, .0, .53), (.212, .008, .42), .040, .034), cone(q, (.212, .008, .42), (.238, -.024, .318), .034, .024), .02), .012)
    def cor_c(p):
        q = mir(p); c = mix(CI*.86, CI*1.12, sm(-1, 1.2, noise(p, 16))); c = mix(c, BR*.80, J['bar']*sm(-.035, -.095, p[:, 1])*sm(.105, .03, q[:, 0])*sm(.12, .22, p[:, 2])); c = mix(c, BR, sm(1.12, .86, np.hypot(p[:, 0]/J['barriga'][1], (p[:, 2]-J['barriga'][0])/J['barriga'][2])+noise(p, 24)*.05)*sm(-.03, -.08, p[:, 1])) if J.get('barriga') else c; MA = S_(J.get('MAO', J['PR'])); c = mix(c, MA*1.3, sm(.400, .335, p[:, 2])*(q[:, 0] > .185)); return mix(c, MA*1.3, sm(.150, .075, p[:, 2]))
    V, F = enxuga(*corta(*sculpt(corpo_, (-.3, -.24, -.005), (.3, .17, .60+.12*nu), .0046*q), tapa), 26000); N = grad(corpo_, V, 2e-3); poe('Corpo', V, F, cor_c(V)*.92, 'pele', GV.pesos_('Corpo', V, B0), N)
    down = lambda p, n: np.stack([np.sign(p[:, 0])*.12, 0*p[:, 0]+.10, 0*p[:, 0]-1], 1); Lb = lambda p: J.get('solto', 1)*(.0040+.0175*sm(.07, .17, p[:, 2])*(1 if nu else sm(.36, .31, p[:, 2]))+.0085*sm(.315, .345, p[:, 2])*(np.abs(p[:, 0]) > .165))*~tapa(p)
    pelo(poda(fios(rng, V, F, N, int(34000*frac), lambda p: (p[:, 2] > .012)*(.8+.4*(p[:, 1] < .03))*~tapa(p), Lb, down, cor_c, .95, .75, corpo_, 7, solta=.12), pano_, True), 'corpo')
    V, F = enxuga(*corta(*sculpt(pata, (-.31, -.13, .19), (.31, .05, .40), .0022*q), lambda V: V[:, 2] > .345), 20000); poe('Maos', V, F, cor_pata(V), 'pele', GV.pesos_('Maos', V, B0), grad(pata, V, 1.2e-3))
    pelo(poda(fios(rng, V, F, c.p[-1][3], int(9000*frac), lambda p: (almofadas(mir(p)) > .0025)*(p[:, 2] > .222)*sm(.226, .240, np.abs(p[:, 0])+.35*np.maximum(p[:, 2]-.29, 0)), lambda p: .0036+.0070*sm(.270, .330, p[:, 2]), down, lambda p: S_(J.get('MAO', J['PR']))*1.5+0*p, .22, .4, None, 5), pano_), 'corpo')
    for s, n in ((-1, 'D'), (1, 'E')):
        for k, y in zip((-1.5, -.5, .5, 1.5), (-.086, -.097, -.095, -.082)): x = s*(.143+k*.0250); poe('Garra', *tube([(x, y-.020, .024), (x, y-.034, .016), (x, y-.040, .005)], [.0056, .0042, .0010], 8), S_('1d1614'), 'plastico', 'pe'+n, None, 'pe')
        for k in range(4): x, y = .226+.0125*k+.001, -.054+.007*k; z = .212+abs(k-1.4)*.005; poe('Unha', *tube([(s*x, y-.0035, z+.004), (s*x, y-.0068, z-.006), (s*x, y-.0040, z-.0160)], [.0046, .0037, .0007], 8), S_('17110f'), 'plastico', 'mao'+n)
    an = J['aneis']; cor_r = lambda p: (lambda s: mix(S_(J.get('claro', 'c0a489')), mix(CC, PR, .4)*.62, np.maximum(sm(-.30, .30, np.sin(s*np.pi*2*an-.9)+.20*noise(p, 22)), sm(.88, .93, s))) if not J.get('queimada') else mix(mix(S_(J['claro']), mix(CC, PR, .3)*.8, sm(-.30, .30, np.sin(s*np.pi*2*an-.9)+.20*noise(p, 22))*sm(.86, .78, s)), S_('0b0908'), sm(.76, .82, s+.02*noise(p, 40))))(G.rabo_s(p)[0]); fim = lambda p: sm(.76, .82, G.rabo_s(p)[0])*bool(J.get('queimada'))
    V, F = sculpt(G.rabo, (-.36, -.02, -.02), (.10, .42, .47), .0066*q); V, F = enxuga(V, F, 14000); poe('Rabo', V, F, cor_r(V)*.88, 'pele', GV.pesos_('Rabo', V, B0), grad(G.rabo, V, 3e-3), 'pe')
    pelo(fios(rng, V, F, c.p[-1][3], int(32000*frac), lambda p: 1+0*p[:, 0], lambda p: (.030+.016*sm(.03, .3, G.rabo_s(p)[0]))*(1-.62*fim(p)), lambda p, n: G.rabo_s(p)[1], cor_r, .80, .78, None, 8, cai=.04, solta=lambda p: .11+.55*fim(p)), 'pe')
    def vestir():
        # moletom: a cor de cada um ja vem no vertice
        vm = S_(J['pano']); pano = lambda V: vm*np.clip(1+.03*noise(V, 9)+.13*grao(V), .55, 1.5)[:, None]; zp = nome != 'Chonky'
        V, F = sculpt(tronco_, (-.19, -.23, .305), (.19, .13, .70), .0044*q); C = pano(V); bb = bolso(V); C = np.where((V[:, 1] < 0)[:, None], C*(1-.45*np.exp(-(bb/.0032)**2))[:, None], C); poe('Moletom', V, F, C, 'tecido', GV.pesos_('Tronco', V, B0), la(V, grad(tronco_, V, 2e-3)))
        V, F = sculpt(manga, (-.01, -.14, .35), (.31, .12, .73), .0042*q); N = la(V, grad(manga, V, 2e-3))
        def peso_m(V, n): w = np.zeros((len(V), len(ix)), np.float32); k = sm(-.03, .05, (mir(V)-SH)@SX); c = .55*sm(-.055, .010, (mir(V)-SH)@SX-LS); w[:, ix['braco'+n]] = k*(1-c); w[:, ix['antebraco'+n]] = k*c; w[:, ix['peito']] = 1-k; return w   # o punho acompanha o cotovelo
        for s, n, v, f in lados(V, F): poe('Manga', v, f, pano(v), 'tecido', peso_m(v, n), N*A(s, 1, 1))
        e1 = un(np.cross(SX, A(0, 1, 0))[None])[0]; e2 = np.cross(SX, e1); th = np.linspace(0, 2*np.pi, 108, endpoint=False)[:, None]; fora = np.cos(th)*e1+np.sin(th)*e2
        for kt, gd in ((LS-.002, .0080), (LS-.032, .0100)):   # manga curta dobrada: duas voltas
            V, F, k = canelado(SH+SX*kt+fora*(.0395 if kt > LS-.01 else .042)*J['manga'], SX, fora, .034, gd, 27 if kt > LS-.01 else 0, .0016)
            for s, n, v, f in lados(V, F[:, ::-1]): poe('Punho', v, f, pano(v)*k[:, None], 'tecido', peso_m(v, n))
        th = np.linspace(0, 2*np.pi, 264, endpoint=False); r = raio(torso, th, .326); d = np.stack([np.cos(th), np.sin(th), 0*th], 1); V, F, k = canelado(d*r[:, None]+A(0, YT, .321), A(0, 0, 1), d, .044, .0080, 66); poe('Barra', V, F, pano(V)*k[:, None]*.9, 'tecido', GV.pesos_('Tronco', V, B0))
        V, F = sculpt(capuz, (-.16, -.20, .57), (.16, .16, .75), .0042*q); poe('Capuz', V, F, pano(V), 'tecido', GV.pesos_('Tronco', V, B0), la(V, grad(capuz, V, 2e-3)))
        fy = lambda z, x=0: float(np.minimum(frente(tronco_, x, z), frente(capuz, x, z) if z > .58 else 9)[0])
        topo = .612; prata = S_('b9b2a6')
        if zp:
            zs = np.arange(.312, topo, .0058); V, F = join([box_mesh((s*.0022, fy(z)-.0006, z+.0014*s), (.0030, .0028, .0016)) for z in zs for s in (-1, 1)]); poe('Ziper', V, F, S_('a8895a'), 'metal', GV.pesos_('Tronco', V, B0))
        y0 = fy(topo); V, F = join([box_mesh((0, y0-.005, topo), (.0058, .0045, .0080)), tube([(0, y0-.010, topo-.004), (0, y0-.012, topo-.016), (0, y0-.011, topo-.030 if zp else topo-.018)], [.0022, .0052, .0062], 8)]); poe('Puxador', V, F, prata, 'metal', GV.pesos_('Tronco', V, B0))
        def peso_c(V, n): w = GV.pesos_('Tronco', V, B0); p = w[:, ix['peito']].copy(); k = sm(.588, .560, V[:, 2]); w[:, ix['peito']] = 0; w[:, ix['cordao'+n]] = p*(1-k); w[:, ix['cordao'+n+'2']] = p*k; return w   # a parte do peito vira cordao; o resto continua colado no moletom
        for s in (-1, 1):
            nc = 'E' if s > 0 else 'D'; L_ = .150 if s > 0 else .124; u_ = np.linspace(0, 1, 26); X = (.034+.017*np.sin(u_*np.pi*1.7+.2)*np.sin(np.pi*u_)**.5+.006*u_)*s-(.006*u_**2 if s > 0 else 0); Z = .632-L_*u_+.010*np.sin(u_*np.pi)*(1 if s > 0 else -.4)
            pts = np.stack([X, np.array([fy(float(z), float(x)) for x, z in zip(X, Z)])-.0045-.0075*np.sin(np.pi*np.clip(u_*1.15, 0, 1))**.7, Z], 1); pts[0, 1] += .006; V, F = tube(pts, .0036, 10); fio_ = np.repeat(np.r_[np.arange(26), 0, 25], np.r_[np.full(26, 10), 1, 1]); volta_ = np.r_[np.tile(np.arange(10), 26), 0, 0]; poe('Cordao', V, F, S_('e2cdb0')*(1+.22*np.sin(volta_*np.pi*.4+fio_*1.3))[:, None], 'tecido', peso_c(V, nc))
            e = pts[-1]; d = un((pts[-1]-pts[-4])[None])[0]; V, F = tube([e-d*.005, e-d*.0045, e+d*.012, e+d*.0135], [.0030, .0050, .0044, .0022], 12); poe('Ponteira', V, F, S_('8f8676'), 'metal', peso_c(V, nc))
            V, F = tube([e+d*.0135, e+d*.018, e+d*.024], [.0030, .0046, .0036], 8); poe('Franja', V, F, S_('d9c2a2'), 'tecido', peso_c(V, nc))
            c_ = pts[1]+A(0, .003, 0); a = np.linspace(0, 2*np.pi, 21); V, F = tube(np.stack([c_[0]+.0062*np.cos(a), 0*a+c_[1], c_[2]+.0062*np.sin(a)], 1), .0017, 6); poe('Ilhos', V, F, S_('8f8676'), 'metal', GV.pesos_('Tronco', V, B0))
        if nome != 'Chonky':                           # mochila
            lonac = S_('2c2826') if nome != 'Sparky' else S_('38332f'); cam = [(-41, .636), (-41, .612), (-38, .575), (-33, .53), (-24, .485), (-8, .452), (18, .440), (45, .445), (62, .455)]; th, z = np.radians([k for k, _ in cam]), np.float32([k for _, k in cam]); r = raio(tronco_, th, z); d = np.stack([np.cos(th), np.sin(th), 0*th], 1)
            V, F, k = lona(d*r[:, None]+np.stack([0*z, 0*z+YT, z], 1), d, .0165, .0095)
            for s, n, v, f in lados(V, F): poe('Alcas', v, f, lonac*k[:, None], 'couro', GV.pesos_('Tronco', v, B0))
            esc = dict(Bandit=1.14, Sneaky=1., Sparky=.96)[nome]; V, F = sculpt(mochilinha, (-.13, .02, .39), (.13, .18, .65), .0036*q); V, F = enxuga(V, F, 14000); N = grad(mochilinha, V, 2e-3); m0 = A(CM[0], CM[1]-.05, CM[2]); atras = lambda V: (V-m0)*esc+m0+A(0, .10*J['tronco'], 0); poe('Mochila', atras(V), F, lonac*(1+.12*noise(V, 60))[:, None], 'couro', 'mochila', N, 'pe')
            y, z = CM[1]+.0655, CM[2]-.034; V, F = join([box_mesh((s*.015, y, z), (.0028, .0030, .0150)) for s in (-1, 1)]+[box_mesh((0, y, z+s*.0135), (.0170, .0030, .0028)) for s in (-1, 1)]+[box_mesh((0, y+.001, z), (.0022, .0026, .0130))]); poe('FivelaMochila', atras(V), F, S_('b09a78'), 'metal', 'mochila', None, 'pe')
        if nome in ('Bandit', 'Chonky'):               # bone virado para tras, regulador na testa
            V, F = enxuga(*sculpt(bone_b, (-.24, -.15, .70), (.19, .33, 1.04), .0027*q), 32000); g = gomo(V); al = aba_bone(V) > .018; el = np.arctan2(V[:, 2]-BC[2], np.hypot(V[:, 0], V[:, 1]-BC[1]))*.155; ponto = np.exp(-((g-.0060)/.0011)**2)*(np.sin(el*2*np.pi/.0085) > -.2)*al; th = np.arctan2(V[:, 0], V[:, 1]-BC[1]); meio = np.abs((th) % (np.pi/3)-np.pi/6)*np.hypot(V[:, 0], V[:, 1]-BC[1]); ilho = np.hypot(meio, el-.118); Va = (V-A(*BC))@ABA+A(*BC); aba2 = Va[:, 1] > .155; volta = ln((Va-A(0, .140, .885))[:, [0, 1]]); ponto = np.maximum(ponto, aba2*sum(np.exp(-((volta-k)/.0012)**2) for k in (.075, .087, .099, .111))*(np.sin(np.arctan2(Va[:, 0], Va[:, 1]-.140)*60) > -.2))
            trama = 1+.10*np.sin(th*150)*np.sin(el*1300)+.07*grao(V); base_ = S_('22365c' if nome == 'Bandit' else 'b98312'); C = base_*np.clip(trama, .6, 1.4)[:, None]*(1-.45*np.exp(-(g/.0022)**2)*al)[:, None]; C = mix(C, base_*2.1+.02, ponto*.75); C = mix(C, base_*.30, sm(.0052, .0036, np.abs(ilho-.0005))*al); poe('Bone', V, F, C, 'tecido', 'bone', la(V, grad(bone_b, V, 1.5e-3)), 'cabeca')
            vira_ = S_('4a6cab' if nome == 'Bandit' else '7d5206'); topo_ = A(*BC)     # vivos: tubos finos por cima das costuras e da borda, que o LOD nao apaga
            def vivo(P, rr):
                ok = (vao(P) > .010)&(arco_bone(P) > .004); i = np.flatnonzero(np.diff(np.r_[0, ok, 0]))
                for a_, b_ in zip(i[::2], i[1::2]):
                    if b_-a_ > 3: V, F = tube(P[a_:b_], rr, 6); poe('Costura', V, F, vira_, 'tecido', 'bone', None, 'cabeca')
            for k in range(6):
                d = A(np.sin(k*np.pi/3), np.cos(k*np.pi/3), 0); g = np.linspace(.02, np.pi/2, 60)[:, None]; P = topo_+(d*A(BA[0], BA[1], 0))*np.sin(g)+A(0, 0, BA[2])*np.cos(g); P = topo_+(P-topo_)*(1+.0040/.153); vivo(P[aba_bone(P) > .018], .0019)
            a = np.linspace(0, 2*np.pi, 241); P = np.stack([BA[0]*np.cos(a), BC[1]+BA[1]*np.sin(a), 0*a+.9], 1)
            for _ in range(12): P[:, 2] = .914-(P[:, 1]-.02)*.27+.0165; k_ = np.sqrt(np.maximum(1-((P[:, 2]-BC[2])/BA[2])**2, 0))+.0065/.15; P[:, 0], P[:, 1] = BA[0]*k_*np.cos(a), BC[1]+BA[1]*k_*np.sin(a)
            vivo(P.astype(np.float32), .0017); V, F = sculpt(lambda p: ell(p, (0, .022, 1.0225), (.0135, .0135, .0065)), (-.02, 0, 1.01), (.02, .045, 1.035), .0022); poe('Botao', V, F, vira_, 'tecido', 'bone', None, 'cabeca')
            th = np.radians(np.linspace(-119, -61, 24)); z = .9535; rx, ry = np.array(BA[:2])*np.sqrt(1-((z-.858)/BA[2])**2)+.0015; d = np.stack([np.cos(th), np.sin(th), 0*th], 1)
            for i0, i1, cr, ex, lg in ((0, 24, '182440' if nome == 'Bandit' else 'b07c14', 0, .0095), (11, 20, 'f0a81c' if nome == 'Bandit' else 'c8921e', .0022, .0105)): V, F, k = lona((d*A(rx, ry, 0)+A(0, .022, z))[i0:i1]+d[i0:i1]*ex, d[i0:i1], lg, .0042, True); poe('Regulador', V, F, S_(cr)*np.clip(k, .9, 1.05)[:, None], 'plastico', 'bone', None, 'cabeca')
        if nome == 'Sparky':                           # fones pousados na gola
            from scipy.interpolate import CubicSpline as CS
            c0, n0, pts = J['fo']; rx = S_('8327a0'); L_ = np.array(pts+[p*A(-1, 1, 1) for p in pts[-2::-1]]); Q = CS(range(len(L_)), L_)(np.linspace(0, len(L_)-1, 90)); D_ = Q-A(0, -.03, 0); D_[:, 2] = .012; V, F, k = lona(Q-un(D_)*.0060, un(D_), .0135, .0125); poe('Fones', V, F, rx*np.clip(k, .85, 1.1)[:, None], 'plastico', 'fones', None, 'pe')
            ax = un(np.cross(n0, A(0, 0, 1))[None])[0]; bx = np.cross(n0, ax); a = np.linspace(0, 2*np.pi, 73)[:-1]; perf = [(.000, .001), (.000, .036), (.003, .043), (.010, .045), (.014, .042), (.0145, .050), (.018, .052), (.028, .051), (.034, .044), (.0368, .030), (.0372, .001)]; P = np.stack([c0+n0*h+r_*(np.cos(a)[:, None]*ax+np.sin(a)[:, None]*bx) for h, r_ in perf]); V, F = grade(P); C = np.where((((V-c0)@n0) < .0143)[:, None], S_('3a1c48'), rx); V2, F2 = tube([c0+n0*.0374+.013*(np.cos(k)*ax+np.sin(k)*bx) for k in np.linspace(0, 2*np.pi, 41)], .0012, 8)
            for s, n, v, f in lados(V, F): poe('Fones', v, f, C, 'plastico', 'fones', None, 'pe')
            for s, n, v, f in lados(V2, F2): poe('Fones', v, f, S_('d8b070'), 'metal', 'fones', None, 'pe')
    if not nu: vestir()
    # fecha: barriga, cabeca maior, perna de gente
    gd = tronco(J['tronco']); p_ = []; ch = [ix[n] for n in B0 if n == 'cabeca' or B0[n][0] == 'cabeca']
    for (n, V, F, N, C, m), w, o in zip(c.p, W, T):
        V = GV.cresce(V, w[:, ch].sum(1), .67) if o == 'cabeca' else gd(V) if o == 'corpo' else V
        if o == 'corpo' and m != 'pelo' and J['tronco']: N = normals(V, F)
        p_.append((n, np.c_[V[:, :2], GV.estica(V[:, 2])].astype(np.float32), F, N, np.clip(C, 0, 1)*np.ones_like(V), m))
    c.p = p_; c.fios = []
    for f, o in FI:
        if o == 'cabeca': w = 1-sm(.70, .62, f['P'][:, 2]); f['X'] = np.stack([GV.cresce(x, w, .67) for x in f['X']]); f = poda(f, pano_)
        if o == 'corpo': f['X'] = np.stack([gd(x) for x in f['X']])
        f['X'] = np.concatenate([f['X'][..., :2], GV.estica(f['X'][..., 2:])], 2).astype(np.float32); c.fios.append(f)
    print(nome, 'tris', sum(len(p[2]) for p in p_), 'fecha', round(FE), {k: sum(len(p[2]) for p in p_ if p[0] == k) for k in dict.fromkeys(p[0] for p in p_)}); return c, W, GV.esticados(B0)
# ---------------------------------------------------------------- patas da primeira pessoa: malha a parte, com o mesmo esqueleto e o pelo em geometria (ali nao ha Groom)
def espetos(f, larg):                              # fio -> cone de tres lados: fechado, com silhueta, sem precisar de material de dois lados
    X = f['X'][np.round(np.linspace(0, len(f['X'])-1, 3)).astype(int)]; n = X.shape[1]; T = un(X[2]-X[0]); a = un(np.cross(T, A(.31, .2, .93))); b = np.cross(T, a); V, N = [], []
    for k, w in ((0, 1.), (1, .72)):
        for t in (0, 2*np.pi/3, 4*np.pi/3): d = a*np.cos(t)+b*np.sin(t); V.append(X[k]+d*larg*w); N.append(d)
    V.append(X[2]); N.append(T); i = np.arange(n); F = []
    for t in range(3): u = (t+1) % 3; F += [(t*n+i, u*n+i, (3+u)*n+i), (t*n+i, (3+u)*n+i, (3+t)*n+i), ((3+t)*n+i, (3+u)*n+i, 6*n+i)]
    V, N, F = np.concatenate(V).astype(np.float32), np.concatenate(N), np.concatenate([np.stack(q, 1) for q in F]).astype(np.int32); k = ((np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]])*N[F].sum(1)).sum(1) > 0).mean(); F = F if k > .5 else F[:, ::-1]; assert max(k, 1-k) > .97, 'pelo do avesso'   # antes de misturar a normal da pele
    return V, F, N, np.concatenate([f['C0']]*3+[f['C0']*.45+f['C1']*.55]*3+[f['C1']])
def patas(nome, saida):
    c, W, B = cria(nome, 1.5, .02); B0 = GV.ossos_(); ix = {n: i for i, n in enumerate(B0)}; rng = np.random.default_rng(7); gd = tronco(J['tronco']); o = Cena(); w_ = [w for p, w in zip(c.p, W) if p[0] in ('Manga', 'Unha')]; o.p = [p for p in c.p if p[0] in ('Manga', 'Unha')]
    def poe(n, V, F, C, m, w, N, sup=None): N = N if sup is None else un(N*.55+sup*.75); V = gd(V); o.p.append((n, np.c_[V[:, :2], GV.estica(V[:, 2])].astype(np.float32), F, N.astype(np.float32), np.clip(C, 0, 1), m)); w_.append(w.astype(np.float32))
    e0, e1 = A(.212, .008, .42), A(.240, -.027, .310); br = lambda p: smin(cone(mir(p), (.15, .0, .53), e0, .040, .034), cone(mir(p), e0, (.238, -.024, .318), .034, .0245), .02)-.0012*noise(p, 26); CI, MA = S_(J['CI']), S_(J.get('MAO', J['PR'])); cb = lambda p: mix(CI*.95, MA*1.4, sm(.405, .335, p[:, 2]))*(1+.10*noise(p, 40))[:, None]
    # o que a manga longa cobre nao existe: pele e manga curta escondidas furavam o pano quando o cotovelo dobrava
    zc = float(GV.estica(np.float32([.415]))[0])
    for k, (n, V, F, N, C, m) in enumerate(o.p):
        if n == 'Manga': o.p[k] = (n, V, F[(V[F][:, :, 2] > zc).any(1)], N, C, m)
    def pulso(na, V):                               # antebraco e mao sao duas malhas que se cruzam no pulso: ali as duas obedecem a mesma conta, ou o pulso racha quando a mao gira
        w, k = GV.pesos_(na, V, B0), sm(.362, .292, mir(V)[:, 2])[:, None]; m, a = so_osso(V, ix, 'mao'), so_osso(V, ix, 'antebraco')
        if na == 'Maos': return (w*k+a*(1-k)).astype(np.float32)
        alto = sm(.36, .40, mir(V)[:, 2])[:, None]; return (w*alto+(m*k+a*(1-k))*(1-alto)).astype(np.float32)
    V, F = sculpt(br, (-.30, -.09, .29), (.30, .06, .395), .0032); V, F = enxuga(V, F, 9000); poe('Antebraco', V, F, cb(V)*.8, 'pele', pulso('Corpo', V), grad(br, V, 2e-3)); V, F = sculpt(pata, (-.31, -.13, .18), (.31, .05, .36), .0017); V, F = enxuga(V, F, 44000); poe('Maos', V, F, cor_pata(V), 'pele', pulso('Maos', V), grad(pata, V, 1e-3)); d1 = lambda p, n: np.stack([np.sign(p[:, 0])*.22, 0*p[:, 0]-.22, 0*p[:, 0]-1], 1)
    for sup, na, n, dens, L, cor in ((br, 'Corpo', 4600, lambda p: 1.*(p[:, 2] > .325)*(p[:, 2] < .372), lambda p: .0150-.0055*sm(.40, .33, p[:, 2]), cb), (pata, 'Maos', 4400, lambda p: (almofadas(mir(p)) > .003)*sm(.226, .244, p[:, 2])*sm(.006, -.004, (mir(p)-A(.243, -.032, 0))@PALMA), lambda p: .0030+.0062*sm(.245, .315, p[:, 2]), lambda p: MA*1.55+0*p)):
        V, F = sculpt(sup, (-.31, -.13, .18), (.31, .06, .56), .0040); f = fios(rng, V, F, grad(sup, V, 2e-3), n*2, dens, L, d1, cor, .34, .45, sup, 6, solta=.13, tufo=14, sub=.35); V, F, N, C = espetos(f, .00046); poe('Pelo'+na, V, F, C, 'pelo', np.tile(pulso(na, f['P']), (7, 1)), N, np.tile(grad(sup, f['P'], 2e-3), (7, 1)))
    vm = S_(J['pano']); ax = un((e1-e0)[None])[0]; m_ = J['manga']; tb = lambda q: (mir(q)-e0)@ax       # manga esticada ate o meio do antebraco, so aqui: sem ela o moletom nao entra no quadro
    def mg(p): t = tb(p); d = cone(mir(p), e0-ax*.03, e0+ax*.07, .049*m_, .0375)-.0030*np.sin(t*150+noise(p, 9)*2.5)-.0008*noise(p, 14); return smax(smax(d, t-.058, .005), -cone(mir(p), e0+ax*.030, e0+ax*.12, .030, .0265), .004)
    V, F = sculpt(mg, (-.31, -.12, .32), (.31, .08, .50), .0036); V, F = enxuga(V, F, 16000); poe('MangaLonga', V, F, vm*np.clip(1+.13*grao(V), .55, 1.5)[:, None], 'tecido', so_osso(V, ix, 'antebraco'), la(V, grad(mg, V, 2e-3))); q1 = un(np.cross(ax, A(0, 1, 0))[None])[0]; q2 = np.cross(ax, q1); th = np.linspace(0, 2*np.pi, 108, endpoint=False)[:, None]; fo = np.cos(th)*q1+np.sin(th)*q2; V, F, k = canelado(e0+ax*.064+fo*.0320, ax, fo, .030, .0065, 27, .0014)
    for s in (1, -1): v = V*A(s, 1, 1); f = F[:, ::-1] if s > 0 else F; poe('PunhoLongo', v, f, vm*np.clip(1+.13*grao(v), .55, 1.5)[:, None]*k[:, None], 'tecido', so_osso(v, ix, 'antebraco'), normals(v, f))
    for n, V, F, N, C, m in (p for p in o.p if p[5] != 'pelo'): r_ = ((np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]])*N[F].sum(1)).sum(1) > -1e-12).mean(); assert r_ > .85, (n, r_)
    GV.pele(saida, 'Pata'+PRANCHAS[nome][1], o, w_, B, []); return o
def so_osso(V, ix, n): w = np.zeros((len(V), len(ix)), np.float32); w[V[:, 0] > 0, ix[n+'E']] = 1; w[V[:, 0] <= 0, ix[n+'D']] = 1; return w
# ---------------------------------------------------------------- prova: os dois arquivos entregues (GLB e .pelo), posados so com os ossos, no enquadramento da prancha
X_ = lambda a: (rot('x', a), (0, 0, 0))
FECHA = dict(Bandit=65, Chonky=65, Sneaky=65, Sparky=85)
def cara(nome, palp=(0, 0), sobe=(0, 0), gira=(0, 0), queixo=0, canto=(0, 0), abre=0, olhar=(0, 0), orelha=0):
    """pares sao (E, D). palp: fracao de fechada; sobe em m; gira > 0 franze (ponta de dentro desce); canto em m (sobe = sorriso); abre em m (< 0 arredonda a boca); olhar em graus (para +X, para cima)"""
    P = {'queixo': X_(queixo)}
    for i, s, n in ((0, 1, 'E'), (1, -1, 'D')): P['olho'+n] = (rot('z', olhar[0])@rot('x', -olhar[1]), (0, 0, 0)); P['palp'+n] = X_(palp[i]*FECHA[nome]); P['sobr'+n] = (rot('y', -gira[i]*s), (0, 0, sobe[i])); P['canto'+n] = (np.eye(3), (s*abre, 0, canto[i])); P['orelha'+n] = (rot('x', orelha)@rot('y', .5*orelha*s), (0, 0, 0))
    return P
CARAS = dict(desconfiada=dict(palp=(.32, .50), sobe=(.010, -.005), gira=(4, 10), canto=(.001, .009), olhar=(16, -4)), surpresa=dict(palp=(-.34, -.34), sobe=(.014, .014), gira=(-8, -8), queixo=16, canto=(-.002, -.002), abre=-.034, olhar=(10, 0), orelha=-6),
    medo=dict(palp=(-.2, -.2), sobe=(.010, .010), gira=(-18, -18), queixo=14, canto=(-.008, -.008), orelha=40), feliz=dict(palp=(.35, .35), sobe=(.006, .006), gira=(-4, -4), queixo=18, canto=(.010, .010)), fala=dict(queixo=10, canto=(.002, .002)), piscada=dict(palp=(0, 1), sobe=(.004, -.003), canto=(.004, .010)))
def postura(az): return {**{k+n: (rot('y', a*s), (0, 0, 0)) for s, n in ((1, 'E'), (-1, 'D')) for k, a in (('braco', -12), ('antebraco', -25), ('mao', 8), ('coxa', 10), ('pe', -10))}, 'rabo1': (rot('z', az), (0, 0, 0))};
def prova(saida, glb, spp, quais='01234', nome='Sneaky'):
    import cv2, titulo as T, fiscal_clipes as FC
    B = FC.B = T.B_; MATS['boca'] = MATS['couro']; malha_ = FC.corpo_glb(glb); K, C6, fio, t, de, W = amarra(malha_, glb[:-4]+'.pelo')
    prancha = cv2.imread(PRANCHA); o = GV.parado(B, 0, 90)[0]; 
    pose_ = postura; Q_ = [(pose_(27), 0, (193, 0), 0), (pose_(-30), 90, (650, 0), 0), (pose_(-42), 180, (1106, 0), 0), (cara(nome, **CARAS['desconfiada']), 34, (50, 540), 1), (cara(nome, **CARAS['surpresa']), 34, (440, 540), 1)]; ims, refs = [], []
    for k, (P, giro, (x0, y0), perto) in enumerate(Q_):
        w, h = 380, 385 if perto else 540; refs.append(prancha[y0:y0+h, x0:x0+w])
        if str(k) not in quais: ims.append(np.zeros((h, w, 3), np.uint8)); continue
        d = Cena(); R = rot('z', giro); M = matrizes(B, P)
        for V, N, C, F, w_, m in malha_: V, N = posar(V, N, w_, M); d.add('b', V@R.T, F, C, m if m in E.MI else 'pele', N@R.T)
        d.h = [mechas_(K, C6, fio, t, de, W, M, R)]
        esc = .00145 if perto else .00235; z = .955 if perto else .60; x = .015 if perto else 0; L = LUZ(z)
        im = render(d, w, h, spp, (x, -12, z+(.0 if perto else .25)), (x, 0, z), float(np.degrees(2*np.arctan(h*esc/2/12))), L, sky=(.48, .54, .70, 0, 0, 0), depth=3); ims.append(np.ascontiguousarray(tone(im, .80, 0)[..., ::-1]))
    if spp == 0: return
    junta = lambda l: np.vstack([np.hstack(l[:3]), np.hstack([*l[3:], np.full((385, 380, 3), 30, np.uint8)])]); cv2.imwrite(saida, np.hstack([junta(refs), junta(ims)]), [cv2.IMWRITE_JPEG_QUALITY, 93])
PRANCHAS = dict(Bandit=('01_Bandit', 'Guaxinim', .00228, (404, 530), (828, 530)), Chonky=('02_Chonky', 'Chonky', .00226, (358, 538), (872, 538)), Sneaky=('03_Sneaky', 'Sneaky', .002364, (383, 529), (828, 529)), Sparky=('04_Sparky', 'Sparky', .00184, (255, 788), (1175, 788)))
def equipe(saida, pasta, spp, quem='Bandit Chonky Sneaky Sparky'):   # frente e perfil de cada um embaixo da propria prancha
    import cv2, titulo as T, fiscal_clipes as FC
    B = FC.B = T.B_; MATS['boca'] = MATS['couro']; col = []; ic = list(B).index('cabeca')
    for nome in quem.split():
        arq, g, esc, fr, la = PRANCHAS[nome]; c = cv2.imread(str(Path(PRANCHA).parent/(arq+'.png'))); ps = FC.corpo_glb(pasta+'/'+g+'.glb'); K, C6, fio, t, de, W = amarra(ps, pasta+'/'+g+'.pelo')
        for giro, az, (cx, y0) in ((0, 27, fr), (90, -30, la)):
            h = int(1.29/esc); w = int(.92/esc); r_ = c[max(0, y0+int(.03/esc)-h):y0+int(.03/esc), max(0, cx-w//2):cx+w//2]; d = Cena(); R = rot('z', giro); M = matrizes(B, {**postura(az), 'cabeca': (np.eye(3)*BICHOS[nome].get('cab', 1), (0, 0, 0))})   # cab: escala do osso cabeca, a Unreal precisa aplicar a mesma
            for V, N, C, F, w_, m in ps:
                V, N = posar(V, N, w_, M); d.add('b', V@R.T, F, C, m if m in E.MI else 'pele', N@R.T)
            d.h = [mechas_(K, C6, fio, t, de, W, M, R)]; z = 1.29/2-.03; im = render(d, 290, 406, spp, (0, -12, z+.25), (0, 0, z), float(np.degrees(2*np.arctan(1.29/24))), LUZ(z), sky=(.48, .54, .70, 0, 0, 0), depth=3); col.append(np.vstack([cv2.resize(r_, (290, 406), interpolation=cv2.INTER_AREA), tone(im, .8, 0)[..., ::-1]]))
    cv2.imwrite(saida, np.hstack(col), [cv2.IMWRITE_JPEG_QUALITY, 93])
def nus(saida, pasta):                             # reconhece sem roupa? 120 px, cor e silhueta; embaixo, a mesma folha ampliada
    import cv2, titulo as T, fiscal_clipes as FC
    B = FC.B = T.B_; MATS['boca'] = MATS['couro']; lin = [[], [], [], []]; ESC = ((1.05, 1.02, 1.05), (1.16, 1.18, .97), (.97, .97, 1.06), (.90, .90, .87))
    for (nome, (_, g, *_)), esc in zip(PRANCHAS.items(), ESC):
        ps = FC.corpo_glb(pasta+'/'+g+'.glb'); K, C6, fio, t, de, W = amarra(ps, pasta+'/'+g+'.pelo'); e = np.float32(esc)
        for v, (giro, az) in enumerate(((0, 27), (128, -20))):
            d = Cena(); R = rot('z', giro); M = matrizes(B, {**postura(az), 'cabeca': (np.eye(3)*BICHOS[nome].get('cab', 1), (0, 0, 0))}); h = mechas_(K, C6, fio, t, de, W, M, np.eye(3))
            for V, N, C, F, w_, m in ps: V, N = posar(V, N, w_, M); d.add('b', (V*e)@R.T, F, C, m if m in E.MI else 'pele', un(N/e)@R.T)
            h[:, :3] = (h[:, :3]*e)@R.T; h[:, 3:6] = (h[:, 3:6]*e)@R.T; d.h = [h]; cam = ((0, -12, .92), (0, 0, .68), float(np.degrees(2*np.arctan(1.46/24))))
            lin[v].append(tone(render(d, 120, 120, 48, *cam, LUZ(.66), sky=(.48, .54, .70, 0, 0, 0), depth=3), .8, 0)[..., ::-1])
            sil = render(d, 120, 120, 12, *cam, [], sky=(1, 1, 1, 0, 0, 0), depth=1); lin[2+v].append((np.clip(sil, 0, 1)*255).astype(np.uint8))
    f = np.vstack([np.hstack(l) for l in lin]); cv2.imwrite(saida, f); cv2.imwrite(saida[:-4]+'_x3.png', cv2.resize(f, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC))
def clipes_do_glb(arq):                            # [(nome, matrizes por quadro e osso)] no espaco Z para cima, e os ossos que algum clipe mexe
    import titulo as T; from scipy.spatial.transform import Rotation
    j, b = T.ler(arq); s = j['skins'][0]; js = s['joints']; nd = j['nodes']; pai = {c: js.index(k) for k in js for c in nd[k].get('children', [])}
    def ac(i): a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; k = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]; return np.frombuffer(b, '<f4', a['count']*k, v.get('byteOffset', 0)+a.get('byteOffset', 0)).reshape(-1, k)
    I = ac(s['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); X = np.eye(4); X[:3, :3] = [(1, 0, 0), (0, 0, 1), (0, -1, 0)]; o = []; mexe = set()
    for a in j['animations']:
        q = {(c['target']['node'], c['target']['path']): ac(a['samplers'][c['sampler']]['output']) for c in a['channels']}; n = max(len(v) for v in q.values()); W = np.zeros((n, len(js), 4, 4))
        for i, k in enumerate(js):
            r0, t0 = q.get((k, 'rotation')), q.get((k, 'translation')); rep = np.float32(nd[k].get('translation', (0, 0, 0))); L = np.tile(np.eye(4), (n, 1, 1)); L[:, :3, 3] = rep if t0 is None else t0
            if r0 is not None: L[:, :3, :3] = Rotation.from_quat(r0).as_matrix()
            if np.abs(L[:, :3, :3]-np.eye(3)).max() > 1e-4 or np.abs(L[:, :3, 3]-rep).max() > 1e-4: mexe.add(nd[k]['name'])
            W[:, i] = L if k not in pai else W[:, pai[k]]@L
        o.append((a['name'], np.linalg.inv(X)@(W@I)@X))
    return o, mexe
def folgas(pasta):
    """quanto cada orelha gira (graus, eixo X: + para tras; eixo Y: + para fora) antes de tocar bone, fones ou oculos, e o pior aperto em cm nos clipes"""
    import json; sys.argv = ['x', 'tudo']; import titulo as T, fiscal_clipes as FC
    B = FC.B = T.B_; ix = {n: i for i, n in enumerate(B)}; h0 = A(0, .02, .67); DZ = .25*(GV.AL-1); o = {}; pior = []; M_, mexe = clipes_do_glb(pasta+'/Guaxinim.glb')
    assert not mexe&{n for n in B if B[n][0] == 'cabeca' and n != 'queixo'}, 'um clipe mexe no rosto'; print(len(M_), 'clipes lidos do GLB; nenhum move orelha, bone, fones ou oculos: ali so vale o giro da mola')
    for nome, (_, g, *_) in PRANCHAS.items():
        J.clear(); J.update(BICHOS[nome], nome=nome, nu=False); J['yc'] = 0.; J['yc'] = float(frente(cranio, J['boca'][0]*.97, zm(J['boca'][0]*.97))[0]); k = GV.CAB*J.get('cab', 1); cm = 100*k; nm = Path(pasta+'/'+g+'.nomes').read_text().split(); ps = dict(); volta = lambda V: h0+(V-A(0, 0, DZ)-h0)/GV.CAB
        for n, p in zip(nm, FC.corpo_glb(pasta+'/'+g+'.glb')): ps.setdefault(n, []).append(p)
        V, _, _, _, W, _ = ps['Cabeca'][0]; V = volta(V); HA = [(.153, -.120, .852)]+haste() if J.get('oculos') else []
        def aperto(p):                             # metros dentro da peca, medidos ate a saida mais perto (casca fina conta pela borda do vao)
            if nome in COM_BONE: d = bone_b(p); return np.where(d < 0, np.maximum(-d, .0055-vao(p)), -np.minimum(d, .05))
            return -np.minimum(aro(mir(p))-.0056, path(mir(p), HA, [.0060]*len(HA))) if HA else np.full(len(p), -9.)
        o[nome] = {}; pc = float(aperto(V[W[:, ix['orelhaE']]+W[:, ix['orelhaD']] < .02]).max()*cm); pior.append((pc, nome, 'cabeca x acessorio, em repouso'))
        for l, s in (('E', 1), ('D', -1)):
            w = W[:, ix['orelha'+l]]; q, w = V[w > .02], w[w > .02][:, None]; pv = PIVO*A(s, 1, 1); lim = {}
            gira = lambda R: float(aperto((q+w*((q-pv)@R.T+pv-q)).astype(np.float32)).max()*cm)
            for chave, f in (('tras', lambda a: rot('x', -a)), ('frente', lambda a: rot('x', a)), ('fora', lambda a: rot('y', a*s)), ('dentro', lambda a: rot('y', -a*s))):
                a = 0 if nome != 'Sparky' else 60
                while a < 60 and gira(f(a+3)) < .05: a += 3
                lim[chave] = a; pior.append((gira(f(a)), nome, 'orelha%s no extremo %s %d' % (l, chave, a)))
            o[nome]['orelha'+l] = lim
        # o que balanca com a cabeca contra o que fica no tronco
        leva = [n for n in ('Bone', 'Oculos') if n in ps]
        if J.get('fones'): fones_no_pescoco(ps, B, ix, M_, pior, nome); continue
        U = np.concatenate([p[0] for n in leva for p in ps[n]])[::5]; hc = A(*B['cabeca'][1]); U = np.c_[hc+(U-hc)*J.get('cab', 1), np.ones(len(U))]; gd = tronco(J['tronco']); t_ = J['tronco']
        for n, M in M_:
            R = np.linalg.inv(M[::3, ix['peito']])@M[::3, ix['cabeca']]; x = np.einsum('kij,vj->kvi', R, U)[..., :3].astype(np.float32)-A(0, 0, DZ); d = np.minimum(capuz(x), tronco_(x)); i = int(d.min(1).argmin()); pior.append((float(-d.min()*100), nome, '%s x moletom em %s q%d' % (leva[0], n, i*3)))
    Path(__file__).with_name('folgas.json').write_text(json.dumps(dict(unidade='graus', eixo_x='tras + / frente -, como em Express (MartRaccoon.cpp)', eixo_y='fora / dentro', **o), indent=1)+'\n'); print(json.dumps(o))
    a = [q for q in pior if 'moletom' not in q[2]]; b = [q for q in pior if 'moletom' in q[2]]; print('PIOR orelha ou cabeca: %.2f cm  %s  %s' % max(a)); [print('  %-7s %.2f cm  %s' % (q[1], q[0], q[2])) for q in (max(x for x in a if x[1] == n) for n in PRANCHAS)]; print('contra o moletom:'); [print('  %-7s %.2f cm  %s' % (q[1], q[0], q[2])) for n in PRANCHAS for q in sorted((x for x in b if x[1] == n), reverse=True)[:3]]
    [print('cauda', *q) for q in GV.cauda_mede(B, M_)]
def fones_no_pescoco(ps, B, ix, M_, pior, nome):   # cabeca (ja no tamanho final) contra os fones: virada e abaixada na mao, e em cada clipe
    veste_fones(); DZ = .25*(GV.AL-1); hc = A(*B['cabeca'][1]); U = np.concatenate([p[0][p[4][:, ix['cabeca']]+p[4][:, ix['queixo']]+p[4][:, ix['cantoE']]+p[4][:, ix['cantoD']] > .95] for n in ('Cabeca', 'Mandibula') for p in ps[n]])[::4]; U = hc+(U-hc)*J.get('cab', 1); f = lambda X: -float(fones_((X-A(0, 0, DZ)).astype(np.float32)).min()*100)
    for y in (0, 30, 60, -60):
        for x in (0, 12, 25): print('  fones: cabeca virada %d, abaixada %d: %.1f cm (negativo = folga)' % (y, x, f((U-hc)@(rot('z', y)@rot('x', x)).T+hc)))
    for n, M in M_: R = np.linalg.inv(M[::4, ix['peito']])@M[::4, ix['cabeca']]; v = [f(U@q[:3, :3].T.astype(np.float32)+q[:3, 3].astype(np.float32)) for q in R]; pior.append((max(v), nome, 'cabeca x fones em %s q%d (moletom)' % (n, 4*int(np.argmax(v)))))
LUZ = lambda z: [(-2.2, -3.6, z+1.9, .8, 30, 28, 26), (2.6, -2.6, z+.9, .8, 11, 11.5, 13), (-2.0, 2.0, z+1.2, .5, 20, 15, 11), (2.0, 2.0, z+1.0, .5, 20, 15, 11)]
def amarra(ps, arq):                               # prende cada fio no vertice de pele mais perto, como o Groom Binding faz
    pt, K, C6 = le_pelo(arq); K = K/A(100, -100, 100, 100); ini = np.r_[0, np.cumsum(pt)[:-1]]; m = [p for p in ps if p[5] in ('pele', 'couro')]; W = np.concatenate([p[4] for p in m])[cKDTree(np.concatenate([p[0] for p in m])).query(K[ini, :3])[1]]; fio = np.repeat(np.arange(len(pt)), pt); return K, np.c_[de_unreal(C6[:, :3]), de_unreal(C6[:, 3:])], fio, (np.arange(len(K))-ini[fio])/(pt[fio]-1), np.setdiff1d(np.arange(len(K)), ini+pt-1), W
def pontos_(K, fio, W, M, R): return np.einsum('nij,nj->ni', np.einsum('vb,bij->vij', W, M.astype(np.float32))[fio], np.c_[K[:, :3], np.ones(len(K), np.float32)])[:, :3]@R.T
def mechas_(K, C6, fio, t, de, W, M, R): X = pontos_(K, fio, W, M, R); c = C6[fio, :3]*(1-t[:, None])+C6[fio, 3:]*t[:, None]; return np.concatenate([X[de], X[de+1], K[de, 3:], K[de+1, 3:], c[de]], 1).astype(np.float32)
def mede(glb, nomes, saida):
    import cv2, titulo as T, fiscal_clipes as FC
    B = FC.B = T.B_; ps = FC.corpo_glb(glb); K, _, fio, _, de, W = amarra(ps, glb[:-4]+'.pelo')
    c = cv2.imread(PRANCHA); g = cv2.blur(c, (3, 3)).astype(np.int32); m = (((g[..., 0]-g[..., 2]) < 10)|(g.sum(2) < 330)).astype(np.uint8); lado = []; tab = []
    for v, (az, giro, x0, w, ex) in enumerate(((27, 0, 193, 380, 381), (-30, 90, 650, 330, 828), (-42, 180, 1106, 380, 1296))):
        q = cv2.morphologyEx(m[:530, x0:x0+w], cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); n, l, st, _ = cv2.connectedComponentsWithStats(q); ref = (l == 1+st[1:, 4].argmax()).astype(np.uint8); n, l, st, _ = cv2.connectedComponentsWithStats(1-ref)
        for k in range(1, n): ref[(l == k)&(st[k, 4] < 400)] = 1
        M = matrizes(B, postura(az)); R = rot('z', giro); im = np.zeros_like(ref); P2 = lambda V: np.stack([V[:, 0]/ESCALA+ex-x0, 529-V[:, 2]/ESCALA], 1); cx = {}
        for nome, (V, N, C, F, w_, _) in zip(nomes, ps):
            p = P2(posar(V, N, w_, M)[0]@R.T); iris = C[:, 0] > 2*C[:, 2]+.05
            for nm, k in ((nome, V[:, 0] < 9), (nome+'D', V[:, 0] < 0), (nome+'E', V[:, 0] > 0), ('Iris'+nome[-1], iris if nome[:4] == 'Olho' else iris*False)):
                if k.any(): a = cx.get(nm); u = np.r_[p[k].min(0), p[k].max(0)]; cx[nm] = u if a is None else np.r_[np.minimum(a[:2], u[:2]), np.maximum(a[2:], u[2:])]
            for t in np.round(p[F]*8).astype(np.int32): cv2.fillConvexPoly(im, t, 1, 8, 3)
        X = P2(pontos_(K, fio, W, M, R)); h = np.zeros(ref.shape, np.float32)
        for t in np.linspace(0, 1, 4): i = np.round(X[de]*(1-t)+X[de+1]*t).astype(int); ok = (i >= 0).all(1)&(i[:, 0] < w)&(i[:, 1] < len(ref)); np.add.at(h, (i[ok, 1], i[ok, 0]), 1)
        im |= (h > 14).astype(np.uint8); iou = (im&ref).sum()/(im|ref).sum(); tab.append(('silhueta '+('frente', 'lado', 'costas')[v], 'IoU %.3f' % iou, '')); lado.append(np.stack([ref*255, ref*0+(im&ref)*255, im*255], -1))
        for nome, ref_ in PONTOS[v].items():
            u = cx[nome]+np.float32([x0, 0, x0, 0]); d = u-np.float32(ref_); cen = np.abs((d[:2]+d[2:])/2).max(); tam = np.abs(d[2:]-d[:2]).max(); tab.append((('F ', 'L ', 'C ')[v]+nome, 'ref %s nosso %s' % (list(ref_), u.round().astype(int).tolist()), 'centro %.1f%% tamanho %.1f%%' % (cen/5.22, tam/5.22)))
    cv2.imwrite(saida, np.hstack(lado)); [print('%-18s %-62s %s' % t) for t in tab]
ESCALA = .002364; PRANCHA = '/tmp/ref/Deu_Bicho_Arte_Completa/02_Equipe/03_Sneaky.png'   # metros por pixel da prancha
PONTOS = [dict(Oculos=(293, 93, 463, 149), IrisD=(346, 113, 368, 134), IrisE=(403, 112, 423, 133), Nariz=(379, 144, 405, 160), Barra=(318, 344, 450, 361), Capuz=(322, 186, 440, 228), MaosD=(209, 322, 259, 377), MaosE=(501, 322, 553, 377), PunhoD=(271, 270, 318, 306), Rabo=(236, 355, 340, 520)), dict(Nariz=(938, 131, 953, 147), Mochila=(764, 228, 812, 318), Capuz=(781, 180, 898, 226), Barra=(790, 340, 903, 359), Rabo=(672, 338, 795, 518)), dict(Mochila=(1254, 232, 1337, 322))]
if __name__ == '__main__':
    a = sys.argv; MATS['pelo'] = (.65, .04, 0, 0, 0)
    if a[1] == 'prova': prova(a[2], a[3], int(a[4]), *a[5:6])
    elif a[1] == 'equipe': equipe(a[2], a[3], int(a[4]), *a[5:6])
    elif a[1] == 'folgas': folgas(a[2])
    elif a[1] == 'nus': nus(a[2], a[3])
    elif a[1] == 'patas': [patas(n, a[2]+'/Pata%s.glb' % PRANCHAS[n][1]) for n in (a[3:] or BICHOS)]
    elif a[1] == 'mede': mede(a[2], Path(a[2][:-4]+'.nomes').read_text().split(), a[3])
    else: c, W, B = cria(a[1], *map(float, a[3:5]), nu='nu' in a); GV.pele(a[2], a[1], c, W, B, []); grava_pelo(a[2][:-4]+'.pelo', c.fios); le_pelo(a[2][:-4]+'.pelo'); Path(a[2][:-4]+'.nomes').write_text(' '.join(p[0] for p in c.p))
