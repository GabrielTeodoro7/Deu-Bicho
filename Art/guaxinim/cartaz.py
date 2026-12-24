"""Arte-chave: os quatro fogem do HappyMart com a comida e o Fiscal enche a porta. E arte promocional, nao e imagem do jogo.
python3 cartaz.py saida.png largura altura amostras     largura < altura troca para o enquadramento vertical
A escultura, o esqueleto e as cores sao os do jogo; aqui o pelo vai fio a fio, que o GLB nao aguenta. Primeira vez: uns minutos, depois sai do cache."""
import sys, os, pickle, tempfile
from concurrent.futures import ProcessPoolExecutor
import titulo as T, atuacao as AT, bichos as BI, cozinha as CZ
from titulo import *
from titulo import B_ as B
from atuacao import pose, pisa, mE, mD, IX, R3
MOD_ = Path('/mnt/user-data/outputs/DeuBicho/Modelos'); DENS = float(os.environ.get('FIOS', .5)); SEG = (4, 4, 2, 5, 2); QUEM = ('Bandit', 'Chonky', 'Sneaky', 'Sparky')
def molde(nome):                                     # malha + pelo fio a fio, com pesos, no espaco parado do jogo
    f = Path(tempfile.gettempdir())/('cartaz_%s_%g.pkl' % (nome, DENS))
    if f.exists(): return pickle.loads(f.read_bytes())
    fios = []; g = GV.guaxinim; GV.guaxinim = lambda *a: (lambda c: (fios.extend(c.h), c)[1])(g(*a)); BI.E.MATS['pelo'] = MATS['pele']
    c, W, _ = GV.modelo(1., 0, DENS) if nome == 'Bandit' else BI.cria(nome, 1., 0, DENS); b = BI.BICHOS.get(nome); H = []
    for n, h, s in zip(('Cabeca', 'Corpo', 'Maos', 'Rabo', 'Moletom'), fios, SEG):
        m = len(h)//s; w = GV.pesos_(n, h[:m, :3], GV.ossos_()); h = h.copy()
        for k in (0, 3): v = h[:, k:k+3]; v = v if b is None or n == 'Rabo' else (b['bico'] if n == 'Cabeca' else b['tronco'])(v); h[:, k:k+3] = np.c_[v[:, :2], GV.estica(v[:, 2])]
        H.append((n, h, np.tile(w, (s, 1)).astype(np.float32)))
    o = [(*p, w) for p, w in zip(c.p, W)], H; f.write_bytes(pickle.dumps(o)); return o
def tinge(C, t): r = np.clip((C[:, 0]*.38-C[:, 1:].max(1))*45, 0, 1)[:, None]; return C*(1-r)+np.float32(t)*C[:, :1]*1.15*r
def pe(P, E_, D_): pisa([P], E=E_[0], D=D_[0], bE=lambda f: E_[1:], bD=lambda f: D_[1:]); return P    # (y, altura, bico)
def solta(p, c, R=None, k=1.):                       # peca centrada em c, girada: comida que vai no colo
    V = np.concatenate([q[0] for l in p.b.values() for q in l]); m = (V.min(0)+V.max(0))/2; R = np.eye(3) if R is None else R; o = Peca()
    for t, l in p.b.items(): o.b[t] = [(((V-m)*k@R.T+A(*c)).astype(np.float32), F, N@R.T, C, u) for V, F, N, C, u in l]
    return o
def prod(i, c, R=None, k=1.): return solta(Peca().prod(i, 0, 0, 0), c, R, k)
def pao(c, R, L_=.17, r=.055):                       # filao com talhos
    f = lambda q: ell(q, (0, 0, 0), (L_, r, r*.8))-.0025*noise(q, 22)+.007*np.exp(-(((q[..., 0]*.8+q[..., 1]*.5+.5) % .058-.029)/.007)**2)*sm(0, .02, q[..., 2])*sm(L_, L_*.7, np.abs(q[..., 0]))
    V, F = sculpt(f, (-L_-.02, -r-.02, -r-.02), (L_+.02, r+.02, r+.02), .003); N = normals(V, F); t = cavidade(V, F, N, 6)
    return solta(Peca().add(V, F, mix(mix(srgb('dc9440'), srgb('b06a24'), sm(-1, 1, noise(V, 12))), srgb('fbe6b4'), sm(.0002, .0009, t)*(V[:, 2] > 0)), N=N), c, R)
