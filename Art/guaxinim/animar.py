"""O susto: 7 s a 12 quadros (engasgado de proposito).  python3 animar.py pasta larg alt spp qualidade [quadros a,b,c | todos]"""
from esqueleto import *
from produtos import Lote, gondola
import cv2, time
FPS, N = 12, 90
rr = np.random.default_rng(8); TR_ = rr.normal(size=(N+1, 40)).astype(np.float32)
def chave(f, ks): x = [k[0] for k in ks]; return float(np.interp(f, x, [k[1] for k in ks]))
def pose(f):
    t = TR_[f]; vivo = 14 <= f; estr = sm(30, 54, f); aber = sm(50, 60, f)
    mand = chave(f, [(0, -37), (49, -37), (51, -20), (52, -26), (55, 2), (58, 12), (90, 14)])+t[0]*(.5+2.2*aber)
    # cabeca: caida -> estala para cima em 1 quadro -> tomba devagar alem do possivel -> gira
    rx = chave(f, [(0, 50), (13, 52), (14, -8), (15, 3), (30, 0), (72, 0), (90, -6)]); ry = chave(f, [(0, -10), (13, -10), (14, -6), (30, -10), (36, 30), (37, 24), (46, 78), (47, 92), (56, 96), (66, 100), (73, 165), (90, 178)]); rz = chave(f, [(0, 12), (13, 14), (14, 0), (90, 0)])
    k = (.8+2.*estr)*(.15 if 16 <= f < 31 else 1); P = dict(mandibula=(girocab(rx=mand), (0, 0, 0)), cabeca=(girocab(rx+t[1]*k, ry+t[2]*k*1.3, rz+t[3]*k), (0, 0, 0)))
    g = chave(f, [(0, .085), (57, .085), (60, .06), (62, .062), (65, .03), (66, .034), (70, 0), (90, -.004)]); P['dedosgarganta'] = (RH@rot('x', t[4]*3*(f > 58))@RH.T, tuple(RH@A(t[5]*.001, g, -.012*(g > .03)))) 
    alonga = chave(f, [(0, 0), (30, 0), (47, .06), (60, .13), (71, .2), (80, .26), (90, .34)]); P['pescoco1'] = (rot('x', chave(f, [(0, 24), (13, 24), (14, -4), (30, 0), (90, -8)])), (0, 0, 0)); P['pescoco2'] = (rot('z', t[6]*k), (0, -alonga*.7, alonga*.25)); P['cabeca'] = (P['cabeca'][0], (0, -alonga*.5, alonga*.1))
    resp = np.sin(f*.55)*1.3; P['coluna'] = (rot('x', chave(f, [(0, 12), (13, 12), (15, 0), (60, 4), (73, 16), (90, 20)])+resp)@rot('y', t[7]*.7), (0, 0, 0)); P['peito'] = (rot('x', resp+t[8]*.8*estr), (0, 0, 0))
    sobe = chave(f, [(0, 1), (16, 1), (30, 1), (50, .8), (58, .25), (62, .1), (72, 0), (90, -.1)])                         # 1 = braco D caido, 0 = estendido para voce
    P['bracoD'] = (rot('x', 58*sobe)@rot('z', -14*sobe), (0, 0, 0)); P['antebracoD'] = (rot('x', 42*sobe+t[9]*1.5*k*.6), (0, 0, 0)); P['maoD'] = (rot('x', -18*sobe+t[10]*2*k)@rot('y', t[11]*2*k), (0, 0, 0))
    P['bracoE'] = (rot('x', chave(f, [(0, 0), (50, 0), (62, -34), (90, -48)])+t[12])@rot('y', chave(f, [(0, 0), (60, -10), (90, -22)])), (0, 0, 0)); P['antebracoE'] = (rot('x', chave(f, [(0, 0), (50, -8), (64, -50), (90, -62)])+t[13]*k), (0, 0, 0))
    for j in range(5):
        for i, n in enumerate('ED'):
            o = np.sin(f*1.1+j*1.4+i)*9*estr+(t[14+j+5*i]*13 if (f+j*3) % 7 < 2 and vivo else 0); ex = 'x' if i else 'z'; P['dedo%d%s1' % (j, n)] = (rot(ex, o), (0, 0, 0)); P['dedo%d%s2' % (j, n)] = (rot(ex, o*1.4), (0, 0, 0))
    y = 1.45 if f < 70 else chave(f, [(70, 1.0), (71, .55), (72, .3), (80, .22), (81, 0), (84, -.32), (88, -.62), (90, -.68)]); x = 0 if f < 72 else chave(f, [(72, .02), (90, .03)]); return P, (x+t[30]*.002*k, y, 0)
