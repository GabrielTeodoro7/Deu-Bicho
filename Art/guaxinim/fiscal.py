"""O Fiscal: corcunda, molhado, bracos ate o chao e um sorriso que nao se mexe. Frente em -Y, metros.
python3 fiscal.py saida.png w h spp qualidade [rosto|tres|perfil|costas]      precisa de: pip install fast-simplification"""
from guaxinim import *
import escultura as E, sys, time, cv2
from scipy.interpolate import CubicSpline
H = A(.012, -.47, 1.60); RH = (rot('y', 9)@rot('z', -5)@rot('x', 8)).astype(np.float32)
HS = 1.22                                            # a cabeca foi esculpida menor; aqui ela cresce para a proporcao da prancha
def loc(p): return (p-H)@RH/HS                        # espaco da cabeca
def mundo(v): return np.asarray(v, np.float32)*HS@RH.T+H
BR_E = [(.205, -.02, 1.59), (.385, .06, 1.12), (.465, -.12, .63)]                    # braco pendurado (x>0)
BR_D = [(-.205, -.04, 1.59), (-.50, -.22, 1.25), (-.34, -.76, 1.22)]                 # braco da algema
MAO = dict(E=1.20, D=1.50)                           # a direita e a que pousa na frente da camera
def maoj(b, frente):                                 # [no do dedo, junta 1, junta 2, junta 3, ponta] de cada dedo; o ultimo e o polegar
    w = A(*b[2]); d = un(w-A(*b[1])); s = np.sign(b[0][0]); out = []; k_ = MAO['D' if frente else 'E']
    if frente: d = un(A(.05, -1, .02)); lat = A(1, 0, 0); cur = A(0, -.1, -1)
    else: d = un(A(.02, -.16, -1)); lat = un(A(.55, -1, 0)); cur = un(A(-.8, -.25, -.55))
    palma = w+d*.115*k_
    for k in range(4):
        o = (k-1.5); a = palma+(lat*o*.031-d*.009*abs(o))*k_; e = un(d+lat*o*(.27 if frente else .16)+cur*(-.26 if frente else -.05)); L = (.118-.010*abs(o-.3))*k_
        j1 = a+e*L; e2 = un(e+cur*(.50 if frente else .3)+lat*o*.04); j2 = j1+e2*L*.78; e3 = un(e2+cur*(.62 if frente else .45)); j3 = j2+e3*L*.50; out.append([a, j1, j2, j3, j3+un(e3+cur*.12)*.024*k_])
    t = -s if frente else -1; a = w+(d*.035+lat*t*-.032)*k_ if frente else w+(d*.035-lat*.032)*k_; l_ = lat*(s if frente else -1); e = un(d*.62+l_*.85+cur*.3); j1 = a+e*.088*k_; e2 = un(e+d*.55+cur*.25); j2 = j1+e2*.068*k_; j3 = j2+un(e2+cur*.35)*.036*k_; out.append([a, j1, j2, j3, j3+un(e2+cur*.5)*.020*k_]); return w, d, palma, lat, out
def fibras(p, a, b, n, r0, inc, rs, k, fase=0., ts=(.06, .34, .66, .96)):            # tendoes que torcem ao longo do osso
    ax = un(b-a); u = un(np.cross(ax, A(.3, 1, .2))); v = np.cross(ax, u); d = None
    for i in range(n):
        g = fase+i*2*np.pi/n; c = path(p, [a+(b-a)*t+(u*np.cos(g+t*1.2)+v*np.sin(g+t*1.2))*(r0+inc*np.sin(np.pi*min(1, t*1.35))) for t in ts], rs, .01); d = c if d is None else smin(d, c, k*.6)
    return d
def braco(p, b, frente):
    q = [A(*x) for x in b]; d = path(p, [q[0], q[0]*.55+q[1]*.45, q[1]], [.056, .043, .031], .03); d = smin(d, sph(p, q[0]+A(0, 0, .004), .062), .035)
    d = smin(d, sph(p, q[1], .037), .018); d = smin(d, ell(p, q[1]+un(q[1]-(q[0]+q[2])/2)*.018, (.02, .02, .02)), .018)                                   # cotovelo em osso
    d = smin(d, path(p, [q[1], q[1]*.7+q[2]*.3, q[1]*.25+q[2]*.75, q[2]], [.031, .040, .027, .026], .03), .025)
    d = smin(d, fibras(p, q[1], q[2], 6, .020, .021, [.010, .013, .010, .0075], .009), .009); d = smin(d, fibras(p, q[0], q[1], 5, .026, .016, [.013, .019, .015, .008], .01, .4), .011)
    w, dd, palma, lat, ds = maoj(b, frente); k_ = MAO['D' if frente else 'E']; dor = un(np.cross(lat, dd)); dor = dor if dor@(ds[1][1]-ds[1][0]+0*dd) > 0 else -dor
    for z in (-1, 1): d = smin(d, sph(p, w+lat*z*.018*k_, .021*k_), .02)                                                                                   # punho
    d = smin(d, cone(p, w+dd*.02, palma-dd*.015, .026*k_, .030*k_), .022)
    for j, g in enumerate(ds):
        r = k_*(1. if j < 4 else 1.1)
        if j < 4: d = smin(d, cone(p, w+lat*(j-1.5)*.013*k_, g[0], .0125*k_, .0165*k_), .012); d = smin(d, cone(p, w+lat*(j-1.5)*.010*k_+dor*.020*k_, g[0]+dor*.013*k_, .0045*k_, .0065*k_), .006)   # metacarpo e o tendao por cima
        d = smin(d, sph(p, g[0]+dor*.003, .0205*r), .010); d = smin(d, path(p, g, [.0165*r, .0140*r, .0132*r, .0125*r, .0095*r], .004), .008)
        for z, e in ((1, .0190), (2, .0172)): d = smin(d, sph(p, g[z], e*r), .008)
        for z in (1, 2):                                                                                                                                   # rugas de junta
            ax = un(g[z+1]-g[z-1]); s = (p-g[z])@ax; perto = ln(p-g[z]) < .03*r; d = d-np.where(perto, .0013*np.cos(s*2*np.pi/.0085)*np.exp(-(s/.012)**2), 0)
    return d