def sacola():                                        # saco de papel com tres baguetes para fora
    p = Peca(); [p.add(V, F, C, m, u, N) for x, y, g_ in ((-.035, 0, -9), (.03, .015, 5), (.005, -.03, 16)) for m, l in pao((x+g_*.0016, y, .19), R3(0, -90+g_, 0), .15, .032).b.items() for V, F, N, C, u in l]
    f = lambda q: np.maximum(np.abs(box(q, (0, 0, .09), (.078, .058, .10), .016)-.006*noise(q*A(1, 1, .4), 26))-.003, q[..., 2]-.176-.006*np.sin(q[..., 0]*190)); V, F = sculpt(f, (-.1, -.08, -.03), (.1, .08, .2), .0035); return p.add(V, F, srgb('9a6a3a')*.75*(1+.12*noise(V, 30))[:, None])
# ---------------------------------------------------------------- quem corre, como e com o que. Espaco do bicho: frente -Y, +X e a esquerda dele
def bandit():
    P = pose((15, 0, -8), (0, 0, -.045), (7, 0, 5), (6, 0, 12), (-20, -5, 2), 9, mE(.10, -.235, .60, (-1, -.35, .1), (0, 1, .2), (.9, -.1, -.5)), mD(.25, -.27, .66, (-.1, -1, .05), (.7, 0, -.7), (-.9, .2, -.5)), (-16, 0, 14))
    return dict(P=pe(P, (.20, .10, 62), (-.12, 0, -8)), olhar=(-.10, -1, .02), cor=(1, .07, .05), esc=(1.05, 1.02, 1.05), tem=[('TiLanterna', 'maoD')], leva=[prod(3, (.115, -.215, .665), R3(12, 14, 8), 1.15), prod(8, (.215, -.13, .62), R3(18, 24, 0), .9)])
def chonky():
    P = pose((8, -4, 6), (0, 0, -.06), (4, 0, 4), (2, 0, 4), (-3, 7, 12), 20, mE(.07, -.325, .51, (-1, -.2, .15), (0, 1, .1), (.95, 0, -.4)), ((-.29, -.18, .74), (-.6, .3, -1), ((-.25, -.1, 1), (0, -1, 0))), (-10, 0, -14))
    return dict(P=pe(P, (-.10, 0, -6), (.17, .08, 55)), olhar=(-.16, -1, .0), cor=(.95, .55, .05), esc=(1.16, 1.18, .97), tem=[('TiBone', 'cabeca')], leva=[prod(6, (-.075, -.275, .60), R3(-6, -10, -6), .95), solta(sacola(), (.115, -.245, .57), R3(0, 16, 0))])
def sneaky():
    P = pose((13, 0, 10), (0, 0, -.03), (7, 0, 8), (5, 0, 16), (-10, 4, 18), 8, mE(.07, -.24, .60, (-1, -.4, .1), (0, 1, .1), (.9, .1, -.4)), mD(.07, -.25, .53, (1, -.4, .1), (0, 1, .1), (-.9, .1, -.4)), (-20, 0, -12))
    return dict(P=pe(P, (-.15, 0, -10), (.20, .13, 66)), olhar=(-.05, -1, .05), cor=(.12, .42, .16), esc=(.97, .97, 1.08), tem=[('TiOculos', 'cabeca')], leva=[prod(0, (.01, -.30, .655), R3(-8, 10, 0), 1.35)])