def passo(f, n, corre):                            # ciclo no lugar, n quadros; o corpo manca, a cabeca atrasa e estala
    a = 2*np.pi*f/n; k = 1.55 if corre else 1.; s = np.sin(a); t2 = np.sin(2*a); X_ = lambda g: (rot('x', g), (0, 0, 0)); P = {}
    for lado, q in (('E', a), ('D', a+np.pi*.93)):  # nao e meio ciclo exato: manca
        P['coxa'+lado] = X_(-6*k-24*k*np.sin(q)); P['canela'+lado] = X_(10+34*k*np.clip(np.cos(q), 0, 1)**1.3); P['pe'+lado] = X_(-6-14*np.cos(q))
    P['coluna'] = (rot('x', (30 if corre else 12)+3*t2)@rot('y', 5*s), (0, 0, 0)); P['peito'] = (rot('z', 9*s), (0, 0, 0)); P['quadril'] = (rot('z', -7*s)@rot('y', 4*s), (0, 0, 0))
    est = 16*np.exp(-((f/n-.62)*26)**2); al = .2 if corre else .06; P['pescoco1'] = X_(-20 if corre else 2); P['pescoco2'] = (np.eye(3), (0, -al*.7, al*.25)); P['cabeca'] = (girocab(rx=(-8 if corre else 14)+4*t2, ry=(14 if corre else 34)+7*np.sin(a-.9)+est, rz=est), (0, -al*.5, al*.1))
    P['mandibula'] = (girocab(rx=(4 if corre else -30)+3*t2), (0, 0, 0)); P['dedosgarganta'] = (np.eye(3), tuple(RH@A(0, .085, -.012)))
    if corre: P['bracoD'] = X_(8+9*s); P['antebracoD'] = X_(6*np.cos(a)); P['bracoE'] = X_(-52-9*s); P['antebracoE'] = X_(-50+7*s)
    else: P['bracoD'] = (rot('x', 56+15*s)@rot('z', -14), (0, 0, 0)); P['antebracoD'] = X_(38+6*s); P['maoD'] = X_(-18); P['bracoE'] = X_(-15*s); P['antebracoE'] = X_(-8-6*s)
    for j in range(5):
        for i, m in enumerate('ED'): o = (13 if corre else 7)*np.sin(a*(2 if corre else 1)+j*1.3+i); P['dedo%d%s1' % (j, m)] = (rot('x' if i else 'z', o), (0, 0, 0))
    return P, (.02*s, 0, -.035*k+.028*k*t2)
def junta(P, Q, k):                                 # mistura duas poses: k=0 P, k=1 Q
    from scipy.spatial.transform import Rotation as R_, Slerp
    o = {}
    for n in {**P, **Q}: a, b = P.get(n, (np.eye(3), (0, 0, 0))), Q.get(n, (np.eye(3), (0, 0, 0))); o[n] = (Slerp([0, 1], R_.from_matrix(np.stack([a[0], b[0]])))(k).as_matrix(), tuple(A(*a[1])*(1-k)+A(*b[1])*k))
    return o
def procurar(f, n):                                # parado: fareja, a cabeca varre a loja e estala
    a = 2*np.pi*f/n; P, r = passo(0, 26, False); s = np.sin(a); est = 14*np.exp(-((f/n-.3)*30)**2)-10*np.exp(-((f/n-.72)*30)**2)
    for l in 'ED': P['coxa'+l] = (rot('x', -8 if l == 'E' else 4), (0, 0, 0)); P['canela'+l] = (rot('x', 14), (0, 0, 0)); P['pe'+l] = (rot('x', -10 if l == 'E' else -14), (0, 0, 0))
    P['coluna'] = (rot('x', 15+2*np.sin(2*a))@rot('z', 12*s), (0, 0, 0)); P['peito'] = (rot('z', 14*s), (0, 0, 0)); P['quadril'] = (rot('z', -3*s), (0, 0, 0)); P['cabeca'] = (girocab(rx=6+5*np.sin(2*a), ry=20+est, rz=34*np.sin(a-.5)+est), P['cabeca'][1]); P['mandibula'] = (girocab(rx=-26+6*np.sin(3*a)), (0, 0, 0)); return P, (0, 0, -.025)