SP = [(0, .07, .97), (0, .15, 1.15), (0, .188, 1.35), (0, .145, 1.54), (0, .03, 1.655), (0, -.11, 1.685), (0, -.25, 1.655), (.006, -.40, 1.60)]
_c = CubicSpline(np.r_[0, np.cumsum(ln(np.diff(np.float64(SP), axis=0)))], np.float64(SP)); LS = float(_c.x[-1]); _s = np.linspace(0, LS, 500); _P = _c(_s).astype(np.float32); _T = un(_c(_s, 1)).astype(np.float32); _N = un(np.cross(_T, A(1, 0, 0))).astype(np.float32); _N *= np.sign(_N[200, 1]); _K = cKDTree(_P)
def coluna(p):                                       # (comprimento ao longo da coluna, cosseno com o lado das costas)
    f = p.reshape(-1, 3); _, i = _K.query(f, workers=-1); r = f-_P[i]; s = _s[i]+(r*_T[i]).sum(1); c = (r*_N[i]).sum(1)/(ln(r)+1e-6); return s.reshape(p.shape[:-1]).astype(np.float32), c.reshape(p.shape[:-1]).astype(np.float32)
VERT = np.arange(.03, LS-.10, .050)
def massa(p):                                        # volume do tronco sem dobras nem vertebras
    q = mir(p); d = path(p, SP, [.082, .060, .070, .080, .070, .052, .043, .040], .06); d = smin(d, ell(p, (0, .055, 1.45), (.150, .118, .205), rot('x', 20)), .07); d = smin(d, ell(p, (0, .05, .99), (.135, .092, .085)), .05); d = smin(d, ell(q, (.105, .02, 1.02), (.022, .055, .045), rot('x', -20)), .03)
    d = smin(d, path(q, [(.04, .02, 1.665), (.13, .02, 1.63), (.205, -.02, 1.60)], [.042, .044, .05], .04), .05)                                          # trapezio
    d = smin(d, ell(q, (.105, .135, 1.54), (.055, .022, .105), rot('x', 24)@rot('y', -12)), .03)                                                         # escapula
    return smin(d, path(q, [(.02, -.115, 1.55), (.1, -.105, 1.585), (.2, -.055, 1.615)], [.013, .012, .013], .01), .02)
_esp = None
def espinhos():                                      # base de cada vertebra na pele das costas, e a altura dela
    global _esp
    if _esp is None:
        P, N, T = _c(VERT).astype(np.float32), np.stack([np.interp(VERT, _s, _N[:, k]) for k in range(3)], 1).astype(np.float32), np.stack([np.interp(VERT, _s, _T[:, k]) for k in range(3)], 1).astype(np.float32); r = np.linspace(0, .2, 400, dtype=np.float32); d = massa(P[:, None]+N[:, None]*r[None, :, None]); _esp = P+N*r[np.argmax(d > 0, 1)][:, None], N, T
    return _esp
def tronco(p):
    d = massa(p); perto = d < .09
    if not perto.any(): return d
    x = p[perto]; e = d[perto]; s, c = coluna(x); n = noise(x, 5); lado = np.arccos(np.clip(c, -1, 1))/np.pi                                              # 0 nas costas, 1 no peito
    f = .5+.5*np.cos(2*np.pi*(s-VERT[0]-.085*lado**1.4+.010*n)/.050); amp = (.0120-.0065*lado)*sm(1.02, .72, lado)*sm(LS-.06, LS-.22, s)                                             # costelas e couro repuxado saem de cada vertebra
    e = e-amp*(f**1.6-.35)-.0022*np.cos(2*np.pi*(s*2-.12*lado+.02*n)/.050)*sm(.1, .4, lado)*sm(1., .6, lado)-.0028*np.exp(-(noise(x*A(1, 1, .5), 13)/.12)**2)
    P, N, T = espinhos()
    for i in range(len(P)):
        g = np.where(ln(x-P[i]) < .13)[0]
        if len(g): h = (.029 if i % 3 else .039)*np.interp(VERT[i], [0, .2, .75, LS], [.55, 1, 1, .35]); y = x[g]; b = path(y, [P[i]-N[i]*.022, P[i]+N[i]*h*.45, P[i]+N[i]*h+T[i]*-.012], [.0215, .0125, .0035], .006); e[g] = smin(e[g], b, .020)
    q = mir(x)
    for a, b, z in ((.052, .030, 0), (.034, .012, .012)): e = smin(e, path(q, [(a, -.38, 1.585-z), (a*.8, -.25, 1.61-z*2), (b, -.105, 1.56-z)], [.009, .010, .008], .01), .010)   # cordas do pescoco
    d = d.copy(); d[perto] = e; return d
def perna(p):
    q = mir(p); d = path(q, [(.1, .04, .98), (.135, -.03, .76), (.15, -.075, .56)], [.078, .058, .040], .04); d = smin(d, ell(q, (.15, -.098, .555), (.034, .026, .042)), .02); d = smin(d, path(q, [(.15, -.07, .55), (.158, .03, .36), (.16, .068, .1)], [.040, .044, .027], .03), .03)
    a = [A(.1, .03, .92), A(.148, -.07, .57), A(.158, .06, .10)]; d = smin(d, fibras(q, a[0], a[1], 5, .040, .012, [.018, .024, .017, .010], .012), .012); d = smin(d, fibras(q, a[1], a[2], 5, .020, .018, [.010, .015, .010, .007], .01, .7), .010)
    d = smin(d, sph(q, (.16, .078, .05), .034), .025); d = smin(d, path(q, [(.16, .07, .055), (.166, -.05, .056), (.172, -.15, .030)], [.034, .030, .024], .02), .025)
    for k in range(5):
        x0, x1 = .135+.017*k, .118+.029*k; L = -.262+.013*k+.006*(k-1)**2*.5; r = 1.25 if k == 0 else 1.; g = [(x0, -.04, .066), (x0*.5+x1*.5, -.145, .040), (x1, -.215+.008*k, .034), (x1+.003*(k-2), L, .014)]; d = smin(d, path(q, g, [.009, .0135*r, .0135*r, .0105*r], .006), .010); d = smin(d, sph(q, g[2], .0155*r), .008)
    return d
