"""A van da turma: ex-carro de pamonha, comprada com tres prestacoes de promessa.
python3 van.py Van.glb        python3 van.py previa saida.png
Metros; nariz para -Y, origem no chao no meio. Esquerda (motorista) = +X."""
import sys
import loja as L
from loja import *
from escultura import *
from toca import tr_, bl, fio, em_cena
import modos as MO
from modos import nuvem, gasta, mao, pata, cabe, ANT, COM, FIR, AM, PT, VM, PP
C_.update(creme_v=srgb('cfc3a4'), porta=srgb('2f6f68'), ferrug=srgb('6e3d22'), forro=srgb('5a4a3a'), courino=srgb('6a2a1e'), painel=srgb('26241f'), cromo=srgb('8b9299'), pneu=srgb('0c0b0b'))
# ---------------------------------------------------------------- medidas (quem monta a cena le daqui)
NARIZ, RABO, SOLEIRA, PISO = -1.80, 1.80, .30, .36; RODA_Y, RODA_R, RODA_X = (-1.30, 1.12), .29, .70
PORTA = (-.92, -.22, .36, 1.62); JAN_P = (-.70, -.30, 1.02, 1.56); JAN_T = (.06, .66, 1.02, 1.56); BANCO_Z = .545
BANCOS = dict(BanditMotorista=(.38, -.52), SneakyCarona=(-.38, -.52), ChonkyTras=(.38, .30), SparkyTras=(-.38, .30)); VOL = (.38, -.745, .815); VOL_INC = 38
MALA_K = .80                                         # largura da tampa, fracao da traseira
H_ = lambda y: np.interp(y, [-1.80, -1.62, -1.18, -.80, -.62, -.1, .8, 1.55, 1.80], [.84, .92, .955, 1.80, 1.93, 2.0, 1.985, 1.93, 1.80])
W_ = lambda y: np.interp(y, [-1.80, -1.68, -1.45, -.9, 0, 1.3, 1.7, 1.80], [.60, .735, .805, .85, .875, .87, .845, .80])
R_ = lambda y: np.interp(y, [-1.80, -1.2, -.8, 0, 1.8], [.13, .14, .17, .19, .17])
def soleira(y): z = np.full_like(y, SOLEIRA); [np.maximum(z, np.where(abs(y-c) < .355, RODA_R+np.sqrt(np.maximum(.355**2-(y-c)**2, 0)), 0), out=z) for c in RODA_Y]; return z
def lado_x(y, z): return W_(y)*1.-.105*np.clip((z-.95)/1.05, 0, 1)**1.6-.035*np.clip((.75-z)/.45, 0, 1)**2+.012*np.exp(-((z-.95)/.025)**2)        # barriga, friso na cintura
AMASSOS = [(.87, .95, .72, .16, .035), (-.88, -.02, .62, .14, .03), (-.80, -1.45, .78, .13, .04), (.86, 1.45, 1.35, .20, .025), (-.86, 1.05, 1.0, .22, .028), (.3, -1.8, .72, .15, .04)]
_u = lambda *k: np.array(sorted({round(float(x), 4) for x in np.concatenate(k)}))
def _limpa(v, fixos, d=.024): return np.array([x for x in v if x in fixos or all(abs(x-f) > d for f in fixos)])
YK = [round(x, 4) for x in (NARIZ, RABO, PORTA[0], PORTA[1], *JAN_P[:2], *JAN_T[:2], -1.18, -.82)]; YS = _limpa(_u(YK, np.linspace(NARIZ, RABO, 61), *[c+.355*np.cos(np.linspace(0, np.pi, 15)) for c in RODA_Y]), YK)
ZK = [PORTA[2], .50, .64, .78, .88, .925, .95, .975, JAN_P[2], 1.24, 1.42, JAN_P[3], PORTA[3], 1.72]; XK = [.94, .78, .5, .25, 0, -.25, -.5, -.78, -.94]
def secao(y):                                        # meia volta: soleira direita... de +X por cima ate -X
    h, r = float(H_(y)), float(R_(y)); zl = float(soleira(np.array([y]))[0]); zs = np.maximum(np.minimum([zl, *ZK], h-r), min(zl, h-r)); X = [lado_x(y, z) for z in zs]; x0, z0 = X[-1], zs[-1]; a = np.linspace(0, np.pi/2, 7)[1:]; arc = [(x0-r+r*np.cos(k)-.0, z0+r*np.sin(k)) for k in a]
    m = list(zip(X, zs))+arc; xt, zt = m[-1]; teto = [(xt*k, zt+.035*(1-k*k)) for k in XK]; return np.float32([(x, y, z) for x, z in m+teto+[(-x, z) for x, z in m[::-1]]])
NL = len(ZK)+1; NA = NL+6
def malha():
    P = np.stack([secao(y) for y in YS]); 
    for ax, ay, az, r, f in AMASSOS: d = ln(P-A(ax, ay, az)); P -= (np.exp(-(d/r)**2)*f)[..., None]*np.where(np.abs(P[..., 1:2]) > 1.79, [0, np.sign(ay), 0], np.stack([np.sign(P[..., 0]), 0*P[..., 0], 0*P[..., 0]], -1)).astype(np.float32)
    return P
def norm_grade(P):
    a = np.gradient(P, axis=0); b = np.gradient(P, axis=1); n = np.cross(a, b); q = ln(n); n = n/(q[..., None]+1e-9); c = P-np.float32([0, 0, 1.05])*1.; s = np.sign((n*(c*np.float32([1, .15, 1]))).sum(-1)[q > 1e-7].mean()); return n*s
