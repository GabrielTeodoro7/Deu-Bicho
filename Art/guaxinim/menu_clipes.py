"""Atuacao da tela inicial: quatro guaxinins no mesmo laco de 20 s (05_Storyboard). O Fiscal faz o mesmo ciclo num clipe so.
python3 menu_clipes.py Guaxinim.glb saida.glb           acrescenta Menu0..Menu3 (malha, pele e clipes antigos ficam byte a byte)
python3 menu_clipes.py fiscal Fiscal.glb saida.glb      acrescenta Menu ao Fiscal (esqueleto novo, de exportar_fiscal.py)
python3 menu_clipes.py confere
00-05 Bandit pede silencio e Chonky para a mordida; 05-09 a ervilha quica e a lanterna vai atras; 09-14 a mao pousa e Sparky aperta os fones;
14-20 a lata rola, o Fiscal vira a cabeca, Sneaky e a ultima a relaxar e todos voltam a pose do quadro 0.
Rosto (olhos, palpebras, orelhas) e do UMartAnim: aqui so corpo, cabeca e queixo."""
import sys
_a, sys.argv = sys.argv, sys.argv[:1]               # atuacao.py olha os argumentos ao importar
import atuacao as AT
sys.argv = _a
from atuacao import *
N, FPS_ = 600, 30; S_ = lambda t: int(round(t*FPS_))
SENTA_ = -.205                                       # quadril de quem senta no chao
def senta(P, E=(-.235, .14), D=(-.225, .14)):        # joelhos para cima, sola no chao; E, D = (y do pe, abre em graus)
    for l, (y, a) in (('E', E), ('D', D)):
        s = 1 if l == 'E' else -1; membro(P, B, 'quadril', ('coxa'+l, 'canela'+l, 'pe'+l), (y, B['pe'+l][1][2]), 0); P['coxa'+l] = (rot('z', s*a*100)@P['coxa'+l][0], O)
    return P
def deita(P):                                        # barriga no chao, pernas para tras, uma mais aberta que a outra
    for l, y, a in (('E', .43, 10), ('D', .40, -14)): membro(P, B, 'quadril', ('coxa'+l, 'canela'+l, 'pe'+l), (y, .125), 118); P['coxa'+l] = (rot('z', a)@P['coxa'+l][0], O)
    return P
def cauda(P, zs, xs=(0, 0, 0, 0), ys=(0, 0, 0, 0)):
    for i in range(4): P['rabo%d' % (i+1)] = (rot('z', zs[i])@rot('y', ys[i])@rot('x', xs[i]), O)
    return P
cE = lambda x, y, z, d, p, c=None: ((x, y, z), c, (d, p)); cD = cE
BF = FC.ossos(); NARIZ = [0, -.222, .87]           # ponta do focinho no espaco parado
def usa_esqueleto(arq, *Bs):                         # pivos e nomes saem do GLB: modelo novo, tamanho novo, mesmos clipes
    j = ler(arq)[0]; js = j['skins'][0]['joints']; nd = j['nodes']; pai = {c: k for k in js for c in nd[k].get('children', []) if c in js}; Y = np.float64([(1, 0, 0), (0, 0, 1), (0, -1, 0)]); W = {}
    for k in js: W[k] = W.get(pai.get(k), 0)+Y.T@np.float64(nd[k]['translation'])
    for b in Bs: velho = dict(b); b.clear(); b.update({nd[k]['name']: (nd[pai[k]]['name'] if k in pai else None, tuple(W[k]), tuple(W[k]+(np.subtract(velho[nd[k]['name']][2], velho[nd[k]['name']][1]) if nd[k]['name'] in velho else (0, 0, .05)))) for k in js})
    m = [q for q in j['meshes'][0]['primitives'] if j['materials'][q['material']]['name'].endswith('_nariz')]
    if m: a = j['accessors'][m[0]['attributes']['POSITION']]; c = (np.float64(a['min'])+a['max'])/2; NARIZ[:] = c[0], -c[2], c[1]
    _ps.clear()