def corpof(p):
    d = smin(tronco(p), perna(p), .03); d = smin(d, braco(p, BR_E, 0), .03); d = smin(d, braco(p, BR_D, 1), .03); v = d < .05
    if not v.any(): return d
    x = p[v]; e = -.0020*noise(x*A(1, 1, .22), 58)-.0011*noise(x, 60)-.0022*np.exp(-(noise(x*A(1, 1, .45), 19)/.07)**2)-.0016*np.exp(-(noise(x, 33)/.07)**2); d = d.copy(); d[v] += e*np.where(x[:, 2] < .05, .4, 1); return d
# ---------------------------------------------------------------- cabeca (metros, origem entre os olhos)
OLHO_C, OLHO_R = A(.0475, -.0700, .000), .0235
ANG = 1.16                                           # canto da boca, em radianos em volta do eixo do rosto
def bocaz(th): t = np.clip(np.abs(th)/ANG, 0, 1.3); return -.112+.084*t**1.75, -.166+.130*t**1.75                                                             # labio de cima e de baixo
def base(p):
    q = mir(p); d = ell(p, (0, .038, .078), (.106, .134, .120)); d = smin(d, ell(p, (0, .0, .055), (.094, .108, .085)), .05); d = smin(d, ell(q, (.058, -.028, -.022), (.045, .066, .040)), .045)
    d = smin(d, path(p, [(0, -.035, -.03), (0, -.070, -.115), (0, -.103, -.190), (0, -.114, -.220)], [.064, .045, .0200, .0105], .03), .045)                # rosto em cunha ate o queixo comprido
    d = smin(d, path(q, [(.082, .01, -.035), (.053, -.036, -.103), (.014, -.088, -.180), (.002, -.113, -.218)], [.019, .0145, .010, .0085], .015), .035); d = smin(d, cone(p, (0, .05, -.03), (0, .10, -.09), .070, .050), .05)
    return smin(d, path(p, [(0, -.105, .022), (0, -.131, -.022), (0, -.150, -.070), (0, -.149, -.101)], [.0135, .0155, .0110, .0045], .012), .034)          # nariz caido
def cabeca(p0):
    p = loc(p0); q = mir(p); d = base(p); d0 = d; r = OLHO_C
    d = smin(d, path(q, [(.004, -.121, .006), (.027, -.122, .022), (.060, -.099, .050), (.094, -.042, .050)], [.0145, .0195, .0175, .011], .012), .020)       # sobrancelha raivosa: baixa no meio
    d = smin(d, path(q, [(.028, -.098, -.050), (.062, -.080, -.040), (.090, -.030, -.012)], [.010, .0145, .012], .012), .024)                                # maca do rosto, puxada pelo sorriso
    s = ell(q, (r[0]+.001, -.112, .000), (.0345, .048, .0275), rot('y', -20)); d = smax(d, -s, .010); d = smax(d, -ell(q, (.112, -.015, .045), (.016, .040, .035)), .03)                                   # orbita funda, tempora
    g = q-r; al = g[..., 2]-.42*(g[..., 0]+.002); lid = np.minimum(np.maximum(sph(q, r, OLHO_R+.0042), .0070-al), np.maximum(sph(q, r, OLHO_R+.0036), al+.0115)); lid = np.maximum(lid, g[..., 1]-.004); d = smin(d, lid, .004)            # palpebra pesada em cima, bolsa embaixo
    baixo = sm(.004, -.012, g[..., 2])*sm(.02, -.03, p[..., 1])
    for k, a in ((.10, .0022), (.26, .0026), (.46, .0022), (.70, .0014)): d = d-a*np.exp(-((s/.030-k)/.055)**2)*baixo                                        # bolsas em anel
    # boca: talhada na casca, da largura do rosto
    th = np.arctan2(p[..., 0], -(p[..., 1]-.012)); zu, zl = bocaz(th); m = np.maximum(p[..., 2]-zu, zl-p[..., 2])*.72; m = np.maximum(m, (np.abs(th)-ANG)*.075); fr = p[..., 1] < .03
    labio = .0032*np.exp(-((m-.0045)/.0042)**2); d = d-np.where(fr, labio, 0); lado = sm(.35, .95, np.abs(th))*sm(1.75, 1.1, np.abs(th))
    for k, a in ((.0165, .0034), (.0285, .0030), (.041, .0022), (.054, .0014)): d = d-np.where(fr, a*lado*np.exp(-((m-k)/.0042)**2), 0)                      # bochecha em sanfona no canto do sorriso
    d = np.where(fr, smax(d, -np.maximum(m, -(d0+.030)), .004), d)
    d = smax(d, -path(q, [(.0135, -.158, -.082), (.0165, -.147, -.066)], [.0026, .0018], .002), .003); d = smin(d, path(q, [(.0120, -.136, -.048), (.0165, -.140, -.072), (.0110, -.142, -.090)], [.004, .0060, .004], .006), .012)  # narinas
    o = q-A(.108, .034, -.002); o = o@(rot('z', 24)@rot('x', -12)); e = ell(o, (0, 0, 0), (.0085, .0185, .030)); e = smax(e, -ell(o, (.0085, -.002, .004), (.0075, .0115, .0195)), .003); d = smin(d, e, .010)                    # orelha pequena
    x, y, z = p[..., 0], p[..., 1], p[..., 2]; n = noise(p, 16); ax = np.abs(x); testa = sm(.035, .062, z)*sm(.03, -.05, y)*sm(.165, .11, z)
    d = d-testa*.0015*(.4+.6*sm(-1, 1, noise(p+7, 11)))*np.cos(2*np.pi*(z-.5*ax*sm(.05, 0, ax)+.25*ax+.0065*n)/.0165)+.0030*np.exp(-((ax-.0075-.16*np.maximum(z-.012, 0)-.0016*n)/.0042)**2)*sm(-.006, .008, z)*sm(.050, .022, z)*(y < 0)        # testa franzida, rugas entre os olhos
    d = d-.0016*np.cos(2*np.pi*(z-.8*ax+.004*n)/.0105)*sm(.028, .006, ax)*sm(-.045, -.02, z)*sm(.018, .0, z)*(y < -.08)                                       # nariz enrugado
    pe = np.arctan2(g[..., 2], g[..., 0]); rr = np.hypot(g[..., 0], g[..., 2]); d = d-.0014*np.cos(pe*15+n)*sm(.030, .038, rr)*sm(.066, .045, rr)*sm(.9, .3, np.abs(pe+.15))*(y < .03)                                            # pe de galinha
    fio = np.exp(-(noise(p*A(1, 1, .32), 42)/.10)**2)*sm(-.06, -.10, z)+.6*np.exp(-(noise(p*A(1, .45, 1), 34)/.08)**2)*sm(-.02, .04, z); return (d-.00075*fio-.0006*noise(p, 75)-.0008*noise(p, 38)-.0022*np.exp(-(noise(p+3, 13)/.05)**2)*sm(.0, .05, y)*sm(.0, .05, z))*HS