def casca(p, P, keep, cor_fora, cor_dentro, esp=.026, o=(0, 0, 0), N=None, borda=True):   # grade de pontos com buracos: pele de fora, forro e a espessura nas bordas
    N = norm_grade(P) if N is None else N; I = P-N*esp; h, w = P.shape[:2]; ix = np.arange(h*w).reshape(h, w); i, j = np.nonzero(keep); q = np.stack([ix[i, j], ix[i+1, j], ix[i+1, j+1], ix[i, j+1]], 1); F = np.r_[q[:, [0, 1, 2]], q[:, [0, 2, 3]]]; V = P.reshape(-1, 3); g = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]); F = F[ln(g) > 1e-7]; g = g[ln(g) > 1e-7]
    if (g*N.reshape(-1, 3)[F[:, 0]]).sum(1).mean() < 0: F = F[:, ::-1]
    us, inv = np.unique(F, return_inverse=True); F2 = inv.reshape(F.shape); Vo = (V[us]-A(*o)).astype(np.float32); No = N.reshape(-1, 3)[us].astype(np.float32); Vi = (I.reshape(-1, 3)[us]-A(*o)).astype(np.float32); p.add(Vo, F2, cor_fora(V[us]) if callable(cor_fora) else cor_fora, N=No); p.add(Vi, F2[:, ::-1], cor_dentro(V[us]) if callable(cor_dentro) else cor_dentro, N=-No)
    if borda:
        E_ = np.sort(np.r_[F2[:, [0, 1]], F2[:, [1, 2]], F2[:, [2, 0]]], 1); D = np.r_[F2[:, [0, 1]], F2[:, [1, 2]], F2[:, [2, 0]]]; _, k, c = np.unique(E_, axis=0, return_index=True, return_counts=True); B = D[k[c == 1]]; m = len(B); v = np.concatenate([Vo[B[:, 0]], Vo[B[:, 1]], Vi[B[:, 1]], Vi[B[:, 0]]]); a = np.arange(m); f = np.r_[np.stack([a, a+m, a+2*m], 1), np.stack([a, a+2*m, a+3*m], 1)]; p.add(v, f[:, ::-1], C_['preto']*1.5)
    return p
def lataria(base):                                   # tinta velha: sujeira embaixo, ferrugem nas beiras, desbotado em cima
    def f(V):
        n = noise(V, 5); g = noise(V+7, 22); c = np.broadcast_to(rgb(base), V.shape)*(1+.05*n[:, None]); sujo = sm(.85, .30, V[:, 2]+.12*g); c = mix(c, srgb('4a3a28'), .55*sujo); fer = sm(.62, .25, V[:, 2]+.10*n)*sm(.1, 1.1, g)+.9*sm(1.75, 2.3, g+.4*n); c = mix(c, C_['ferrug'], np.clip(fer, 0, 1)*.85); return c*(.93+.07*sm(1.2, 1.9, V[:, 2]))[:, None]
    return f
rgb = lambda c: C_[c] if isinstance(c, str) and c in C_ else srgb(c) if isinstance(c, str) else np.float32(c)
def dentro(a, y, z, folga=0): return a[0]-1e-3 <= y <= a[1]+1e-3 and a[2]-1e-3 <= z <= a[3]+1e-3
# ---------------------------------------------------------------- atlas: a pintura a mao, adesivos, fotos
UV = dict(faixa=(0, 0, 2048, 320), placa=(0, 512, 512, 640), painel=(512, 512, 1024, 640), aviso=(1024, 512, 1536, 640), **{'ad%d' % k: (k*256, 640, k*256+256, 896) for k in range(8)}, **{'foto%d' % k: (k*256, 896, k*256+256, 1152) for k in range(6)})
def guaxi(d, x, y, r, pelo=(130, 122, 114), roupa=None):
    if roupa: d.ellipse((x-1.1*r, y+.55*r, x+1.1*r, y+2.6*r), fill=roupa)
    for s in (-1, 1): d.polygon([(x+s*.95*r, y-1.05*r), (x+s*.25*r, y-.7*r), (x+s*.95*r, y-.1*r)], fill=pelo)
    d.ellipse((x-r, y-.8*r, x+r, y+.8*r), fill=pelo); [d.ellipse((x+s*.45*r-.4*r, y-.3*r, x+s*.45*r+.4*r, y+.28*r), fill=(24, 20, 18)) for s in (-1, 1)]; [d.ellipse((x+s*.42*r-.15*r, y-.17*r, x+s*.42*r+.15*r, y+.13*r), fill=(245, 240, 228)) for s in (-1, 1)]; [d.ellipse((x+s*.42*r-.07*r, y-.09*r, x+s*.42*r+.07*r, y+.05*r), fill=(10, 8, 8)) for s in (-1, 1)]; d.ellipse((x-.35*r, y+.12*r, x+.35*r, y+.66*r), fill=(228, 220, 204)); d.ellipse((x-.12*r, y+.15*r, x+.12*r, y+.33*r), fill=(20, 16, 16)); d.arc((x-.22*r, y+.25*r, x+.22*r, y+.56*r), 20, 160, (60, 30, 28), max(2, int(r*.07)))