_ps = {}
# ---------------------------------------------------------------- Bandit
def bandit(cab=(4, -3, 24), shh=1., mira=0., q=0., bico=0, abaixa=0.):   # shh 1 = dedo no focinho; mira gira a lanterna para a direita da tela
    E = cE(.118*shh+.13*(1-shh), -.335*shh-.20*(1-shh), .430*shh+.36*(1-shh)-abaixa*.5, (-.10*shh, -.02, 1), (-.55, .8, 0), (.75, -.1, -.65))
    D = cD(-.105+.05*mira, -.285, .235+.012*q, (.30+.35*mira, -.75, -.52), (.8, .2, .25), (-.9, .1, .25))
    P = pose((9, 0, 0), (0, .01, SENTA_-abaixa*.4), (9+q,), (6, 0, 5), cab, bico, E, D, (0, 0, 0)); n = (matrizes(B, P)[IX['cabeca']]@np.r_[NARIZ, 1])[:3]   # o dedo procura a boca, seja qual for a cabeca; o braco e curto, a ponta do focinho fica longe demais
    return braco(P, 'E', (n+(.0, .055, -.160))*shh+A(.13, -.20, .36)*(1-shh), E[1], E[2])
BANDIT = lambda: [(0, bandit()), (2.2, bandit((2, -4, 30), q=.6)), (4.2, bandit((5, -2, 20))), (5.3, bandit((16, 0, 6), .75, .15, bico=4)), (6.2, bandit((9, 0, 9), .45, .3)), (7.1, bandit((18, 0, 10), .4, .5)), (8.4, bandit((20, 2, 13), .4, .75, .6)),
          (9.25, bandit((-6, 0, 28), .5, .7, 0, 12, -.02)), (10.4, bandit((-10, -3, 32), .8, .5, 1, 5, .015)), (13.2, bandit((-6, -5, 34), 1, .35, 0, 0, .01)), (14.6, bandit((6, 0, 40), .7, .8)), (16.2, bandit((-2, 3, 26), .2, .3, 1.5, 10, -.008)), (17.6, bandit((8, 4, 10), .15, .0, -1, 3)), (19, bandit((4, -2, 22), .9)), (20, bandit())]
# ---------------------------------------------------------------- Chonky: biscoito nas duas maos
def chonky(cab=(2, 6, 20), alto=0., q=0., bico=3, x=0., encolhe=0.):    # alto 1 = biscoito na boca
    y, z = -.235-.015*alto, .425+.105*alto-encolhe; m = .018*alto
    return pose((4, 0, 0), (x, .02, SENTA_-encolhe*.5), (7+q,), (5-q, 0, 4), cab, bico, cE(.098+m, y, z, (-.75, -.55, .35), (-.5, .6, -.3), (.9, .1, -.5)), cD(-.082+m, y, z, (.75, -.55, .35), (.5, .6, -.3), (-.9, .1, -.5)), (0, 0, 0))
CHONKY = lambda: [(0, chonky()), (.9, chonky((-2, 4, 6), .95, 1, 17)), (1.5, chonky((-1, 4, 8), .95, 1, 15)), (2.1, chonky((2, 8, 26), .55, 0, 9)), (4.4, chonky((3, 6, 22), .45, .5, 5)), (5.5, chonky((15, 2, 14), .2, 0, 7)), (6.5, chonky((9, 2, 18), .2)), (7.4, chonky((16, 2, 20), .2)), (8.6, chonky((17, 3, 22), .15, 1, 5)),
          (9.35, chonky((-10, 6, 26), .5, 0, 18, -.012, .03)), (11, chonky((-6, 7, 28), .6, .8, 12, -.010, .04)), (13.6, chonky((-4, 7, 26), .55, 0, 10, -.008, .03)), (14.8, chonky((6, 3, 34), .3, 0, 6)), (16, chonky((-6, 5, 10), .3, 1.5, 2)), (17, chonky((0, 3, 4), .95, 0, 17)), (17.35, chonky((3, 3, 4), .95, 0, 2)), (17.7, chonky((0, 3, 4), .9, 0, 9)), (18.05, chonky((3, 3, 6), .85, 0, 1)), (19.1, chonky((2, 6, 18), .1)), (20, chonky())]
# ---------------------------------------------------------------- Sneaky: atras da caixa, mao na borda
def sneaky(cab=(2, -5, 22), sobe=0., q=0., bico=2, vira=0.):            # sobe em metros: some atras da caixa quando negativo
    z = .045*0; return pose((14, 0, 0), (0, .02, -.10+sobe), (10+q,), (5, 0, 6+vira), cab, bico, cE(.13, -.27, .40, (-.25, -1, -.12), (0, .1, -1), (.9, .3, .3)), cD(-.05, -.27, .40, (.25, -1, -.12), (0, .1, -1), (-.9, .3, .3)), (0, 0, 0))