def perceber(f):                                   # 1 s: congela, a cabeca estala para voce, o peito enche e ele abre a boca
    P, r = procurar(0, 60); Q, q = passo(3, 13, True); c = chave(f, [(0, 0), (3, .0), (5, 1), (30, 1)]); g = chave(f, [(0, 0), (9, 0), (15, 1), (24, 1), (30, .6)]); t = TR_[f]*g
    Q['cabeca'] = (girocab(rx=-14+t[0]*3, ry=70*c-46*g+t[1]*4, rz=t[2]*3), Q['cabeca'][1]); Q['mandibula'] = (girocab(rx=-20+36*g+t[3]*2), (0, 0, 0)); Q['coluna'] = (rot('x', -10+8*(1-g)), (0, 0, 0)); Q['peito'] = (rot('x', -12*g), (0, 0, 0))
    Q['bracoD'] = (rot('x', 40)@rot('z', -26*g), (0, 0, 0)); Q['bracoE'] = (rot('x', -8)@rot('z', 30*g), (0, 0, 0)); Q['antebracoE'] = (rot('x', -30*g), (0, 0, 0))
    for l in 'ED': Q['coxa'+l] = (rot('x', -14 if l == 'E' else 10), (0, 0, 0)); Q['canela'+l] = (rot('x', 20), (0, 0, 0)); Q['pe'+l] = (rot('x', -6 if l == 'E' else -30), (0, 0, 0))
    return junta(P, Q, chave(f, [(0, 0), (4, .5), (9, 1)])), (0, .05*g, -.03)
def bote(f):                                       # .55 s armando o golpe por cima, 4 quadros descendo, resto recolhe
    arma = chave(f, [(0, 0), (9, 1), (14, 1), (17, 0)]); bate = chave(f, [(14, 0), (17, 1), (24, .9), (36, 0)]); P, r = passo(3, 13, True); base = 1-arma-bate; t = TR_[f]*.6
    P['coluna'] = (rot('x', 14*base-16*arma+58*bate)@rot('z', 26*arma-22*bate), (0, 0, 0)); P['peito'] = (rot('x', -12*arma+20*bate)@rot('z', 20*arma-18*bate), (0, 0, 0))
    P['bracoD'] = (rot('x', 20*base-105*arma+22*bate), (0, 0, 0)); P['antebracoD'] = (rot('x', -48*arma+10*bate), (0, 0, 0)); P['maoD'] = (rot('x', -30*arma+26*bate), (0, 0, 0)); P['bracoE'] = (rot('x', -40*base-20*arma-70*bate), (0, 0, 0)); P['antebracoE'] = (rot('x', -40-20*arma+30*bate), (0, 0, 0))
    P['cabeca'] = (girocab(rx=-16*arma-26*bate+t[0], ry=12*arma+t[1], rz=0), (0, -.1*bate-.03, .02)); P['mandibula'] = (girocab(rx=2+14*bate), (0, 0, 0)); P['pescoco2'] = (np.eye(3), (0, -.12*bate, 0))
    P['coxaE'] = (rot('x', -26-14*bate), (0, 0, 0)); P['canelaE'] = (rot('x', 24+14*bate), (0, 0, 0)); P['peE'] = (rot('x', 2), (0, 0, 0)); P['coxaD'] = (rot('x', 18+10*bate), (0, 0, 0)); P['canelaD'] = (rot('x', 22), (0, 0, 0)); P['peD'] = (rot('x', -40), (0, 0, 0))
    return P, (0, .10*arma-.22*bate, -.05-.10*bate)