_t = None
def atlas_van():
    global _t
    if _t is not None: return _t
    base = tuple(int(255*v**(1/2.2)) for v in C_['creme_v']); T = Image.new('RGB', (2048, 2048), base); g = np.random.default_rng(5)
    def cel(k, bg): x0, y0, x1, y1 = UV[k]; im = Image.new('RGB', (x1-x0, y1-y0), bg); return im, ImageDraw.Draw(im), im.size
    def cola(k, im, s=1, f=1.): T.paste(gasta(im, s, f).convert('RGB'), UV[k][:2])
    im, d, (w, h) = cel('faixa', base); x = np.linspace(-20, w+20, 200)                       # a faixa pintada no quintal, com escorrido
    for a, b, c in ((.60, .20, (168, 44, 26)), (.74, .10, (224, 156, 34)), (.835, .055, (38, 84, 78))): y = h*(a+.045*np.sin(x/330)+.008*np.sin(x/41)); e = h*b*(1+.10*np.sin(x/73+a*9))/2; d.polygon(list(zip(x, y-e))+list(zip(x[::-1], (y+e)[::-1])), fill=c); [d.line((q, h*(a+.02), q, h*(a+b/2+g.uniform(.02, .10))), c, int(g.integers(3, 8))) for q in g.uniform(0, w, 9)]
    mao(d, w*.50, h*.24, 'PAMONHA DO TIO CIÇO', 104, (150, 116, 60), w*.74, 3); d.line([(w*.12, h*.27), (w*.40, h*.20), (w*.65, h*.28), (w*.89, h*.21)], (120, 30, 22), 11, 'curve')      # nome do antigo dono, riscado
    mao(d, w*.50, h*.60, 'transporte da família', 78, (244, 232, 204), w*.60, 8); [pata(d, w*q, h*.60, 24, (244, 232, 204)) for q in (.13, .19, .82, .88)]; cola('faixa', im, 1, .3)
    im, d, (w, h) = cel('placa', (196, 190, 174)); d.rounded_rectangle((8, 8, w-8, h-8), 14, outline=(40, 36, 32), width=6); d.text((w/2, h*.56), 'FOM-3E07', (30, 28, 30), cabe(d, 'FOM-3E07', ANT, 96, w*.8), 'mm'); cola('placa', im, 2)
    im, d, (w, h) = cel('painel', (22, 20, 18)); [(d.ellipse((x-54, 10, x+54, 118), fill=(12, 11, 10), outline=(150, 140, 120), width=5), [d.line((x+math.sin(a)*40, 64-math.cos(a)*40, x+math.sin(a)*50, 64-math.cos(a)*50), (214, 200, 168), 4) for a in np.linspace(-2.2, 2.2, 9)], d.line((x, 64, x+math.sin(b)*42, 64-math.cos(b)*42), (210, 60, 30), 5)) for x, b in ((80, -.4), (210, -2.1))]; d.rectangle((300, 24, 490, 104), fill=(34, 60, 48)); d.text((395, 64), '88.8', (120, 230, 150), fonte(ANT, 62), 'mm'); T.paste(im, UV['painel'][:2])
    im, d, (w, h) = cel('aviso', (222, 210, 170)); mao(d, w/2, h*.32, 'NÃO COMER NO CARRO', 50, (150, 24, 20), w*.9, 4); mao(d, w/2, h*.72, '(Chonky)', 42, (30, 30, 60), w*.6, 5); cola('aviso', im, 3)
    A_ = [('EU ♥', 'COXINHA', (214, 60, 40), (250, 236, 200)), ('BEBÊ A BORDO', '(é o Chonky)', (236, 186, 30), PT), ('VELOCIDADE', 'controlada pela fé', (40, 90, 140), (240, 236, 220)), ('', '', (70, 130, 80), None), ('BUZINE SE', 'TIVER COMIDA', (240, 232, 210), (150, 24, 20)), ('CLUBE DO', 'PÃO DORMIDO', (120, 60, 110), (250, 230, 150)), ('', '', (236, 120, 30), None), ('SEM FREIO', 'mas com sonhos', PT, AM)]
    for k, (a, b, c, t) in enumerate(A_):
        im, d, (w, h) = cel('ad%d' % k, c)
        if k in (0, 4, 1, 7, 2, 5):
            if '♥' in a: d.text((86, 86), 'EU', t, fonte(ANT, 92), 'mm'); [d.ellipse((x-26, 48, x+26, 100), fill=t) for x in (166, 208)]; d.polygon([(142, 82), (232, 82), (187, 136)], fill=t)
            else: d.text((w/2, 86), a, t, cabe(d, a, ANT, 74, 220), 'mm')
            d.text((w/2, 176), b, t, cabe(d, b, ANT if b.isupper() else COM, 66, 220), 'mm'); d.rectangle((8, 8, 248, 248), outline=t, width=6)
        elif k == 3: guaxi(d, 128, 120, 74); d.arc((20, 20, 236, 236), 0, 360, (240, 232, 210), 8)
        else: pata(d, 128, 130, 92, (250, 236, 200))
        cola('ad%d' % k, im, 10+k)
    for k in range(6):                               # retratos: familia de cada um, praia, a turma, um pao
        im, d, (w, h) = cel('foto%d' % k, (232, 226, 208)); d.rectangle((16, 16, 240, 206), fill=[(150, 178, 190), (196, 170, 120), (120, 150, 110), (176, 140, 130), (90, 110, 140), (200, 190, 160)][k])
        if k == 0: guaxi(d, 88, 104, 40, roupa=(160, 40, 34)); guaxi(d, 168, 100, 42, (150, 140, 130), (90, 60, 110)); guaxi(d, 128, 160, 24, roupa=(220, 160, 40))
        if k == 1: [guaxi(d, x, y, r, roupa=c) for x, y, r, c in ((70, 128, 26, (200, 80, 40)), (118, 140, 20, (60, 110, 160)), (160, 132, 24, (90, 140, 70)), (204, 146, 17, (210, 170, 60)))]
        if k == 2: guaxi(d, 128, 104, 52, (164, 156, 148), (120, 80, 60)); d.arc((92, 84, 128, 118), 0, 360, (40, 36, 36), 4); d.arc((130, 84, 166, 118), 0, 360, (40, 36, 36), 4)
        if k == 3: [guaxi(d, x, 116, 27, roupa=c) for x, c in ((46, (190, 34, 30)), (100, (40, 110, 60)), (154, (214, 150, 30)), (208, (110, 60, 150)))]
        if k == 4: d.rectangle((16, 150, 240, 206), fill=(214, 190, 140)); d.ellipse((186, 34, 220, 68), fill=(250, 230, 150)); guaxi(d, 110, 128, 34, roupa=(220, 90, 60))
        if k == 5: d.ellipse((54, 74, 202, 168), fill=(196, 128, 60)); [d.line((x, 84, x+22, 124), (236, 196, 130), 9) for x in (84, 116, 148)]
        cola('foto%d' % k, im, 30+k, .7)
    _t = np.asarray(T); return _t