SNEAKY = lambda: [(0, sneaky()), (2.6, sneaky((0, -7, 28), .012, .6)), (4.6, sneaky((3, -4, 20))), (5.6, sneaky((22, 0, -4), .02, 1, 5)), (6.7, sneaky((14, 0, 0), .02)), (7.6, sneaky((22, 0, 2), .02, 1)), (8.8, sneaky((20, 0, 6), .02)), (9.3, sneaky((-4, -4, 24), -.075, 2, 11)), (11.2, sneaky((-7, -8, 30), -.065, 3, 6)), (13.8, sneaky((-5, -7, 30), -.050, 2, 5, 3)), (15, sneaky((3, -3, 38), -.04, 1, 3, 4)), (17.2, sneaky((-2, -8, 34), -.035, 2, 2, 4)), (18.5, sneaky((0, -6, 32), -.01, 1, 2, 2)), (19.3, sneaky((3, 3, 14), .012, -1.5, 7)), (20, sneaky())]
# ---------------------------------------------------------------- Sparky: deitado, uma mao no fone do pescoco; no susto as duas
def sparky(cab=(-26, -8, 44), fone=(1., .35), q=0., bico=5, baixa=0.):  # fone = quanto cada mao (D, E) esta no fone; a que nao esta apoia no chao
    P = pose((70, 0, 0), (0, .14, -.262), (-16+q,), (-15+q*.5+baixa*200, 0, 0), cab, bico, None, None, (0, 0, 0)); M = matrizes(B, P)[IX['peito']]; R = M[:3, :3]   # os fones moram no pescoco: a mao segue o peito
    for l, k in (('D', fone[0]), ('E', fone[1])):
        s = 1 if l == 'E' else -1; pu, de_, pa = AT.MAO_FONE(s); orelha = (M@np.r_[pu, 1])[:3]; chao = A(s*.13, -.34, .045); k = float(k); a = orelha*k+chao*(1-k)
        d = un((R@A(*de_)*k+A(-s*.1, -1, -.05)*(1-k))[None])[0]; p = un((R@A(*pa)*k+A(0, 0, -1)*(1-k))[None])[0]; braco(P, l, a, (s*.8, .1, -.9), (d, p))
    return P
SPARKY = lambda: [(0, sparky()), (2.4, sparky((-28, -10, 48), q=1)), (4.7, sparky((-22, -6, 38))), (5.6, sparky((-4, -2, -4), (.9, .1), 0, 9)), (6.6, sparky((-12, -2, -8), (.9, .1), 1)), (7.5, sparky((-5, -2, -6), (.9, .1))), (8.8, sparky((-6, -2, -2), (.9, .1), 1)),
          (9.35, sparky((-32, -4, 36), (1, .8), -3, 20)), (10.1, sparky((-20, -8, 40), (1, 1), 2, 12, .025)), (12, sparky((-22, -10, 42), (1, 1), 1, 14, .03)), (13.7, sparky((-20, -8, 42), (1, 1), 2, 10, .025)), (15, sparky((-16, -4, 52), (1, .6), 0, 6)), (16.2, sparky((-24, 6, 30), (.95, .2), -2, 14)), (17.4, sparky((-20, 8, 20), (.95, .1), 0, 4)), (19, sparky((-24, -4, 40), (1, .3), .5)), (20, sparky())]
ELENCO = (BANDIT, CHONKY, SNEAKY, SPARKY); DZ = .25*(GV.AL-1)
# rabo parado de cada um (z, x, y por osso): Bandit e Chonky enrolam na frente, Sneaky passa o dela por cima da borda da caixa. Os aneis tem de aparecer nos quatro
RABO = (((65, -22, -38, 52), (-20, -40, -20, 0), (13, 49, 10, -10)), ((65, -7, -5, -19), (5, -15, -11, -12), (2, 43, 29, 9)), ((-25, -7, -28, -27), (156, 33, 17, 26), (36, 11, 26, 21)), ((-166, 14, 7, -66), (-90, 33, 24, -13), (2, 13, 36, 25)))
BATE = ((4, 1.6), (6, 1.0), (7, 2.1), (9, 1.4))      # quanto e quantas vezes por segundo (inteiro no laco)
def fecha_(P, quem, f=0):                            # pernas e cauda por cima da pose ja amolecida
    P = dict(P); deita(P) if quem == 3 else senta(P, *(((-.20, .20), (-.215, .12)), ((-.235, .26), (-.235, .26)), ((-.20, .14), (-.20, .14)))[quem]); am, hz = BATE[quem]; v = round(hz*N/FPS_); z, x, *y = RABO[quem]
    return cauda(P, [z[i]+am*(.4+.3*i)*np.sin(2*np.pi*v*f/N*.5*2-i*.8) for i in range(4)], x, *y)