# ---------------------------------------------------------------- malha
def esculpir(f, lo, hi, vox, tris, b=12):            # so avalia os blocos por onde a pele passa; depois reduz com erro quadrico
    vox *= E.Q; tris = int(tris/E.Q**1.2); lo, hi = A(*lo), A(*hi); n = np.ceil((hi-lo)/vox/b).astype(int); c = np.stack(np.meshgrid(*[lo[k]+vox*(np.arange(n[k])*b+(b-1)/2) for k in range(3)], indexing='ij'), -1).astype(np.float32); g = f(c); G = np.repeat(np.repeat(np.repeat(g, b, 0), b, 1), b, 2).astype(np.float32)
    ij = np.argwhere(np.abs(g) < vox*b*.87*1.25+.016); k = np.stack(np.meshgrid(*[np.arange(b)]*3, indexing='ij'), -1).astype(np.float32)
    for i in range(0, len(ij), 150):
        q = ij[i:i+150]; d = f(lo+vox*(q[:, None, None, None]*b+k).astype(np.float32))
        for (x, y, z), e in zip(q*b, d): G[x:x+b, y:y+b, z:z+b] = e
    V, F, _, _ = marching_cubes(G, 0, allow_degenerate=False); V = (V*vox+lo).astype(np.float32); F = F.astype(np.int32)
    if len(F) > tris: import fast_simplification; V, F = fast_simplification.simplify(V, F, target_count=tris, agg=3); V = np.asarray(V, np.float32); F = np.asarray(F, np.int32)
    N = np.concatenate([grad(f, V[i:i+20000], .0011) for i in range(0, len(V), 20000)]).astype(np.float32); return V, F, N
def oco(f, V, N, h): return np.concatenate([1-f(V[i:i+20000]+N[i:i+20000]*h)/h for i in range(0, len(V), 20000)])                                        # 0 aberto, 1 fundo de dobra
def pele(f, V, N, clara):                            # couro cinza molhado: dobra quase preta, crista gasta
    k = np.clip(oco(f, V, N, .010)*.75+oco(f, V, N, .030)*(.22 if clara else .45), -.6, 1.4); cr = np.clip(-oco(f, V, -N, .006)*0+(1+(np.concatenate([f(V[i:i+20000]-N[i:i+20000]*.006) for i in range(0, len(V), 20000)]))/.006), 0, 1); n = .6*noise(V, 9)
    a, b = (srgb('75675c'), srgb('574c48')) if clara else (srgb('444045'), srgb('302d33')); c = mix(a, b, sm(-.6, 1.3, n)); c = mix(c, srgb('86705f' if clara else '53453f'), .35*sm(.5, 1.7, noise(V, 15))); c = mix(c, srgb('4d4a5c' if clara else '2c2d3a'), .5*np.exp(-(noise(V+1, 23)/.09)**2))
    c = mix(c, srgb('5b4b43' if clara else '2a262c'), .4*sm(.9, 1.9, noise(V, 90)))      # manchas de idade
    return mix(mix(c, srgb('17120f' if clara else '0d0c10'), .93*sm(.05, .85, k)), srgb('a89a8c' if clara else '726c72'), .35*sm(.25, .9, cr)*sm(.3, -.1, k))
def tira(P, N, larg, esp=.004, m=4, frio=3):         # correia de couro: fita com espessura sobre uma linha [n,3]
    T = un(np.gradient(P, axis=0)); S = un(np.cross(T, N)); u = np.linspace(-1, 1, m); w = larg*(1+.12*np.convolve(np.random.default_rng(frio).normal(size=len(P)+8), np.ones(9)/3, 'valid'))[:, None, None]
    a = P[:, None]+S[:, None]*u[None, :, None]*w; V = np.concatenate([(a+N[:, None]*esp).reshape(-1, 3), a.reshape(-1, 3)]).astype(np.float32); n = len(P); i = (np.arange(n-1)[:, None]*m+np.arange(m-1)).ravel(); k = n*m; F = [np.stack([i, i+1, i+m+1], 1), np.stack([i, i+m+1, i+m], 1), np.stack([i+k, i+m+k+1, i+k+1], 1), np.stack([i+k, i+m+k, i+m+k+1], 1)]
    for e, z in ((0, 0), (m-1, 1)): j = np.arange(n-1)*m+e; q = [np.stack([j, j+m, j+m+k], 1), np.stack([j, j+m+k, j+k], 1)]; F += [x[:, ::-1] if z else x for x in q]
    F = np.concatenate(F); f = np.cross(V[F[0, 1]]-V[F[0, 0]], V[F[0, 2]]-V[F[0, 0]])@N[0]; return V, (F if f > 0 else F[:, ::-1])
def gruda(P, fora):                                  # encosta a linha no tronco
    P = np.float32(P)
    for _ in range(12): P = P-grad(massa, P, 3e-3)*(massa(P)-fora)[:, None]
    return P, grad(massa, P, 6e-3).astype(np.float32)
def sujo(V, k=1.):                                   # lona de avental: vinho apagado, encharcada, comida pelo mofo
    c = mix(srgb('5b2a26'), srgb('51453f'), sm(-.6, .8, noise(V, 6))); c = mix(c, srgb('80695a'), .7*sm(.3, 1.5, noise(V*A(1, 1, .3), 24))); c = mix(c, srgb('140e0d'), .88*sm(.0, 1.3, noise(V*A(1, 1, .3)+4, 13))); return c*(1-.45*sm(.2, 1.4, noise(V, 60)))[:, None]*k