def decal(p, k, pts, dy=.0, verso=False, uvw=None):  # pts [h,w,3]: a figura k colada numa superficie
    u0, v0, u1, v1 = (c/2048 for c in UV[k]); h, w = pts.shape[:2]; a, b = np.meshgrid(np.linspace(0, 1, w), np.linspace(0, 1, h)); ix = np.arange(h*w).reshape(h, w); q = np.stack([ix[:-1, :-1], ix[:-1, 1:], ix[1:, 1:], ix[1:, :-1]], -1).reshape(-1, 4); F = np.r_[q[:, [0, 1, 2]], q[:, [0, 2, 3]]]; F = F[:, ::-1] if verso else F; return p.add(pts.reshape(-1, 3), F, m='placa', uv=np.float32(np.stack([u0+(u1-u0)*a, v1+(v0-v1)*b], -1).reshape(-1, 2)))
def no_lado(s, y0, y1, z0, z1, h=5, w=20, solta=.007):   # le da esquerda para a direita de quem olha de fora
    y = np.linspace(y0, y1, w) if s > 0 else np.linspace(y1, y0, w); z = np.linspace(z0, z1, h); Y, Z = np.meshgrid(y, z); return np.stack([s*(lado_x(Y, Z)+solta), Y, Z], -1).astype(np.float32)
def quadradinho(p, k, c, w, h, R, tomba=0.):         # adesivo ou foto plana: R leva -Y para fora
    a = np.float32([[(-w/2, 0, -h/2), (w/2, 0, -h/2)], [(-w/2, 0, h/2), (w/2, 0, h/2)]])@rot('y', tomba).T@R.T+A(*c); return decal(p, k, a)
# ---------------------------------------------------------------- pecas
def grade_casco():
    P = malha(); h, w = P.shape[:2]; K = np.ones((h-1, w-1), bool); PE, PD = ~K, ~K.copy(); porta = [np.zeros_like(K), np.zeros_like(K)]
    yc = (YS[1:]+YS[:-1])/2; zl = [None]+ZK
    for i, y in enumerate(yc):
        for j in range(w-1):
            lado = 0 if j < NL-1 else 1 if j >= w-NL else None
            if lado is not None:
                jj = j if lado == 0 else w-2-j; z0 = ZK[jj-1] if jj else 0; z1 = ZK[jj]; zc = (z0+z1)/2
                if dentro(PORTA, y, zc): K[i, j] = False; porta[lado][i, j] = not dentro(JAN_P, y, zc)
                if dentro(JAN_T, y, zc): K[i, j] = False
            elif -1.18 < y < -.82 and NA <= j < w-NA-1+0 : K[i, j] = False          # para-brisa
    return P, K, porta
def tampa(P, i, bojo, nx=(-1, -.92, -MALA_K, -.5, -.2, .2, .5, MALA_K, .92, 1)):       # fecha a frente ou a traseira com linhas de lado a lado
    S = P[i]; w = len(S); m = w//2+1; D_, E_ = S[:m], S[::-1][:m]; k = (np.float32(nx)+1)/2; G = E_[:, None]*(1-k)[None, :, None]+D_[:, None]*k[None, :, None]; z = np.clip((G[..., 2]-.3)/1.5, 0, 1); G = G.copy(); G[..., 1] += bojo*(1-np.float32(nx)[None]**2)*np.sin(np.pi*np.clip(z*.9+.08, 0, 1)); return G