def sparky():
    P = pose((4, 5, -4), (0, 0, -.03), (2, 0, 0), (-2, 0, -4), (-16, -8, -6), 30, ((.27, -.19, .70), (.5, .3, -1), ((.35, -.2, 1), (0, -1, 0))), ((-.27, -.20, .67), (-.5, .3, -1), ((-.45, -.2, 1), (0, -1, 0))), (-26, 0, 10))
    return dict(P=pe(P, (.18, .12, 60), (-.13, 0, -10)), olhar=(-.12, -1, .06), cor=(.42, .14, .75), esc=(.88, .88, .84), tem=[('TiFones', 'cabeca')], leva=[])
FAZ = dict(Bandit=bandit, Chonky=chonky, Sneaky=sneaky, Sparky=sparky)
def entra(d, H, nome, m, ps, x, y, yaw, k=1.):
    b = FAZ[nome](); pc, fios = m; P = b['P']; e = np.float32(b['esc'])*k; Rz = rot('z', yaw)
    if nome == 'Bandit':                             # a mao gira ate a lanterna apontar para o facho
        M = matrizes(B, P); V = np.concatenate([q[0] for q in ps['TiLanterna'].b['luz']]); W = np.concatenate([q[0] for q in ps['TiLanterna'].b['cor']]); a = M[IX['maoD']][:3, :3]@un(V.mean(0)-W.mean(0)); f = un(Rz.T@A(*FACHO)); v = np.cross(a, f); K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); G_ = M[IX['antebracoD']][:3, :3]; P['maoD'] = (G_.T@(np.eye(3)+K+K@K/(1+a@f))@M[IX['maoD']][:3, :3], (0, 0, 0))
    M = matrizes(B, P); pele_ = [(p, *posar(p[1], p[3], p[6], M)) for p in pc]; z = min(v[:, 2].min() for p, v, _ in pele_)
    mundo_ = lambda v: ((v-A(0, 0, z))*e)@Rz.T+A(x, y, 0); gira_ = lambda n: un((n/e)@Rz.T)
    h, w = next((h, w) for n, h, w in fios if n == 'Corpo'); raiz = cKDTree(h[:len(h)//4, :3])     # corpo sem pelo e o que mora debaixo da roupa: se a manga abre, aparece pano
    olho = R_vec((-.10, -1, .03), b['olhar'])
    for (n, V, F, N, C, m_, w), v, nn in pele_:
        if n == 'Olho': c = (V.min(0)+V.max(0))/2; v, nn = posar(((V-c)@olho.T+c).astype(np.float32), (N@olho.T).astype(np.float32), w, M)
        d.add(n, mundo_(v), F, tinge(C, b['cor']) if n == 'Moletom' else mix(C, np.float32(b['cor'])*.16, sm(.008, .014, raiz.query(V)[0])) if n == 'Corpo' else C, m_ if m_ in MATS and m_ != 'pelo' else 'pele', gira_(nn))
    for n, h, w in fios:
        h = h.copy(); L_ = np.einsum('vb,bij->vij', w, M.astype(np.float32))
        for q in (0, 3): h[:, q:q+3] = mundo_(np.einsum('vij,vj->vi', L_[:, :3, :3], h[:, q:q+3])+L_[:, :3, 3])
        if n == 'Moletom': h[:, 8:11] = tinge(h[:, 8:11], b['cor'])
        H.append(h)
    for q, osso in [(ps[t], o) for t, o in b['tem']]+[(p, None) for p in b['leva']]:
        Mo = np.eye(4) if osso is None else M[IX[osso]]
        for mt, l in q.b.items():
            for V, F, N, C, u in l: d.add('leva', mundo_(V@Mo[:3, :3].T+Mo[:3, 3]), F, np.asarray(C)*(9 if mt == 'luz' else 1), 'luz' if mt == 'luz' else 'lata' if u is not None else 'plastico', gira_(N@Mo[:3, :3].T), None if u is None else u*np.float32([.5, 1]))
    if nome == 'Chonky':                             # frigideira erguida pelo cabo
        m_ = M[IX['maoD']]; c = (m_@np.r_[(A(*B['maoD'][1])+A(*B['maoD'][2]))/2, 1])[:3]; R = R3(0, -16, 150)@R3(-90, 0, 0)
        for mt, l in CZ.frigideira().b.items():
            for V, F, N, C, u in l: d.add('frig', mundo_((V*1.15-A(0, .27, .058))@R.T+c), F, C, 'metal', gira_(N@R.T))
    return mundo_, M
def R_vec(a, b): a, b = un(A(*a)), un(A(*b)); v = np.cross(a, b); K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3)+K+K@K/(1+a@b)
# ---------------------------------------------------------------- a loja: vao aceso em vermelho, vitrines escuras dos lados
verm_ = np.float32([1, .045, .03])
def loja_(larg=3.1, alt=2.70):
    p, g = Peca(), np.random.default_rng(3); cz = srgb('3a3f48')*.5; a = larg/2
    for s in (-1, 1): p.cx(s*(a+.10), 0, 0, .20, .34, alt+.1, 'preto')
    p.cx(-a-.65, .12, 0, .9, .3, alt, cz).cx(-a-1.0, 1.8, 0, .25, 3.6, 3.9, cz*.6)   # a loja acaba logo a esquerda: ali e noite
    m = a+4.2; p.cx(m, .12, 0, 8, .3, .55, cz).cx(m, 2.6, .4, 8, .05, 2.8, verm_*.028, 'luz'); [p.cx(x, .05, .5, .09, .2, 2.7, 'preto') for x in np.arange(a+.2, a+8, 1.6)]
    for x in np.arange(a+1., a+8, 2.0): p.cx(x, 1.3, 0, 1.7, .5, .3, 'preto'); [(p.cx(x, 1.3, z, 1.7, .5, .03, 'aco'), [p.cx(x-.8+q*.17+.08, 1.2, z+.03, .15, .3, g.uniform(.2, .42), srgb(str(g.choice(['b3241c', 'd98c1c', '2b4a6b', '3f6b4a', 'c9b48a'])))) for q in range(9) if g.random() < .85]) for z in (.55, 1.05, 1.55, 2.05)]
    e = -a-1.1; w = 11.; p.cx(e+w/2, 0, alt, w, .5, 1.1, cz*.8).cx(e+w/2, .6, alt+1.1, w+.2, 1.8, .12, 'preto'); letra3d(p, 'HAPPYMART', 2.2, alt+.10, -.36, .08, neon*.36); letra3d(p, 'HAPPYMART', 2.2, alt+.10, -.29, .05, C_['preto'], 'cor')
    u, z = np.meshgrid(np.linspace(-1, 1, 41), np.linspace(0, 1, 41)); i = (np.arange(40)[:, None]*41+np.arange(40)).ravel(); q = np.exp(-(u/.55)**2-((z-.50)/.30)**2)     # o fundo do corredor aceso, mais forte atras dele
    p.add(np.stack([u*3.5, 0*u+5, z*5], -1).reshape(-1, 3), np.r_[np.stack([i, i+1, i+42], 1), np.stack([i, i+42, i+41], 1)], (verm_*(.018+.15*q[..., None])+np.float32([.04, .012, .002])*q[..., None]**3).reshape(-1, 3), 'luz')
    for s in (-1, 1):
        for k in range(3): y = 1.2+k*1.3; p.cx(s*(a+.15), y, 0, .5, 1.1, 2.3, 'preto'); [p.cx(s*(a-.06), y-.5+q*.2, z, .12, .17, g.uniform(.18, .34), 'preto') for z in (.5, 1., 1.5, 2.) for q in range(6)]
    return p
FACHO = un(A(-.06, -1, -.42))
def ceu_(d, sobe, y=46):                                   # o ceu do titulo em malha fina, porque o tracador nao tem textura que brilha
    t = T.ceu(1024, 512); m, r = 400, 200; a, b = np.meshgrid(np.linspace(0, 1, m+1), np.linspace(0, 1, r+1)); c = cv2.remap(t, (a*1023).astype(np.float32), ((1-b)*511).astype(np.float32), cv2.INTER_AREA); i = (np.arange(r)[:, None]*(m+1)+np.arange(m)).ravel()
    d.add('Ceu', np.stack([CEU_X+1.7*sobe+(a-.5)*T.CEU[0], 0*a+y, T.CEU[2]+b*T.CEU[1]+CEU_Z+sobe], -1).reshape(-1, 3), np.r_[np.stack([i, i+1, i+m+2], 1), np.stack([i, i+m+2, i+m+1], 1)], c.reshape(-1, 3)*1.1, 'luz')
CEU_X, CEU_Z = -41., -13.6
LX, LY = .55, 4.6                                    # meio da porta
CAM = dict(h=dict(olho=(.05, -4.3, .46), alvo=(.05, 0, .86), fov=27.5), v=dict(olho=(.0, -4.9, .50), alvo=(.02, 0, 1.12), fov=50))
LUGAR = dict(h=dict(Bandit=(-.16, -.40, -4), Chonky=(-1.04, .05, 12), Sneaky=(.70, .12, -6), Sparky=(1.30, -.42, -14)), v=dict(Bandit=(-.22, -.50, -4), Chonky=(-.88, .20, 12), Sneaky=(.38, .15, 4), Sparky=(.74, -.62, 22)))
def cena(v):
    d, H = Cena(), []; ps = {n: T.VESTE[n][2]() for n in ('TiLanterna', 'TiBone', 'TiOculos', 'TiFones')}; Cena.tex = np.ascontiguousarray(np.concatenate([cv2.resize(atlas(), (2048, 2048), interpolation=cv2.INTER_AREA), placas_()], 1))
    with ProcessPoolExecutor(2, max_tasks_per_child=1) as ex: M = dict(zip(QUEM, ex.map(molde, QUEM)))       # bichos.cria mexe em globais: um processo por bicho
    p = [entra(d, H, n, M[n], ps, *LUGAR[v][n]) for n in QUEM]; d.h = H; m_, mt = p[0]; boca = m_((mt[IX['maoD']]@np.r_[np.concatenate([q[0] for q in ps['TiLanterna'].b['luz']]).mean(0), 1])[None, :3])[0]
    ceu_(d, 13 if v == 'v' else 0); d.add('Chao', *box_mesh_(), srgb('2c2f36'), 'piso'); em_cena(d, loja_(), (LX, LY, 0)); em_cena(d, T.cartaz_(), (LX-2.18, LY-.06, 1.52), 0, .92)
    o, _ = T.boneco(str(MOD_/'Fiscal.glb'), 'Espiar', 48); k = 2.62/max(V[:, 2].max() for V, *_ in o)                # cabe na porta por um triz; pele escura: aqui ele e so contorno e olhos
    [d.add('f', V*k@rot('z', 8).T+A(LX-.25, LY-.15, 0), F, (np.float32([14, 5, 1.2])+0*C if m == 'luz' else C*.10), m if m in MATS else 'pele', N@rot('z', 8).T) for V, F, C, N, m in o]
    [em_cena(d, prod(i, (x, y, z), R3(*r)), (0, 0, 0)) for i, x, y, z, r in ((2, -.62, -1.0, .046, (90, 0, 60)), (5, .55, -1.05, .022, (0, 0, 20)), (9, 1.2, .9, .032, (-90, 0, 30)))]
    return d, boca
def box_mesh_(): return np.array([(-40, -9, 0), (40, -9, 0), (40, 46, 0), (-40, 46, 0)], np.float32), np.array([(0, 1, 2), (0, 2, 3)])
def luzes(b): return [(-3.8, 2.6, 4.2, .4, 26, 50, 120), (LX, LY+1.6, 2.6, .3, 70, 3.5, 2), (LX, LY+1.6, 1.0, .3, 70, 3.5, 2), (3.6, 2.2, 2.6, .3, 40, 2.2, 1.5), (-.4, 2.6, 2.9, .3, 26, 1.5, 1),
    (-.35, -2.5, .62, .14, 6.0, 3.6, 1.7), (1.3, -2.5, 1.1, .2, 3.4, 2.0, 1.0), (-1.35, -2.2, .75, .16, 5.2, 3.3, 1.8), (*(b+FACHO*.55), .05, 1.1, .74, .38)]
def projeta(q, c, w, h): o, a = A(*c['olho']), A(*c['alvo']); f = un(a-o); r = un(np.cross(f, A(0, 0, 1))); u = np.cross(r, f); s = np.tan(np.radians(c['fov'])/2); k = q-o; return w/2+(k@r)/(k@f)/s*h/2, h/2-(k@u)/(k@f)/s*h/2
def facho(img, b, c):                                # cone de poeira na luz: soma por cima, porque o tracador nao tem volume
    h, w = img.shape[:2]; m = np.zeros((h, w), np.float32); R = np.linalg.svd(np.outer(FACHO, FACHO))[0][:, 1:]; t = np.linspace(0, 2*np.pi, 24)
    for k in np.linspace(.0, 1.5, 60):
        pt = np.array([projeta(b+FACHO*k+(.045+.21*k)*(R[:, 0]*np.cos(q)+R[:, 1]*np.sin(q)), c, w, h) for q in t], np.float32); g = np.zeros_like(m); cv2.fillConvexPoly(g, cv2.convexHull(pt.astype(np.int32)), 1.); m += g*np.exp(-k*2.4)/60
    m = cv2.GaussianBlur(m, (0, 0), h/90); x, y = projeta(b, c, w, h); yy, xx = np.mgrid[:h, :w]; r = np.hypot(xx-x, yy-y)/min(h, w*.75); return img+(m*.9+.35*np.exp(-(r/.035)**2)+.10*np.exp(-r/.07))[..., None]*np.float32([1, .72, .40])
def logo_(im, caixa):                                # caixa = (x, y, largura) em fracao da largura
    l = cv2.imread(str(MOD_/'MenuLogo.png'), -1).astype(np.float32)/255; l = l[60:1130, 90:2290]; h, w = im.shape[:2]; n = int(caixa[2]*w); l = cv2.resize(l, (n, int(n*l.shape[0]/l.shape[1])), interpolation=cv2.INTER_AREA); x, y = int(caixa[0]*w), int(caixa[1]*w); s = im[y:y+l.shape[0], x:x+n]; s[:] = (s*(1-l[..., 3:])+l[..., :3]*255*l[..., 3:]+.5).astype(np.uint8); return im
LOGO = dict(h=(.015, .012, .315), v=(.07, .05, .86))
def acaba(saida, v):                                 # da luz crua para a imagem: pontos soltos, facho, tom, ruido, logo
    z = np.load(saida+'.npz'); a = np.minimum(z['luz'], 12).astype(np.float32); m = cv2.medianBlur(a, 3); k = a.max(-1) > 1.7*m.max(-1)+.04; a[k] = m[k]; a = facho(a, z['boca'], CAM[v])
    t = cv2.fastNlMeansDenoisingColored(tone(a, 1.25, .05)[..., ::-1].copy(), None, 2.5, 6, 5, 15); cv2.imwrite(saida, logo_(t, LOGO[v]))
if __name__ == '__main__':
    saida, w, h, spp = sys.argv[1], *map(int, sys.argv[2:5]); v = 'h' if w > h else 'v'; c = CAM[v]; n = max(1, spp//16)
    if 'acaba' not in sys.argv:                      # em passadas, para nao perder tudo se cair no meio
        d, b = cena(v); s = np.zeros((h, w, 3))
        for k in range(n): s += np.minimum(render(d, w, h, min(spp, 16), c['olho'], c['alvo'], c['fov'], luzes(b), sky=(.004, .006, .012, .030, .006, .010), ap=.006, foco=4.1, fog=.010, depth=4, seed=1+k), 12); np.savez(saida+'.npz', luz=(s/(k+1)).astype(np.float32), boca=b); print('passada', k+1, 'de', n, flush=True)
    acaba(saida, v)