def quadrupede(f, n=12):                            # busca: desce para quatro apoios e vem de lado, a cabeca nao balanca
    from esqueleto import membro
    B = ossos(); t = f/n; w = 2*np.pi*t; s, c = np.sin(w), np.cos(w); ap = .6; L = 1.9*n/24*ap/2; P = dict(quadril=(rot('x', 24+3*np.sin(2*w))@rot('z', 11*c)@rot('y', 9*s), (0, .30, -.40+.02*np.sin(2*w))), coluna=(rot('x', 26)@rot('z', -9*c), (0, 0, 0)), peito=(rot('x', 24)@rot('z', -14*c)@rot('y', -8*s), (0, 0, 0)))
    for pai, ms, fase, y0, z0, gz, lado in (('quadril', ('coxaE', 'canelaE', 'peE'), 0, .16, .07, 0, -1), ('quadril', ('coxaD', 'canelaD', 'peD'), .5, .16, .07, 0, -1), ('peito', ('bracoE', 'antebracoE', 'maoE'), .55, -.62, .13, -62, 1), ('peito', ('bracoD', 'antebracoD', 'maoD'), .05, -.62, .13, 20, 1)):
        q = (t+fase) % 1
        if q < ap: y, z = L*(2*q/ap-1), 0
        else: k = (q-ap)/(1-ap); e = k*k*(3-2*k); y, z = L*(1-2*e), .13*np.sin(np.pi*k)
        membro(P, B, pai, ms, (y0+y, z0+z), gz-(18 if z else 0), lado)
    est = 22*np.exp(-((t-.35)*16)**2); P['pescoco1'] = (rot('x', -30), (0, 0, 0)); P['pescoco2'] = (rot('x', -14), (0, -.05, .02)); P['cabeca'] = (girocab(rx=-24, ry=26+est, rz=8*c), (0, -.03, 0)); P['mandibula'] = (girocab(rx=-8+10*np.abs(s)), (0, 0, 0)); return P, (0, 0, 0)
def espiar(f, n):                                  # parado: entorta o tronco para o lado ate onde nao devia e volta aos trancos
    a = 2*np.pi*f/n; P, r = procurar(0, 60); k = .5-.5*np.cos(a); tr = np.round(k*7)/7*.7+k*.3; P['quadril'] = (rot('y', -5*tr), (0, 0, 0)); P['coluna'] = (rot('x', 10)@rot('y', 27*tr), (0, 0, 0)); P['peito'] = (rot('y', 25*tr)@rot('z', 10*tr), (0, 0, 0)); P['pescoco1'] = (rot('y', 16*tr), (0, 0, 0)); P['pescoco2'] = (np.eye(3), (0, -.10*tr, .05*tr)); P['cabeca'] = (girocab(rx=-4, ry=20-86*tr, rz=8*np.sin(3*a)), P['cabeca'][1]); P['mandibula'] = (girocab(rx=-30+26*tr), (0, 0, 0)); P['bracoD'] = (rot('x', 60)@rot('z', -14)@rot('y', -10*tr), (0, 0, 0)); return P, r
def arrastar():                                     # so os bracos: a mao direita puxa a vitima por tras
    P, _ = passo(0, 26, False); P['bracoD'] = (rot('x', 104)@rot('z', -10), (0, 0, 0)); P['antebracoD'] = (rot('x', 34), (0, 0, 0)); P['maoD'] = (rot('x', 20), (0, 0, 0)); return P, (0, 0, 0)
def tropecar(f):                                   # 2 s: o carrinho pega a canela, ele cai de quatro, sacode e se ergue aos estalos
    P0, _ = passo(3, 13, True); P1 = dict(P0); P1['quadril'] = (rot('x', 30)@rot('z', 14), (0, -.12, -.2)); P1['coluna'] = (rot('x', 34), (0, 0, 0)); P1['bracoD'] = (rot('x', -50)@rot('z', -30), (0, 0, 0)); P1['bracoE'] = (rot('x', -88)@rot('z', 24), (0, 0, 0)); P1['cabeca'] = (girocab(rx=-34, ry=-30, rz=20), P0['cabeca'][1]); P2, _ = quadrupede(2); t = TR_[min(f, N)]; k = chave(f, [(0, 0), (6, 1), (12, 2), (30, 2), (46, 2.55), (47, 2.75), (54, 2.8), (60, 3)]); e = lambda x: x*x*(3-2*x)
    P = junta(P0, P1, e(k)) if k <= 1 else junta(P1, P2, e(k-1)) if k <= 2 else junta(P2, procurar(0, 60)[0], e(k-2))
    if 14 < f < 34: P['cabeca'] = (girocab(rx=-24, ry=26+38*np.sin(f*1.7), rz=t[2]*6), P['cabeca'][1])
    return P, (0, 0, 0)