MALA_J = (2, NL-1)                                   # linhas da tampa traseira: z .50 a 1.62
def casco():
    p = Peca(); P, K, _ = grade_casco(); tinta = lataria('creme_v'); casca(p, P, K, tinta, lambda V: C_['forro']*(1+.15*noise(V, 14)[:, None]))
    G = tampa(P, 0, -.07); N = norm_grade(G); N = N*np.sign(-N[..., 1].mean()); casca(p, G, np.ones((G.shape[0]-1, G.shape[1]-1), bool), tinta, C_['painel'], N=N, borda=False)
    G = tampa(P, -1, .03); N = norm_grade(G); N = N*np.sign(N[..., 1].mean()); k = np.ones((G.shape[0]-1, G.shape[1]-1), bool); k[MALA_J[0]:MALA_J[1], 2:7] = False; casca(p, G, k, tinta, C_['forro'], N=N)
    for s in (-1, 1):                                # faixa pintada em cima de cada lado, adesivos, retrovisor, macaneta, calha
        decal(p, 'faixa', no_lado(s, -.18, 1.72, .652, .936, 5, 26)); [p.rolo((s*(lado_x(np.array(a), 1.74)+.012), a, 1.755), (s*(lado_x(np.array(b), 1.74)+.012), b, 1.755), .008, 'cromo', n=5) for a, b in ((-.60, .5), (.5, 1.62))]
        for c in RODA_Y: t = np.linspace(-.05, np.pi+.05, 21); fio(p, [(s*(lado_x(np.array(c+.36*np.cos(k)), RODA_R+.36*np.sin(k))+.006), c+.36*np.cos(k), RODA_R+.36*np.sin(k)) for k in t], .014, 'painel', 6)
        for c in RODA_Y: tr_(p, [(0, 0), (.36, 0), (.36, .24), (0, .24)], (s*.60, c, RODA_R), 'preto', 20, R=rot('y', -90*s))                 # caixa de roda por dentro
    for k, (s, y, z, w_, t) in {0: (1, 1.30, 1.40, .17, 7), 1: (1, 1.52, 1.27, .15, -9), 3: (-1, .95, 1.42, .18, -5), 5: (-1, 1.20, 1.33, .15, 11), 7: (-1, 1.47, 1.45, .17, 3), 2: (1, .92, 1.31, .16, 4)}.items(): x = s*(lado_x(np.array(y), z)+.008); n = -np.arctan(.105*1.6*max((z-.95)/1.05, 0)**.6/1.05); quadradinho(p, 'ad%d' % k, (x, y, z), w_, w_, rot('z', 90*s)@rot('x', -np.degrees(n)*-1), t)
    # frente: grade cansada, dois farois que nao combinam, para-choque torto
    yf = lambda x, z: NARIZ-.07*(1-(x/.6)**2)*np.sin(np.pi*np.clip((z-.3)/1.5*.9+.08, 0, 1))
    bl(p, (0, yf(0, .70)-.012, .70), (.52, .035, .17), 'painel', None, .012); [bl(p, (0, yf(0, .70)-.034, .64+k*.03), (.50, .012, .010), 'cromo', rot('y', (0, 0, 2.5, 0, -1.5)[k]), .003) for k in range(5)]
    for s in (-1, 1): y0 = yf(s*.44, .72); tr_(p, [(.128, .05), (.128, -.01), (.112, -.028), (.100, -.018), (.030, .012), (0, .014)], (s*.44, y0, .73), ['cromo', 'cromo', 'cromo', 'cromo', srgb('d8d8d0'), srgb('d8d8d0')], 24, R=rot('x', 90)@rot('x', 180)); tr_(p, [(.098, .018), (.07, .036), (0, .044)], (s*.44, y0, .73), np.float32([1, .84, .55])*(1. if s > 0 else .8), 20, 'luz', R=rot('x', 90))
    [tr_(p, [(.03, 0), (.028, .012), (0, .018)], (s*.61, yf(.55, .82)+.03, .82), np.float32([1, .42, .06])*.5, 12, 'luz', R=rot('x', 90)) for s in (-1, 1)]
    fio(p, [(-.86, -1.70, .44), (-.80, -1.86, .435), (-.5, -1.915, .43), (0, -1.93, .425), (.5, -1.915, .415), (.80, -1.85, .39), (.86, -1.69, .385)], .040, 'cromo', 10); quadradinho(p, 'placa', (.02, -1.975, .43), .34, .085, np.eye(3), 3); quadradinho(p, 'ad4', (-.26, yf(.26, .84)-.012, .855), .13, .13, rot('x', 12), -8)
    fio(p, [(-.86, 1.70, .43), (-.78, 1.86, .43), (0, 1.90, .43), (.78, 1.86, .43), (.86, 1.70, .43)], .036, 'cromo', 9); quadradinho(p, 'placa', (0, 1.94, .43), .34, .085, rot('z', 180), -2)
    for s in (-1, 1): bl(p, (s*.735, 1.822, .72), (.075, .03, .17), np.float32([1, .05, .03])*.35, None, .010, 'luz'); bl(p, (s*.735, 1.822, .84), (.075, .03, .05), np.float32([1, .45, .08])*.25, None, .010, 'luz')
    # teto: bagageiro, estepe, colchonete amarrado e a corneta da pamonha
    for s in (-1, 1): fio(p, [(s*.58, -.52, 2.06), (s*.60, -.45, 2.10), (s*.60, 1.35, 2.09), (s*.58, 1.45, 2.05)], .013, 'cromo', 6); [p.rolo((s*.60, y, 1.90), (s*.60, y, 2.09), .010, 'cromo', n=6) for y in (-.42, .45, 1.30)]
    [p.rolo((-.60, y, 2.085), (.60, y, 2.085), .010, 'cromo', n=6) for y in np.arange(-.42, 1.35, .29)]; tr_(p, PNEU, (.22, .98, 2.155), 'pneu', 30); tr_(p, ARO, (.22, .98, 2.155), 'ferrug', 22)
    V = rot('x', 90); tr_(p, [(0, -.52), (.10, -.52), (.125, -.50), (.125, .50), (.10, .52), (0, .52)], (-.33, .78, 2.21), [srgb('b8a888'), srgb('b8a888')]+[srgb('5a7a8a')]*3+[srgb('b8a888')], 20, R=V); [fio(p, [(-.33+.129*np.cos(t), y, 2.21+.129*np.sin(t)) for t in np.linspace(0, 2*np.pi, 17)], .007, 'creme', 5) for y in (.46, 1.10)]
    tr_(p, [(.015, 0), (.03, .05), (.075, .16), (.11, .20), (.112, .206), (.07, .165), (.02, .06), (0, .05)], (.30, -.20, 2.17), 'cromo', 20, R=rot('x', 84)); bl(p, (.30, -.16, 2.13), (.06, .14, .08), 'painel', None, .01)                                                                              # sobrou do antigo dono
    interior(p); return p