CINT = lambda u: np.stack([(.155*np.sin(u)), .052-.108*np.cos(u), 0*u], -1)            # cintura do avental, u=0 na frente
def saia(rng, nu=200, nv=41):                        # pano em gomos, rasgado em pontas; duas faces
    u = np.linspace(-np.pi, np.pi, nu, endpoint=False); v = np.linspace(0, 1, nv); f = lambda s, o: noise(np.stack([np.cos(u)*s+o, np.sin(u)*s, 0*u], -1).astype(np.float32), 1.)
    dente = np.abs(((u*12/(2*np.pi)+.45*f(1.6, 7)) % 1)-.5)*2; fino = np.abs(((u*45/(2*np.pi)+.6*f(2.5, 2)) % 1)-.5)*2; L = .40+.05*np.cos(u)+.075*f(1.1, 3)+.27*dente**1.8+.115*fino*(.35+dente); L = np.clip(L*(1-.15*np.exp(-((np.abs(u)-2.45)/.13)**2)), .16, .76)                                                # pontas compridas, um rasgo de cada lado de tras
    U, Z = np.meshgrid(u, v, indexing='ij'); abre = 1+.90*Z**.5; P = CINT(U)*0; g = np.sin(U*9+1.5*f(1.5, 5)[:, None])*(.008+.020*Z)+np.sin(U*21+3*f(2, 9)[:, None])*(.002+.006*Z); R_ = np.stack([np.sin(U), -np.cos(U)], -1); P[..., 0] = .155*np.sin(U)*abre+R_[..., 0]*g; P[..., 1] = .052-.111*np.cos(U)*(1+.70*Z**.6)+R_[..., 1]*g; P[..., 2] = 1.055+.018*np.sin(U*2+1)-Z*L[:, None]
    P = P.astype(np.float32); furo = noise(P*A(1, 1, .55), 9)-3*sm(.45, .6, Z) > 1.45; i, j = [x.ravel() for x in np.meshgrid(np.arange(nu), np.arange(nv-1), indexing='ij')]; ok = ~(furo[i, j]|furo[(i+1) % nu, j+1]); i, j = i[ok], j[ok]; a, b, c, d = i*nv+j, (i+1) % nu*nv+j, (i+1) % nu*nv+j+1, i*nv+j+1; F = np.concatenate([np.stack([a, c, b], 1), np.stack([a, d, c], 1)])
    V = P.reshape(-1, 3); N = normals(V, F); s = np.sign((N[:, :2]*R_.reshape(-1, 2)).sum(1).mean()); F = F if s > 0 else F[:, ::-1]; N = N*s; k = len(V); info = np.stack([U.ravel(), Z.ravel()], 1); return np.r_[V, V-N*.0035], np.r_[F, F[:, ::-1]+k], np.r_[N, -N], np.r_[info, info]
def cracha():                                        # placa de lata HappyMart com presilha; letras em retangulos (a malha so tem cor de vertice)
    from PIL import Image, ImageDraw, ImageFont; import glob
    W_, H_ = 150, 78; im = Image.new('L', (W_*4, H_*4)); g = ImageDraw.Draw(im); fs = sorted(glob.glob('/usr/share/fonts/**/*Bold*.[ot]tf', recursive=True), key=lambda x: ('Italic' not in x, len(x)))[0]; g.text((14*4, 27*4), 'HappyMart', fill=255, font=ImageFont.truetype(fs, 80))
    X = lambda *q: [(x*4, y*4) for x, y in q]; g.line(X((112, 24), (118, 24), (123, 46), (139, 46)), 255, 10); g.line(X((119, 29), (141, 29), (138, 41), (122, 41)), 255, 10); [g.ellipse(X((x-3, 49), (x+3, 55)), 255) for x in (126, 136)]; [g.line(X((x, 29), (x, 41)), 255, 5) for x in (126, 133)]
    m = np.array(im.resize((W_, H_), Image.LANCZOS)) > 110; ret = []; vivo = {}
    for y in range(H_+1):
        r = np.flatnonzero(np.diff(np.r_[0, m[y].astype(int), 0])) if y < H_ else np.zeros(0, int); novo = {}
        for a, b in r.reshape(-1, 2): novo[(a, b)] = vivo.pop((a, b), y)
        ret += [(a, b, y0, y) for (a, b), y0 in vivo.items()]; vivo = novo
    L = .125; hh = L*H_/W_/2; n, k = 40, 24; u, v = np.meshgrid(np.linspace(-L/2, L/2, n), np.linspace(-hh, hh, k), indexing='xy'); P = np.stack([u, 0*u, v], -1).reshape(-1, 3).astype(np.float32); bor = np.minimum(L/2-np.abs(P[:, 0]), hh-np.abs(P[:, 2])); P[:, 1] = -.004+.002*sm(.006, 0, bor)
    fer = np.maximum(sm(.016, .0, bor+.004*noise(P, 90)), sm(.9, 1.6, noise(P, 45))); cor = mix(mix(srgb('cfc4ae'), srgb('9c8c74'), sm(-.4, 1.4, noise(P, 40))), srgb('43261a'), .92*fer); i = (np.arange(k-1)[:, None]*n+np.arange(n-1)).ravel(); F = np.concatenate([np.stack([i, i+1, i+n+1], 1), np.stack([i, i+n+1, i+n], 1)]); o = [(P, F, cor)]
    v, f = box_mesh((0, 0, 0), (L/2, .0034, hh)); o.append((v, f, srgb('3a241b'))); s = L/W_; t = [np.float32([(a*s-L/2, -.0050, hh-y1*s), (b*s-L/2, -.0050, hh-y1*s), (b*s-L/2, -.0050, hh-y0*s), (a*s-L/2, -.0050, hh-y0*s)]) for a, b, y0, y1 in ret]; v, f = join([(q, np.array([(0, 1, 2), (0, 2, 3)])) for q in t]); o.append((v, f, mix(srgb('a3130f'), srgb('4a1a12'), sm(.4, 1.6, noise(v, 55)))))
    for c, h, cor in (((0, .001, hh+.013), (.011, .0025, .020), '4b352a'), ((0, -.003, hh+.022), (.016, .004, .007), '6a5848'), ((0, -.005, hh-.001), (.010, .003, .004), '6a5848')): v, f = box_mesh(c, h); o.append((v, f, srgb(cor)))
    return o