def luz(f):                                        # lampada falhando; f 68-71 escuro total: ele muda de lugar
    p = {5: .15, 6: .7, 11: .08, 12: .05, 13: .02, 14: 1., 15: .5, 16: 1, 33: .3, 34: 1, 44: .2, 45: .9, 46: .15, 53: .25, 61: .3, 66: .5, 67: .1, 68: 0, 69: 0, 70: 0, 71: 0, 72: .05, 73: 1.2, 76: .4, 82: .3, 88: .2, 89: 0}.get(f, 1.); return p*(1+.06*TR_[f][31])
def baixo(f): return .35 if f < 14 else luz(f)
def cena_f(c, B, W, fixo, f):
    P, raiz = pose(f); M = matrizes(B, P, raiz); d = Cena(); d.tex = fixo.tex
    for i, q in enumerate(fixo.p): d.add(q[0], q[1], q[2], q[4], q[5], q[3], fixo.uv.get(i))
    ol = 1.0 if 14 <= f and luz(f) > .01 else (.0 if f < 14 else (.55 if f in (70, 71) else 0))
    for (n, V, F, Nn, C, m), w in zip(c.p, W):
        if 'Garganta' in n and f < 57: continue
        v, nn = posar(V, Nn, w, M); d.add(n, v, F, C*ol if n == 'Globo' else C, m, nn)
    d.h = [cabelo(c.h[0], M, B)]; a, b = luz(f), baixo(f); hy = raiz[1]
    L = [(.25, max(-1.95, hy-1.75), .55, .06, 1.35*b, 1.1*b, .9*b), (.55, .75+hy, 1.75, .08, 5*a, .28*a, .18*a), (-.6, .6+hy, 1.7, .08, 3.6*a, .22*a, .15*a), (-.6, -.7+hy, 2.3, .12, .35*a, .6*a, 1.0*a), (0, 5.0, 1.0, .3, 3*a+.15, .27*a, .18*a)]
    e = np.array([.05, -2.2+f*.0016, chave(f, [(0, .92), (72, .95), (88, 1.38)])])+TR_[f][32:35]*.0035*(1 if f < 57 else 3); at = np.array([0, 0, 1.2 if f < 72 else chave(f, [(72, 1.36), (80, 1.38), (88, 1.52)])])+TR_[f][35:38]*.004*(1 if f < 72 else 4)
    return d, L, e, at
if __name__ == '__main__':
    pasta, w, h, spp = sys.argv[1], *map(int, sys.argv[2:5]); E.Q = float(sys.argv[5]); os.makedirs(pasta, exist_ok=True); c = fiscal(np.random.default_rng(2)); B = ossos(); W = pesos(c, B); fixo = Cena(); rng = np.random.default_rng(4)
    lo = Lote(); gondola(fixo, lo, -1.2, -1, rng, -.9, 5.6); gondola(fixo, lo, 1.2, 1, rng, -.9, 5.6); lo.fechar(fixo); fixo.add('Piso', np.array([(-6, -5, 0), (6, -5, 0), (6, 14, 0), (-6, 14, 0)], np.float32), np.array([(0, 1, 2), (0, 2, 3)]), srgb('34363b'), 'piso'); fixo.add('Teto', *box_mesh((0, 3, 3.1), (5, 8, .03)), srgb('101114'), 'papel'); fixo.add('Fundo', *box_mesh((0, 6.6, 1.6), (5, .05, 1.7)), srgb('2a2c33'), 'papel')
    qs = range(N) if sys.argv[6] == 'todos' else map(int, sys.argv[6].split(','))
    for f in qs:
        o = '%s/%03d.npy' % (pasta, f)
        if os.path.exists(o): continue
        t = time.time(); d, L, e, at = cena_f(c, B, W, fixo, f); im = np.zeros((h, w, 3), np.float32) if f in (68, 69, 89) else render(d, w, h, spp, e, at, 34, L, sky=(.001, .001, .002, .010*luz(f), .0012*luz(f), .0012*luz(f)), fog=.06, depth=4, seed=f+1); np.save(o, im.astype(np.float16)); print(f, '%.0fs' % (time.time()-t), flush=True)