PNEU = [(.165, -.075), (.235, -.082), (.275, -.066), (.29, -.040), (.29, .040), (.275, .066), (.235, .082), (.165, .075)]; ARO = [(.17, .060), (.155, .035), (.085, .030), (.075, .055), (.045, .070), (0, .074)]
def roda():                                          # eixo em X, face bonita para +X; serve nos quatro cantos
    p = Peca(); R = rot('y', 90); tr_(p, PNEU, (0, 0, 0), 'pneu', 36, R=R); tr_(p, [(.166, .064), (.150, .040), (.095, .034), (.082, .052), (.050, .066), (0, .070)], (0, 0, 0), ['cromo', 'creme_v', 'creme_v', 'cromo', 'cromo', 'cromo'], 28, R=R); tr_(p, [(.166, -.064), (.15, -.02), (0, -.02)][::-1], (0, 0, 0), 'painel', 24, R=R)
    for k in range(5): a = 2*np.pi*k/5; p.rolo((.040, .115*np.cos(a), .115*np.sin(a)), (.058, .115*np.cos(a), .115*np.sin(a)), .009, 'ferrug' if k == 2 else 'cromo', n=6)
    for k in range(30): a = 2*np.pi*k/30; bl(p, (0, .288*np.cos(a), .288*np.sin(a)), (.070, .018, .008), 'pneu', rot('x', np.degrees(a)-90), .002)
    return p
def assento(p, x, y, tras):
    R = rot('x', -12); c = lambda V: C_['courino']*(1+.18*noise(V, 16)[:, None]); f = lambda q: smin(box(q, (0, 0, 0), (.185, .215, .052), .03), box(q, (0, .235, .27), (.175, .045, .26), .04, rot('x', 12)), .03)-.008*np.exp(-(np.sin(q[..., 0]*42)/.22)**2)*(np.abs(q[..., 0]) < .14)
    V, F = sculpt(f, (-.22, -.21, -.09), (.22, .38, .58), .017); N = grad(f, V, 2e-3); p.add(V+A(x, y, BANCO_Z-.052), F, c(V), N=N); bl(p, (x, y+.02, (PISO+BANCO_Z-.1)/2), (.30, .28, BANCO_Z-.10-PISO), 'painel', None, .01)
    if x > 0: bl(p, (x+.05, y+.178, BANCO_Z+.24), (.13, .008, .035), srgb('b0b0a8'), rot('x', -12)@rot('y', 24), .002)     # fita prateada no rasgo
DZ = .15
def interior(p):
    q = lambda V: C_['painel']*(1.3+.3*noise(V, 12)[:, None]); V = np.float32([(-.80, -1.10, PISO), (.80, -1.10, PISO), (.80, 1.77, PISO), (-.80, 1.77, PISO)]); p.add(V, [(0, 1, 2), (0, 2, 3)], C_['painel']*1.6).add(V-A(0, 0, .05), [(2, 1, 0), (3, 2, 0)], 'preto' and C_['preto']); bl(p, (0, .30, PISO+.004), (.34, .9, .008), srgb('7a2a22'), rot('z', 3), .002)
    [assento(p, x, y, y > 0) for x, y in BANCOS.values()]
    # painel com relogios, radio, bilhete, bonequinho de milho
    f = lambda z: smax(box(z+A(0, 0, DZ), (0, -1.06, .93), (.78, .13, .10), .04), -(z[..., 1]+1.06)*-.5-(1.05-DZ-z[..., 2])*.9-.02, .02); V, F = sculpt(f, (-.80, -1.21, .80-DZ), (.80, -.90, 1.06-DZ), .024); p.add(V, F, C_['painel']*1.3, N=grad(f, V, 2e-3))
    a = np.float32([[(.52, 0, 0), (.20, 0, 0)], [(.52, 0, .08), (.20, 0, .08)]]); a[..., 1] = -.928; a[..., 2] += .905-DZ; decal(p, 'painel', a+A(0, .003, 0)); bl(p, (-.02, -.925, .935-DZ), (.17, .03, .075), srgb('3a3630'), None, .006); bl(p, (-.02, -.908, .952-DZ), (.11, .006, .022), np.float32([.45, 1, .6])*.4, None, .002, 'luz'); [tr_(p, [(0, .014), (.012, .012), (.013, 0)][::-1], (-.02+s*.066, -.908, .922-DZ), 'cromo', 12, R=rot('x', -90)) for s in (-1, 1)]
    bl(p, (-.42, -.924, .93-DZ), (.30, .02, .09), C_['painel']*1.7, None, .006); quadradinho(p, 'aviso', (-.42, -.911, .935-DZ), .22, .055, rot('z', 180), 4); tr_(p, [(0, 0), (.022, 0), (.026, .02), (.022, .055), (.010, .080), (0, .083)], (-.30, -1.03, 1.035-DZ), srgb('e0b030'), 14); tr_(p, [(.032, 0), (.028, .028), (.010, .035)][::1], (-.30, -1.03, 1.035-DZ), srgb('6a8a34'), 6)
    p.rolo((VOL[0], VOL[1]-.01, VOL[2]-.01), (VOL[0], -1.10, .74), .018, 'preto', n=8); fio(p, [(.06, -.66, PISO), (.06, -.70, .56), (.05, -.72, .62)], [.010, .008, .008], 'cromo', 7); tr_(p, [(0, -.022), (.022, 0), (0, .022)], (.05, -.72, .635), 'verm', 14)
    bl(p, (0, -.80, 1.66), (.20, .02, .055), 'preto', rot('x', 12), .008); fio(p, [(0, -.79, 1.64), (.004, -.785, 1.55)], .002, 'creme', 4); t = [(-.0, .05), (.035, .0), (.014, .0), (.045, -.05), (.010, -.05), (.010, -.07), (-.010, -.07), (-.010, -.05), (-.045, -.05), (-.014, .0), (-.035, 0)]; V = np.float32([(x+.004, -.784, z+1.50) for x, z in t]); i = [(0, 2, 1), (0, 9, 2), (0, 10, 9), (2, 4, 3), (2, 9, 4), (9, 7, 4), (9, 8, 7), (4, 7, 6), (4, 6, 5)]; p.add(V, i, srgb('2f7a3a')).add(V+A(0, .003, 0), [k[::-1] for k in i], srgb('2f7a3a'))
    # fotos presas no quebra-sol e na lateral, prateleira de tranqueira la atras
    [quadradinho(p, 'foto%d' % k, (x, y, z), .11, .11, R, t) for k, x, y, z, R, t in ((3, .30, -.735, 1.74, rot('z', 180)@rot('x', -50), 5), (0, .52, -.735, 1.735, rot('z', 180)@rot('x', -50), -6), (2, -.40, -.735, 1.74, rot('z', 180)@rot('x', -50), 4))]
    for k, y, z, t in ((1, .86, 1.36, -5), (4, 1.02, 1.44, 7), (5, .93, 1.22, 3)): quadradinho(p, 'foto%d' % k, (.80, y, z), .12, .12, rot('z', -90), t)
    bl(p, (-.62, 1.30, 1.10), (.34, .80, .025), 'madeira', None, .004); [p.rolo((-.46, y, 1.10), (-.78, y, .92), .010, 'cromo', n=5) for y in (.95, 1.65)]; [p.prod(i, -.62+dx, y, 1.113, g) for i, dx, y, g in ((2, 0, 1.02, 30), (1, .06, 1.16, 200), (6, 0, 1.38, 80))]; tr_(p, [(0, 0), (.09, 0), (.10, .02), (.095, .14), (.08, .16), (.082, .165), (.07, .15), (0, .15)], (.55, 1.45, PISO), srgb('b04a22'), 18)
    bl(p, (.52, 1.05, PISO+.12), (.36, .30, .24), 'papelao', rot('z', 8), .006); bl(p, (.50, 1.05, PISO+.30), (.27, .22, .12), 'papelao2', rot('z', -14), .006); p.cx(0, .55, 1.80, .30, .07, .015, np.float32([1, .82, .5])*.35, 'luz')