ELO_N, ELOS, ELO_P = 9, 18, .058                     # ossos, elos e passo da corrente do punho (metros)
def argola(): a, b = A(*BR_D[1]), A(*BR_D[2]); ax = un(b-a); c = a+(b-a)*.90; f = un(np.cross(ax, A(1, 0, 0))); f = f if f[2] < 0 else -f; return c, ax, f, c+f*.070   # centro da algema, eixo, lado da argola, argola
def ferrugem(V, claro=1.): n = noise(V, 42); c = mix(srgb('4a2a1c'), srgb('7a4022'), sm(-.4, 1.1, n)); c = mix(c, srgb('2a211e'), .8*sm(.1, 1.2, noise(V+5, 25))); return mix(c, srgb('8f5a35'), .5*sm(.8, 1.8, noise(V, 120)))*claro
def fiscal(rng):
    c = Cena(); c.osso = {}; inicio = time.time()
    V, F, N = esculpir(corpof, (-.66, -1.40, -.012), (.56, .30, 1.84), .0034, 96000); c.add('Corpo', V, F, pele(corpof, V, N, 0), 'carne', N)
    V, F, N = esculpir(cabeca, H-A(.21, .28, .33), H+A(.21, .26, .29), .0019, 62000); k = pele(cabeca, V, N, 1); q = loc(V); qm = mir(q); orb = ln((qm-OLHO_C-A(0, -.016, 0))/A(.036, .05, .031)); k = mix(k, srgb('1d1517'), .88*sm(1.35, .72, orb)); th = np.arctan2(q[:, 0], -(q[:, 1]-.012)); zu, zl = bocaz(th); m = np.maximum(np.maximum(q[:, 2]-zu, zl-q[:, 2])*.72, (np.abs(th)-ANG)*.075); den = -base(q); k = mix(k, srgb('150b0a'), .97*sm(.0, .012, den-.004)*sm(.004, -.001, m)*(q[:, 1] < .03)); k = mix(k, srgb('4a3330'), .55*np.exp(-((m-.003)/.004)**2)*(q[:, 1] < .0))
    k = mix(k, pele(cabeca, V, N, 0), .75*sm(.02, .10, q[:, 1]-.35*q[:, 2]-.03)*sm(.06, -.03, q[:, 2])); c.add('Cabeca', V, F, k, 'carne', N)
    # dentes: gente, encardidos, grandes demais, sem nenhuma folga
    def casca(a, z):                                 # ponto da pele (sem talho) na direcao a
        r = np.linspace(.03, .20, 500, dtype=np.float32); p = np.stack([r*np.sin(a), .012-r*np.cos(a), 0*r+z], 1).astype(np.float32); return p[np.flatnonzero(base(p) < 0)[-1]]
    def dente(b, lat, nr, s, w, h):
        an = np.linspace(0, 2*np.pi, 13)[:-1]; n = 12; V = [b+A(0, 0, s*h*q)+lat*(w*a*np.sign(np.cos(an))*np.abs(np.cos(an))**.72)[:, None]+nr*(.0052*d*np.sign(np.sin(an))*np.abs(np.sin(an))**.75)[:, None] for q, a, d in ((-.25, .66, .9), (.08, .80, 1), (.45, .97, 1), (.78, 1.0, .78), (.94, .84, .5), (1, .5, .2))]; V = np.concatenate(V+[(b+A(0, 0, s*h))[None]]); q = np.arange(n); z = (q+1) % n; F = []
        for a in range(5): F += [np.stack([a*n+q, a*n+z, a*n+n+z], 1), np.stack([a*n+q, a*n+n+z, a*n+n+q], 1)]
        F = np.concatenate(F+[np.stack([5*n+q, 5*n+z, 0*q+6*n], 1)]); f = V[F].astype(np.float64); vol = np.einsum('ij,ij->i', f[:, 0]-b, np.cross(f[:, 1]-b, f[:, 2]-b)).sum(); return V.astype(np.float32), F if vol > 0 else F[:, ::-1]
    dv = []; dc = []
    for up in (1, 0):
        an = np.linspace(-ANG*.97, ANG*.97, 200); P = np.stack([casca(a, float(np.mean(bocaz(a)))) for a in an]); ar = np.r_[0, np.cumsum(ln(np.diff(P, axis=0)))]; n = 21 if up else 22; bo = np.cumsum(np.r_[0, (1.25-.55*np.abs(np.linspace(-1, 1, n)))*rng.uniform(.9, 1.1, n)]); bo = bo/bo[-1]*ar[-1]
        for i in range(n):
            a = float(np.interp((bo[i]+bo[i+1])/2, ar, an)); lat = un(A(*(casca(a+.03, float(np.mean(bocaz(a+.03))))-casca(a-.03, float(np.mean(bocaz(a-.03))))))); lat[2] *= .6; lat = un(lat); zu, zl = bocaz(a); zm = zu*.50+zl*.50; z0 = zu+.003 if up else zl-.003; b = casca(a, zm); nr = un(np.cross(lat, A(0, 0, 1))); nr = nr*np.sign(nr@A(np.sin(a), -np.cos(a), 0)); b = b-nr*(.0115 if up else .0135); b[2] = z0; h = max(abs(zm-z0)+(.0012 if up else -.0004), .006)*rng.uniform(.95, 1.04)
            v, f = dente(b, un(lat+A(0, 0, rng.normal()*.05)), nr, -1 if up else 1, (bo[i+1]-bo[i])*.470, h); g = np.abs(v[:, 2]-z0)/h; beira = np.abs((v-b)@un(lat))/((bo[i+1]-bo[i])*.47); dv.append((mundo(v), f)); dc.append(mix(srgb('3e2413'), srgb('9c875a')*rng.uniform(.55, .95), sm(-.05, .62, g))*mix(np.ones(3), A(.30, .20, .13), sm(.72, 1.02, beira)*.85)*mix(np.ones(3), A(.45, .36, .27), sm(.2, 1.6, noise(v+i, 150))))
    c.add('Dentes', *join(dv), np.concatenate(dc), 'dente')
    for s in (-1, 1):                                # globo encardido e a iris minuscula acesa
        o = mundo(OLHO_C*A(s, 1, 1)); an, fi = np.meshgrid(np.linspace(0, np.pi*.62, 26), np.linspace(0, 2*np.pi, 40, endpoint=False), indexing='ij'); mira = RH@un(A(-s*.03, -1, -.05)); a = un(np.cross(mira, A(0, 0, 1))); b = np.cross(a, mira); D = np.cos(an)[..., None]*mira+np.sin(an)[..., None]*(np.cos(fi)[..., None]*a+np.sin(fi)[..., None]*b); D = D.reshape(-1, 3).astype(np.float32); g = np.degrees(an).ravel(); i = (np.arange(25)[:, None]*40+np.arange(40)).ravel(); z = (np.arange(25)[:, None]*40+(np.arange(40)+1) % 40).ravel(); F = np.concatenate([np.stack([i, i+40, z+40], 1), np.stack([i, z+40, z], 1)]); V = o+D*OLHO_R*HS
        if (np.cross(V[F[2000 % len(F)][1]]-V[F[2000 % len(F)][0]], V[F[2000 % len(F)][2]]-V[F[2000 % len(F)][0]])@D[F[2000 % len(F)][0]]) < 0: F = F[:, ::-1]
        r = np.exp(-(noise(D*A(1, 1, 1), 7)/.10)**2)*sm(25, 60, g); k = mix(srgb('b9b4ab'), srgb('4a3a36'), sm(24, 72, g)); k = mix(k, srgb('5e2f28'), .5*r); c.add('Globo', V, F, k, 'olho', D)
        R_, nr_ = [0, 6.0, 7.2, 10.5, 14, 17, 18.5], 36; P = []; K = []
        for g, k in zip(R_, ('000000', '000308', '1f5e98', '3f92cc', '236aa6', '0c2a4c', '05121f')):
            t_ = np.linspace(0, 2*np.pi, nr_, endpoint=False); P.append(o+(np.cos(np.radians(g))*mira+np.sin(np.radians(g))*(np.cos(t_)[:, None]*a+np.sin(t_)[:, None]*b))*(OLHO_R+.0005)*HS); K.append(np.broadcast_to(srgb(k), (nr_, 3))*(1+.25*np.sin(t_*11)[:, None]))
        j = np.concatenate([np.arange(nr_)+e*nr_ for e in range(len(R_)-1)]); z = np.concatenate([(np.arange(nr_)+1) % nr_+e*nr_ for e in range(len(R_)-1)]); F = np.concatenate([np.stack([j, j+nr_, z+nr_], 1), np.stack([j, z+nr_, z], 1)]); V = np.concatenate(P).astype(np.float32); F = F if np.cross(V[F[60, 1]]-V[F[60, 0]], V[F[60, 2]]-V[F[60, 0]])@mira > 0 else F[:, ::-1]; c.add('Iris', V, F, np.concatenate(K), 'luz', un(V-o))
    un_ = []                                         # unhas grossas e rombudas
    for l, b, fr in (('E', BR_E, 0), ('D', BR_D, 1)):
        for j, g in enumerate(maoj(b, fr)[4]): r = MAO[l]*(1. if j < 4 else 1.12); ax = un(g[4]-g[3]); cur = un((g[4]-g[3])/ln(g[4]-g[3])-(g[2]-g[1])/ln(g[2]-g[1])); cur = un(cur-ax*(cur@ax)); la = np.cross(ax, cur); an, fi = np.meshgrid(np.linspace(0, np.pi, 9), np.linspace(0, 2*np.pi, 14, endpoint=False), indexing='ij'); e = np.stack([np.cos(an), np.sin(an)*np.cos(fi), np.sin(an)*np.sin(fi)], -1).reshape(-1, 3); e = np.sign(e)*np.abs(e)**.8; i = (np.arange(8)[:, None]*14+np.arange(14)).ravel(); z = (np.arange(8)[:, None]*14+(np.arange(14)+1) % 14).ravel(); V = (g[4]-ax*.004*r-cur*.0062*r+ax*e[:, :1]*.0180*r+la*e[:, 1:2]*.0118*r+cur*e[:, 2:]*.0070*r).astype(np.float32); un_.append((V, np.concatenate([np.stack([i, z+14, i+14], 1), np.stack([i, z, z+14], 1)])))
    v, f = join(un_); c.add('Unhas', v, f, mix(srgb('5f5148'), srgb('332a25'), sm(-.8, .9, noise(v, 45))), 'molhado')
    V, F, N, c.pano = saia(rng); c.add('AventalSaia', V, F, sujo(V, 1.4)*mix(np.ones(3), A(.42, .38, .4), sm(.35, 1., c.pano[:, 1])), 'tecido', N)
    u = np.linspace(0, 2*np.pi, 97); P = CINT(u); P[:, 2] = 1.055+.018*np.sin(u*2+1); N = un(np.stack([np.sin(u)/.158, -np.cos(u)/.118, 0*u], -1)); V, F = tira((P*A(1.02, 1.02, 1)+N*.002).astype(np.float32), N.astype(np.float32), .017); c.add('Cos', V, F, sujo(V, .5), 'couro')
    for s, pts in ((-1, [(-.11, -.07, 1.06), (-.12, -.06, 1.22), (-.115, -.06, 1.42), (-.095, -.05, 1.60), (-.075, .05, 1.70), (-.06, .17, 1.56), (-.04, .24, 1.36), (-.02, .20, 1.15), (.02, .155, 1.05)]), (1, [(.10, -.07, 1.06), (.11, -.06, 1.24), (.115, -.06, 1.44), (.10, -.05, 1.60), (.08, .05, 1.70), (.06, .17, 1.55), (.045, .24, 1.36), (.03, .20, 1.15), (.0, .155, 1.05)])):
        q = CubicSpline(np.linspace(0, 1, len(pts)), pts)(np.linspace(0, 1, 74)); P, N = gruda(q, .0125); V, F = tira(P, N, .0135, .0045, 4, 5+s); c.add('Alca', V, F, sujo(V, .7), 'couro')
    x, z = np.meshgrid(np.linspace(-1, 1, 34), np.linspace(0, 1, 30), indexing='ij'); topo = .27+.03*np.sin(x*4)+.035*noise(np.stack([x*3, 0*x, 0*x], -1).astype(np.float32), 1.)-.10*sm(-.2, .5, x); P, N = gruda(np.stack([x*(.125-.03*z), 0*x-.12, 1.04+z*topo], -1).reshape(-1, 3), .0165); V = P+N*(.004*np.sin(x*8+z*5)*z).reshape(-1, 1); i, j = [k.ravel() for k in np.meshgrid(np.arange(33), np.arange(29), indexing='ij')]; ok = noise(P, 15).reshape(34, 30)[i, j] < 1.75; i, j = i[ok], j[ok]; a = i*30+j; F = np.concatenate([np.stack([a, a+30, a+31], 1), np.stack([a, a+31, a+1], 1)]); F = F if (normals(V, F)*N).sum(1).mean() > 0 else F[:, ::-1]; N = normals(V, F); k = len(V); c.add('AventalPeito', np.r_[V, V-N*.003], np.r_[F, F[:, ::-1]+k], sujo(np.r_[V, V]), 'tecido', np.r_[N, -N])
    g = -1.10; R = rot('z', np.degrees(g))@rot('x', -16)@rot('y', 7); o = np.r_[CINT(np.float32(g))[:2]*1.62, 1.005].astype(np.float32)+(0, -.004, 0)
    for v, f, k in cracha(): c.add('Cracha', v*1.35@R.T+o, f, k, 'papel')
    # algema e corrente do punho direito; a ponta esta arrebentada
    ce, ax, fo, ar = argola(); la = np.cross(ax, fo); an = np.linspace(0, 2*np.pi, 45)[:-1]; L_ = []
    for p0 in ((.0485, .0545, .0215), (.0530, .0585, .0040)):
        perf = [(p0[0], -p0[2]), (p0[1], -p0[2]), (p0[1], p0[2]), (p0[0], p0[2])]; perf = [(a, b+z) for z in ((0,) if p0[2] > .01 else (-.0195, .0195)) for a, b in perf]
        for m0 in range(0, len(perf), 4):
            for i in range(4): (r0, z0), (r1, z1) = perf[m0+i], perf[m0+(i+1) % 4]; q = lambda r, z: ce+(np.cos(an)[:, None]*fo+np.sin(an)[:, None]*la)*(r*(1+.012*np.sin(3*an)))[:, None]+ax*z; V = np.r_[q(r0, z0), q(r1, z1)].astype(np.float32); k = np.arange(44); z = (k+1) % 44; F = np.concatenate([np.stack([k, z, z+44], 1), np.stack([k, z+44, k+44], 1)]); n = normals(V, F); m_ = ce+(ln(np.stack([V-ce-ax*((V-ce)@ax)[:, None]]))[0]*0+(p0[0]+p0[1])/2)[:, None]*un(V-ce-ax*((V-ce)@ax)[:, None])+ax*((perf[m0][1]+perf[m0+2][1])/2); L_.append((V, F if (n*(V-m_)).sum() > 0 else F[:, ::-1]))
    for k in range(9): a = .35+k*2*np.pi/9; d = np.cos(a)*fo+np.sin(a)*la; v, f = tube([ce+d*.053, ce+d*.0575, ce+d*.0590], [.0060, .0058, .0028], 8); L_.append((v, f))
    v, f = tube([ce+la*.056-ax*.026, ce+la*.056+ax*.026], [.0075, .0075], 10); L_.append((v, f)); t = np.linspace(0, 2*np.pi, 21); L_.append(tube([ar+fo*.0165*(np.cos(b)-.4)+ax*.0165*np.sin(b) for b in t], .0070, 8)); v, f = join(L_); c.add('Algema', v, f, ferrugem(v), 'couro')
    dn = A(0, 0, -1); ve = []; ob = []
    for i in range(ELOS):
        a = np.linspace(-np.pi/2, np.pi/2, 9); h, m = ELO_P/2-.0085, .0168; q = np.r_[np.stack([m*np.sin(a), h+m*np.cos(a)], 1), np.stack([-m*np.sin(a), -h-m*np.cos(a)], 1)]; q = np.r_[q, q[:1]]
        if i == ELOS-1: q = q[3:15]*1.08
        w = A(1, 0, 0) if i % 2 else A(0, 1, 0); w = un(w+A(*rng.normal(size=3)*.10)*A(1, 1, 0)); o = ar+dn*(.010+ELO_P*(i+.5)); v, f = tube([o+w*x+dn*y for x, y in q], .0084, 8); ve.append((v, f)); ob.append(np.full(len(v), i*ELO_N//ELOS))
    v, f = join(ve); c.add('Corrente', v, f, ferrugem(v, 1.1), 'couro'); c.osso['Corrente'] = np.concatenate(ob); print('modelo %.0fs' % (time.time()-inicio), sum(len(q[2]) for q in c.p), 'tris', flush=True); return c
if __name__ == '__main__':
    out, w, h, spp = sys.argv[1], *map(int, sys.argv[2:5]); E.Q = float(sys.argv[5]); c = fiscal(np.random.default_rng(2)); im = []; c.add('Chao', np.float32([(-6, -6, 0), (6, -6, 0), (6, 9, 0), (-6, 9, 0)]), np.array([(0, 1, 2), (0, 2, 3)]), srgb('16181e'), 'piso')
    CAM = dict(rosto=[(.10, -1.70, 1.50), (.012, -.50, 1.575), 24], perfil=[(-1.35, -.75, 1.5), (0, -.45, 1.57), 24], tres=[(-1.9, -2.7, 1.1), (0, -.15, .92), 36], saia=[(-1.4, -1.5, 1.15), (0, 0, .95), 34], costas=[(-1.8, 2.3, 1.9), (0, 0, 1.0), 36])
    for v in sys.argv[6:]: e, at, fv = CAM[v]; im.append(tone(render(c, w, h, spp, e, at, fv, [(e[0]+.9, e[1]-.2, 2.4, .25, 9, 9.5, 11), (e[0]-1.2, e[1], 1.2, .3, 3, 2.7, 2.4), (.9, 1.3, 2.3, .15, 14, 1.4, 1.0), (-1., 1.4, 2.4, .15, 4, 6, 12)], sky=(.012, .016, .026, 0, 0, 0), depth=3), 1.35))
    cv2.imwrite(out, np.hstack(im)[..., ::-1])