def chave_pose(quem, t=0.):                          # pose-chave mais perto de t segundos, para olhar sem rodar as molas
    return fecha_(min(ELENCO[quem](), key=lambda k: abs(k[0]-t))[1], quem, S_(t))
def menu(quem):
    ch = ELENCO[quem](); ps = molas([(S_(t), p) for t, p in ch if t < 20]+[(N, ch[0][1])], N, True, .55); m = 1/N
    for f, p in enumerate(ps):                       # respiracao: 5 ciclos no laco para uns, 6 para outros
        r = np.sin(2*np.pi*(5+quem % 2)*f*m+quem); p = ps[f] = dict(p); p['coluna'] = (p['coluna'][0]@rot('x', .9*r), O); p['peito'] = (p['peito'][0]@rot('x', -.7*r), O)
        if quem in (1, 3) and 9.2 < f/FPS_ < 14: k = .55*np.sin(f*2.2)*min(1, (f/FPS_-9.2)*2, (14-f/FPS_)*1.5); p['cabeca'] = (rot('y', k)@p['cabeca'][0], p['cabeca'][1])   # treme so com a mao ali
    ps = [fecha_(p, quem, f) for f, p in enumerate(ps)]; ps[-1] = ps[0]; return sai(ps)
# ---------------------------------------------------------------- Fiscal: a volta comeca com ele parado no escuro, so os olhos; o rosto entra na luz, a mao pousa aos 9 s (Title::Hand), encara a camera uma vez e se recolhe na sombra
NO_AR = ((0, -.75, -.66), (0, .66, -.75)); PLANTA, ALTO, CAI = (.0, -.74, .315), (.01, -.68, .50), (.01, -.74, .47)
CAMERA, TURMA, LATA = MENU['camera']['pos'], (-.05, 1.35, .55), (1.0, .9, .2)      # para onde o rosto aponta, em metros do MENU
def no_fiscal(p): x, y, z, g, k = MENU['fiscal'][:5]; return (rot('z', g).T@(np.float64(p)-(x, y, z)))/k
def fiscal_pose(alvo=TURMA, tomba=8., frente=0., baixa=0., vira=8, abre=(18, 0), q=0., ombro=.8, ar=0.):   # frente: metros que o pescoco avanca para a luz; tomba: graus da cabeca de lado; ar 1 = mao erguida, 2 = caindo
    P = FC.curvo(dq=(0, .06, -.05-baixa), q=22+q, col=27, pei=27, vira=vira, cab=(0, 0, 0), punho=(PLANTA, ALTO, CAI)[int(ar)], dedo=NO_AR if ar else FC.CHAO, ombro=ombro, polo=(-1, .5, .2), esq=(.20, .50, .56), abre=abre)
    P['pescoco2'] = (P['pescoco2'][0], (0, -.75*frente, -.45*frente)); P['cabeca'] = (np.eye(3), (0, -.25*frente, -.10*frente)); return encara(P, no_fiscal(alvo), tomba)
def encara(P, alvo, tomba):                          # vira o osso ate o rosto olhar exatamente para o ponto
    M = matrizes(BF, P)[list(BF).index('cabeca')]; y = un(((M@np.r_[mundo_(( 0, 0, 0)), 1])[:3]-alvo)[None])[0]; z = np.float64((0, 0, 1)); x = un(np.cross(y, z)[None])[0]; F = np.stack([x, y, np.cross(x, y)], 1)@rot('y', tomba); R0 = M[:3, :3]@P['cabeca'][0].T; P['cabeca'] = (R0.T@F@FC.RH.T, P['cabeca'][1]); return P