def porta(lado):                                     # lado 0 = esquerda (+X), origem na dobradica: frente da porta, embaixo
    s = 1 if lado == 0 else -1; P, _, Q = grade_casco(); N = norm_grade(P); o = DOBR[lado]; p = Peca(); tinta = lataria('creme_v' if lado == 0 else 'porta'); casca(p, P+N*.004, Q[lado], tinta, lambda V: C_['forro']*.8, .034, o, N); w = lambda y, z, d=0: A(s*(lado_x(np.array(y), z)+d), y, z)-A(*o)
    y0, y1, z0, z1 = JAN_P; fio(p, [w(y, z, .004) for y, z in ((y0, z0), (y1, z0), (y1, z1), (y0, z1), (y0, z0))], .011, 'preto', 6); fio(p, [w(-.36, .89, .012), w(-.36, .89, .040), w(-.27, .885, .040), w(-.27, .885, .012)], .009, 'cromo', 6)
    fio(p, [w(-.84, 1.02, .0), w(-.86, 1.06, .10)], .009, 'cromo', 6); bl(p, w(-.86, 1.10, .16), (.12, .03, .15), 'cromo', None, .010); bl(p, w(-.843, 1.10, .16), (.10, .004, .13), srgb('9ab0b8'), None, .002); bl(p, w(-.52, .72, -.05), (.03, .42, .05), 'forro', None, .010); fio(p, [w(-.62, .90, -.03), w(-.62, .90, -.055), w(-.66, .94, -.06)], .007, 'cromo', 6)
    if lado == 0: decal(p, 'ad6', no_lado(1, -.66, -.50, .60, .76, 2, 2, .012)-A(*o))
    else: decal(p, 'ad3', no_lado(-1, -.70, -.50, .58, .78, 2, 2, .012)-A(*o))
    return p
DOBR = [tuple(float(v) for v in (s*(lado_x(np.array(PORTA[0]), .9)-.015), PORTA[0], PORTA[2])) for s in (1, -1)]
def mala():                                          # tampa traseira, dobradica em cima; abre girando em X
    P, _, _ = grade_casco(); G = tampa(P, -1, .03); N = norm_grade(G); N = N*np.sign(N[..., 1].mean()); k = np.zeros((G.shape[0]-1, G.shape[1]-1), bool); k[MALA_J[0]:MALA_J[1], 2:7] = True; k[JV[0]:JV[1], 3:6] = False; o = MALA_O; p = Peca(); casca(p, G+N*.004, k, lataria('creme_v'), C_['forro']*.8, .034, o, N); y = 1.835
    for q, x, z, w_, t in (('ad1', -.36, .86, .17, -6), ('ad4', .30, .85, .16, 5), ('foto5', .02, .76, .10, 12)): quadradinho(p, q, A(x, y+.012-.02*(abs(x) > .2), z)-A(*o), w_, w_, rot('z', 180), t)
    fio(p, [A(-.07, y+.01, .60)-A(*o), A(-.07, y+.045, .60)-A(*o), A(.07, y+.045, .60)-A(*o), A(.07, y+.01, .60)-A(*o)], .010, 'cromo', 6); return p
JV = (9, 12); MALA_O = (0., 1.80, 1.62)
def volante():                                       # origem no cubo; o plano do aro e perpendicular ao eixo Y local ja inclinado
    p = Peca(); R = rot('x', -90+VOL_INC); t = np.linspace(0, 2*np.pi, 33); fio(p, [R@A(.150*np.cos(k), .150*np.sin(k), 0) for k in t], .0125, 'preto', 8); [fio(p, [R@A(.03*np.cos(k), .03*np.sin(k), -.012), R@A(.145*np.cos(k), .145*np.sin(k), 0)], .009, 'cromo', 6) for k in (np.pi*.5+np.pi, .25, np.pi-.25)]; tr_(p, [(.042, -.012), (.040, .010), (.020, .020), (0, .022)], (0, 0, 0), 'painel', 18, R=R); fio(p, [R@A(.150*np.cos(k), .150*np.sin(k), 0) for k in np.linspace(.5, 1.1, 6)], .0165, srgb('b04a22'), 8); return p
def vidros():                                        # so os vidros parados: para-brisa e janelas de tras (ponha um material translucido)
    p = Peca(); P = malha(); w = P.shape[1]; i = [k for k, y in enumerate(YS) if -1.181 <= y <= -.819]; G = P[i[0]:i[-1]+1, NA:w-NA]; N = norm_grade(P)[i[0]:i[-1]+1, NA:w-NA]; G = G-N*.012; h, w2 = G.shape[:2]; ix = np.arange(h*w2).reshape(h, w2); q = np.stack([ix[:-1, :-1], ix[1:, :-1], ix[1:, 1:], ix[:-1, 1:]], -1).reshape(-1, 4); p.add(G.reshape(-1, 3), vira(G.reshape(-1, 3), np.r_[q[:, [0, 1, 2]], q[:, [0, 2, 3]]], A(0, -1, .5)), srgb('a8c0c0')*.6)
    for s in (-1, 1): Q = no_lado(s, *JAN_T[:2], *JAN_T[2:], 2, 2, -.012); p.add(Q.reshape(-1, 3), vira(Q.reshape(-1, 3), np.array([(0, 1, 3), (0, 3, 2)]), A(s, 0, 0)), srgb('a8c0c0')*.6)
    return p
def vira(V, F, d): F = np.asarray(F); n = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]); return np.where((n@np.float32(d) < 0)[:, None], F[:, ::-1], F)
def pecas(): L.placas = atlas_van; return dict(VanCasco=casco(), VanPortaE=porta(0), VanPortaD=porta(1), VanMala=mala(), VanRoda=roda(), VanVolante=volante(), VanVidros=vidros())
def medidas():
    f = lambda v: '(%.3f, %.3f, %.3f)' % tuple(v); o = ['VAN (metros do modelo: nariz em -Y, esquerda = +X; na Unreal x, -y, z em cm)', 'dobradica porta E '+f(DOBR[0])+'  abre girando em Z: %+d (modelo)' % -68, 'dobradica porta D '+f(DOBR[1])+'  %+d' % 68, 'dobradica mala '+f(MALA_O)+'  abre girando em X, +95 no modelo (sobe para tras)']
    o += ['roda %s %s' % (n, f((s*RODA_X, y, RODA_R)))+('  (gire 180 em Z)' if s < 0 else '') for n, s, y in (('dianteira E', 1, RODA_Y[0]), ('dianteira D', -1, RODA_Y[0]), ('traseira E', 1, RODA_Y[1]), ('traseira D', -1, RODA_Y[1]))]; o += ['farol E (0.440, -1.880, 0.730)  farol D (-0.440, -1.880, 0.730)  lanternas (+-0.735, 1.840, 0.720)', 'volante '+f(VOL)+'  gira no eixo da coluna: direcao '+f(rot('x', -90+VOL_INC)@A(0, 0, 1)), 'luz de teto (0, 0.55, 1.78)  piso z %.2f' % PISO]
    return o+['banco %s %s  = origem do ator (topo do assento; quadril 7,5 cm acima, z .62; clipe Sentado: ator em z .265), olhando para -Y' % (n, f((x, y, BANCO_Z))) for n, (x, y) in BANCOS.items()]
if __name__ == '__main__':
    d = pecas(); print('\n'.join(medidas())); [print('%-12s %6d tris' % (n, sum(len(x[1]) for l in p.b.values() for x in l))) for n, p in d.items()]
    if sys.argv[1] == 'medidas': open(sys.argv[2], 'a').write('\n'.join(medidas())+'\n\n')
    elif sys.argv[1] == 'previa':
        im = []; aberto = sys.argv[3:] == ['aberta']
        for e, at, fv in (((3.1, -4.6, 1.7), (0, -.1, .95), 34), ((-4.0, 3.4, 2.3), (0, .1, .95), 34), ((0, -1.5, 1.15), (0, .1, 1.02), 80), ((1.5, .3, 1.2), (0, -.35, .95), 80)):
            c = Cena(); Cena.tex = np.ascontiguousarray(np.concatenate([cv2.resize(atlas(), (2048, 2048), interpolation=cv2.INTER_AREA), atlas_van()], 1)); em_cena(c, Peca().cx(0, 0, -.05, 16, 16, .05, C_['concreto']*.5)); em_cena(c, d['VanCasco'])
            ab = (68, 68, 95) if e[1] > 0 and e[0] > 0 else (0, 0, 0)
            for n, o, R in (('VanPortaE', DOBR[0], rot('z', -ab[0])), ('VanPortaD', DOBR[1], rot('z', ab[1])), ('VanMala', MALA_O, rot('x', ab[2])), ('VanVolante', VOL, np.eye(3)), *[('VanRoda', (s*RODA_X, y, RODA_R), rot('z', 0 if s > 0 else 180)) for s in (-1, 1) for y in RODA_Y]):
                q = Peca(); q.b = {m: [((V@R.T).astype(np.float32), F, (N@R.T).astype(np.float32), C, u) for V, F, N, C, u in l] for m, l in d[n].b.items()}; em_cena(c, q, o)
            c.h = []; lz = [(3, -5, 5, .5, 60, 58, 52), (-4, 3, 4.5, .5, 45, 46, 50), (0, .4, 1.75, .1, .8, .6, .4)]; im.append(np.ascontiguousarray(tone(render(c, 640, 420, 10, e, at, fv, lz, sky=(.10, .11, .13, .16, .16, .17), depth=4), 1.3)))
        cv2.imwrite(sys.argv[2], np.vstack([np.hstack(im[:2]), np.hstack(im[2:])])[..., ::-1])
    else: glb(d, sys.argv[1])