mundo_ = FC.mundo
FISCAL = lambda: [(0, fiscal_pose()), (2.6, fiscal_pose()), (4.6, fiscal_pose(tomba=16, frente=.10)), (6.2, fiscal_pose(tomba=24, frente=.17)), (7.4, fiscal_pose(tomba=20, frente=.17, ar=1, abre=(18, 16), ombro=1.)), (8.3, fiscal_pose(tomba=20, frente=.18, ar=2, abre=(18, -14), ombro=1.)), (9.05, fiscal_pose(tomba=22, frente=.19, baixa=.03, ombro=1.2)), (9.9, fiscal_pose(tomba=22, frente=.19, baixa=.01)),
          (11.2, fiscal_pose(CAMERA, 6, .20)), (13.8, fiscal_pose(CAMERA, 30, .21)), (14.35, fiscal_pose(CAMERA, 30, .21)), (14.9, fiscal_pose(LATA, -6, .17)), (16.4, fiscal_pose(LATA, -10, .14)), (18.6, fiscal_pose(tomba=4, frente=.02)), (20, fiscal_pose())]
BATIDAS = [2.9, 3.9, 11.9, 12.7]                     # tamborila do minimo ao indicador, sem pressa
def toque(t, e):                                     # quanto cada dedo encosta no chao
    o = [1-float(np.clip(e*4-.12*i, 0, 1)) for i in range(5)]
    for b in BATIDAS:
        for k, j in enumerate((3, 2, 1, 0)): o[j] = min(o[j], 1-.8*float(np.clip(1-abs(t-b-.13*k)/.13, 0, 1)))
    return o
def menu_fiscal():
    FC.B = BF; ps = FC.fisica([(S_(t), p) for t, p in FISCAL()], N, FPS_); FC.pisa(ps, dict(E=[(0, -.06), (1, -.06)], D=[(0, .30), (1, .30)])); mist = lambda a, b, k: tuple(np.float64(a)*(1-k)+np.float64(b)*k)
    for f, (P, r) in enumerate(ps):                  # no chao o punho nao anda um milimetro; a respiracao quase some quando ele espera
        t = f/FPS_; e = float(np.interp(t, [6.4, 7.4, 8.3, 8.8, 9.05], [0, 1, 1, .8, 0])); e = e*e*(3-2*e); s = np.sin(2*np.pi*5*f/N)*(.35 if t < 2.6 else 1); P['peito'] = (P['peito'][0]@rot('x', -1.3*s), P['peito'][1]); P['cabeca'] = (P['cabeca'][0]@FC.girocab(rx=1.3*s), P['cabeca'][1])
        FC.braco3(P, 'D', mist(PLANTA, mist(ALTO, CAI, float(np.clip((t-7.4)/.9, 0, 1))), e), (-1, .5, .2), [mist(a, b, e) for a, b in zip(FC.CHAO, NO_AR)]); FC.pousa(P, toque(t, e))
    FC.solta(ps, ps[0], 20); return FC.veste(ps, FPS_)
def acrescenta_fiscal(entra, saida): usa_esqueleto(entra, BF); FC.B = BF; FC.confere = _conf; FC.CLIPES = [('Menu', FPS_, menu_fiscal)]; FC.acrescenta(entra, saida)
_conf = FC.confere
def pose0(quem): return matrizes(B, chave_pose(quem))      # onde as pecas da mao sao desenhadas
def quadro(quem, f):                                 # matrizes no quadro f do ciclo (quem 4 = Fiscal); o quadro 0 sai da pose-chave, sem rodar as molas
    b = BF if quem == 4 else B
    if quem == 4: FC.B = BF
    if not f: return matrizes(b, FC.pousa(fiscal_pose(), [1]*5) if quem == 4 else chave_pose(quem))
    if quem not in _ps: _ps[quem] = menu_fiscal() if quem == 4 else menu(quem)
    return matrizes(b, *_ps[quem][f % N][:2])
CLIPES_MENU = [('Menu%d' % k, lambda k=k: menu(k)) for k in range(4)]
def acrescenta_menu(entra, saida): usa_esqueleto(entra, B); FC.B = B; FC.CLIPES = [(n, FPS_, lambda f=f: AT.GV.cauda_livre(B, f(), False)) for n, f in CLIPES_MENU]; AT.LACOS |= {n for n, _ in CLIPES_MENU}; FC.confere = AT.confere; FC.acrescenta(entra, saida)
if __name__ == '__main__':
    a = sys.argv
    if a[1] == 'confere': AT.LACOS |= {n for n, _ in CLIPES_MENU}; [AT.confere(n, f()) for n, f in CLIPES_MENU]; FC.B = BF; _conf('Menu', menu_fiscal())
    elif a[1] == 'fiscal': acrescenta_fiscal(a[2], a[3])
    else: acrescenta_menu(a[1], a[2])
