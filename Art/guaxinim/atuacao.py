"""Atuacao dos guaxinins para a abertura, o patio e a volta para casa.
python3 atuacao.py Guaxinim.glb saida.glb          acrescenta ao GLB (malha, pele e clipes antigos ficam byte a byte)
python3 atuacao.py previa Guaxinim.glb pasta Clipe quadro,quadro,...
Poses-chave passam por molas: o quadril puxa, cabeca e maos chegam depois, a cauda por ultimo; os pes voltam para o chao no fim.
O esqueleto nao tem orelha, sobrancelha, palpebra nem dedo: a atuacao e de cabeca, queixo, tronco, bracos e cauda."""
import math, sys
from titulo import *
from titulo import B_ as B
from esqueleto import matrizes, posar, membro
from scipy.spatial.transform import Rotation as R_, Slerp
import fiscal_clipes as FC
from fiscal_clipes import eixos, corpo_glb
O = (0, 0, 0); FPS = 30; IX = {n: i for i, n in enumerate(B)}; PZ = B['peE'][1][2]; SENTA = .28/.85+.089-B['quadril'][1][2]   # assento a 28 cm no jogo (escala .85)
R3 = lambda x=0, y=0, z=0: rot('z', z)@rot('y', y)@rot('x', x)
def fora_da_roupa(G, alvo):                         # o moletom da prancha e mais cheio na frente: mao que cairia dentro dele avanca ate encostar
    from bichos import torso
    p = (np.linalg.inv(G)@np.r_[np.float64(alvo), 1])[:3]; q = np.repeat(p[None], 40, 0); q[:, 1] -= np.arange(40)*.005; d = torso((q-[0, 0, .25*(GV.AL-1)]).astype(np.float32)); k = int(np.argmax(d > .045)) if p[1] < .02 and d[0] <= .045 and (d > .045).any() else 0; return (G@np.r_[q[k], 1])[:3]
def braco(P, l, alvo, polo=None, mao=None, ombro=O):         # punho em alvo (mundo); cotovelo para polo; ombro = quanto a omoplata avanca; mao = (para onde os dedos apontam, para onde a palma olha)
    s = 1 if l == 'E' else -1; polo = (s*.8, .5, -.5) if polo is None else polo; M = matrizes(B, P); G = M[IX['peito']]; a, b, c = (np.float64(B[n+l][1]) for n in ('braco', 'antebraco', 'mao')); alvo = fora_da_roupa(G, alvo); S = (G@np.r_[a+ombro, 1])[:3]; u, v = b-a, c-b; l1, l2 = ln(u), ln(v); t = np.float64(alvo)-S; r = ln(t); mx = (l1+l2)*.985; braco.falta = max(braco.falta, r-mx); q = float(np.clip(r, abs(l1-l2)+.03, mx)); e = t/r
    h = np.float64(polo); h = un((h-e*(h@e))[None])[0]; x = (l1*l1+q*q-l2*l2)/(2*q); J = e*x+h*np.sqrt(max(l1*l1-x*x, 1e-6)); n0 = np.cross(u, v); n1 = np.cross(J, e*q-J); G1 = eixos(J, n1)@eixos(u, n0).T; G2 = eixos(e*q-J, n1)@eixos(v, n0).T
    P['braco'+l] = (G[:3, :3].T@G1, tuple(ombro)); P['antebraco'+l] = (G1.T@G2, O); d0 = np.float64(B['mao'+l][2])-c; P['mao'+l] = (G2.T@eixos(*mao)@eixos(d0, (-s, 0, 0)).T, O) if mao else (np.eye(3), O); return P
braco.falta = 0.
def pose(q=O, dq=O, col=O, pei=O, cab=O, bico=0, E=None, D=None, rabo=O):   # angulos (x frente/baixo, y tomba, z vira para +X); E e D = (alvo, cotovelo, mao) ou angulos soltos
    P = dict(quadril=(R3(*q), tuple(dq)), coluna=(R3(*col), O), peito=(R3(*pei), O), cabeca=(R3(*cab), O), queixo=(rot('x', bico), O))
    for l, a in (('E', E), ('D', D)):
        s = 1 if l == 'E' else -1
        if a is None: P['braco'+l] = (rot('x', -6)@rot('y', -11*s), O); P['antebraco'+l] = (rot('x', -22), O); P['mao'+l] = (rot('x', -4), O)
        else: braco(P, l, *a)
    rx, ry, rz = (*rabo, 0, 0)[:3]
    for i in range(4): P['rabo%d' % (i+1)] = (R3(rx*(1-.1*i), ry, rz*(1+.15*i)), O)
    return P
MOLA = dict(quadril=(5, .78, -1.6), coluna=(6, .72, -1.), peito=(7, .64, -.6), braco=(8.5, .62, -.2), antebraco=(10, .55, .3), mao=(9, .45, .8), cabeca=(7, .55, .3), queixo=(12, .7, -.4), rabo1=(4.2, .5, 1.5), rabo2=(3.8, .42, 3), rabo3=(3.4, .38, 4.5), rabo4=(3, .34, 6))
def vezes(a, b): return (a[3]*b[0]+a[0]*b[3]+a[1]*b[2]-a[2]*b[1], a[3]*b[1]-a[0]*b[2]+a[1]*b[3]+a[2]*b[0], a[3]*b[2]+a[0]*b[1]-a[1]*b[0]+a[2]*b[3], a[3]*b[3]-a[0]*b[0]-a[1]*b[1]-a[2]*b[2])
def molas(chaves, n, laco=False, calma=1.):          # n+1 poses; em laco, roda tres voltas e fica com a ultima
    if laco: v = 3; ch = [(k+n*j, p) for j in range(v) for k, p in chaves if k < n]+[(n*v, chaves[0][1])]; N = n*v
    else: ch, N = chaves, n
    t = np.array([k for k, _ in ch], float); H = 1/FPS/6; o = [dict() for _ in range(N+1)]
    for nome in B:
        if nome not in MOLA and nome.rstrip('ED') not in MOLA: continue   # raiz, pernas (membro) e rosto (UMartAnim)
        q = [p.get(nome, (np.eye(3), O)) for _, p in ch]; S = Slerp(t, R_.from_matrix(np.stack([a for a, _ in q]))); T = np.array([A(*b) for _, b in q], float); hz, z, at = MOLA.get(nome) or MOLA[nome.rstrip('ED')]; hz *= calma
        w2 = (2*np.pi*hz)**2; c = 2*z*2*np.pi*hz; f_ = np.clip(np.arange((N+1)*6)/6-at+1.6*7/hz, t[0], t[-1]); i_ = np.clip(np.searchsorted(t, f_, 'right')-1, 0, len(t)-2); d = t[i_+1]-t[i_]; u = (f_-t[i_])/d; u = u*u*(3-2*u)
        aq = S(np.clip(t[i_]+u*d, t[0], t[-1])).as_quat().tolist(); ap = (T[i_]*(1-u)[:, None]+T[i_+1]*u[:, None]).tolist(); r = R_.from_matrix(q[0][0]).as_quat().tolist(); p = T[0].tolist(); w, v = [0.]*3, [0.]*3; rs, ts = [], []
        for f in range((N+1)*6):                     # quaternio na mao: chamar o scipy a cada sexto de quadro custava 20 s por clipe
            if f % 6 == 0: rs.append(r); ts.append(tuple(p))
            e = vezes(aq[f], (-r[0], -r[1], -r[2], r[3])); g = 1. if e[3] >= 0 else -1.; s = math.sqrt(e[0]*e[0]+e[1]*e[1]+e[2]*e[2]); g *= 2*math.atan2(s, abs(e[3]))/s if s > 1e-12 else 2.
            w = [x+(y*g*w2-x*c)*H for x, y in zip(w, e)]; m = math.sqrt(w[0]*w[0]+w[1]*w[1]+w[2]*w[2])*H; h = math.sin(m/2)/m*H if m > 1e-9 else H/2; r = vezes((w[0]*h, w[1]*h, w[2]*h, math.cos(m/2)), r); b = ap[f]; v = [x+((y-z_)*w2-x*c)*H for x, y, z_ in zip(v, b, p)]; p = [x+y*H for x, y in zip(p, v)]
        for f, (R, b) in enumerate(zip(R_.from_quat(rs).as_matrix(), ts)): o[f][nome] = (R, b)
    if laco: o = o[-n-1:]; o[-1] = o[0]
    return o
def arrasta(ps, k=.9, laco=False):                   # a cauda fica para tras quando o quadril vira ou desce
    a = np.array([[np.degrees(np.arctan2(p['quadril'][0][1, 0], p['quadril'][0][0, 0])), p['quadril'][1][2]*170] for p in ps]); n = len(ps); m = n-1
    for f, p in enumerate(ps):
        for i in range(4): g = f-2-2.5*i; g = g % m if laco else max(g, 0); j = int(g); d = (a[min(j+1, m)]*(g-j)+a[j]*(1-g+j)-a[f])*k*(.5+.25*i); R, t = p['rabo%d' % (i+1)]; p['rabo%d' % (i+1)] = (R3(d[1], 0, d[0])@R, t)
    if laco: ps[-1] = ps[0]
    return ps
def pisa(ps, E=.004, D=.03, bE=None, bD=None):       # E, D: y do pe (numero ou lista por quadro); b*: (altura extra, bico) por quadro
    for f, p in enumerate(ps):
        for l, y, b in (('E', E, bE), ('D', D, bD)): y = y if np.isscalar(y) else y[f]; z, g = (0, 0) if b is None else b(f); membro(p, B, 'quadril', ('coxa'+l, 'canela'+l, 'pe'+l), (y, PZ+z+max(0, .1*np.sin(np.radians(g)))), g)
    return ps
def pend(ps, bal=8, w=lambda f: 0.):                 # sentado: coxa para a frente, canela pendurada e balancando
    for f, p in enumerate(ps):
        h = B['quadril'][1][2]+p['quadril'][1][2]-.02; y = p['quadril'][1][1]
        for l, s in (('E', 0), ('D', 2.2)): g = bal*np.sin(w(f)+s); membro(p, B, 'quadril', ('coxa'+l, 'canela'+l, 'pe'+l), (y-.125-.135*np.sin(np.radians(g+6)), h-.03-.135*np.cos(np.radians(g+6))), -4-g*.6)
    return ps
sai = lambda ps: [(p, O) for p in ps]
def solo(ch, n, laco=False, calma=1., k=.9, **kw): return sai(pisa(arrasta(molas(ch, n, laco, calma), k, laco), **kw))
def banco(ch, n, laco=False, bal=8, voltas=1, calma=1.): return sai(pend(arrasta(molas(ch, n, laco, calma), .5, laco), bal, lambda f: 2*np.pi*voltas*f/n))
SN = lambda y=0, z=0: (0, y, SENTA+z); T = lambda *v: v
def fala(ps, silabas, g=17):                         # queixo por silaba: fecha entre uma e outra, com acento e pausa
    n = len(ps)-1
    for f, (p, _) in enumerate(ps[:-1]): a = sum(k*np.exp(-((((f-c+n/2) % n)-n/2)/2.1)**2) for c, k in silabas); p['queixo'] = (rot('x', g*min(a, 1.25)), O); R, t = p['cabeca']; p['cabeca'] = (R@rot('x', -2.2*a), t)
    ps[-1] = ps[0]; return ps
# mao: (dedos, palma)
FR, CIMA, BAIXO = (0, -1, 0), (0, 0, 1), (0, 0, -1)
mE = lambda x, y, z, d=(0, -.8, -.4), p=(-1, 0, 0), c=None: ((x, y, z), c, (d, p)); mD = lambda x, y, z, d=(0, -.8, -.4), p=(1, 0, 0), c=None: ((-x, y, z), c, (d, p))
def falar_calmo():
    n = 90; a = pose((2, 1.5, 0), (.012, 0, -.015), (2,), (0, 0, 3), (-2, 3, 6), 0, mE(.20, -.17, .56, (.2, -1, .2), (-.3, 0, 1)), None, (0, 0, 6))
    b = pose((3, -1, -2), (-.004, 0, -.02), (3,), (1, 0, -4), (2, -3, -6), 0, mE(.24, -.19, .60, (.5, -1, .3), (-.2, 0, 1)), mD(.21, -.13, .52, (-.2, -1, .1), (.3, 0, 1)), (0, 0, -7)); c = pose((2, 1, 2), (.010, 0, -.012), (1,), (-2, 0, 5), (-3, 5, 9), 0, mE(.17, -.16, .53, (0, -1, .1), (-.4, 0, .8)), mD(.24, -.17, .57, (-.4, -1, .3), (.2, 0, 1)), (0, 0, 4))
    return fala(solo([(0, a), (28, b), (56, c)], n, True), [(4, .7), (10, 1), (15, .5), (22, .9), (34, .8), (40, .5), (46, 1.1), (58, .6), (64, .9), (70, .7), (77, 1)])
def falar_bravo():
    n = 75; k = lambda s, g, t=0: pose((7, 0, 3*s), (.012*s, -.015, -.035), (7,), (4+g, 0, 6*s), (-3+.7*g, 3*s, 5*s+t), 0, mE(.235, -.20, .70+(.05 if g < 0 else -.03), (0, -.5, 1), (-1, 0, 0), (.8, .2, -.6)) if s > 0 else mE(.23, -.10, .50, (0, -.3, -1), (-1, 0, 0)), mD(.235, -.20, .70+(.05 if g < 0 else -.03), (0, -.5, 1), (1, 0, 0), (-.8, .2, -.6)) if s < 0 else mD(.23, -.10, .50, (0, -.3, -1), (1, 0, 0)), (-14, 0, 10*s))
    return fala(solo([(0, k(1, -6)), (6, k(1, 9)), (13, k(1, -5)), (19, k(1, 10)), (32, k(1, 2, -8)), (40, k(-1, -6)), (46, k(-1, 9)), (53, k(-1, -5)), (59, k(-1, 10)), (68, k(-1, 2, 8))], n, True, 1.15), [(6, 1.2), (13, .7), (19, 1.25), (26, .8), (31, 1), (45, 1.2), (52, .7), (58, 1.25), (65, .9), (70, .6)], 24)
def negar():
    p = lambda z, x=6: pose((2, 0, z*.10), (0, 0, -.02), (3,), (2, 0, z*.16), (x, 0, z), 2, None, None, (0, 0, -z*.3)); return solo([(0, p(0, 0)), (5, p(7, -4)), (11, p(-30)), (17, p(28)), (23, p(-22)), (28, p(12)), (36, p(0, 0))], 36)
def apontar():                                       # mao direita, braco todo, um dedo de cada vez que ele nao tem
    r = pose((2,), (0, 0, -.015)); a = pose((-2, 0, -8), (-.01, .02, -.035), (-3,), (-4, 0, -14), (4, 0, 10), 0, None, mD(.16, -.10, .62, (.2, -.4, 1), (1, 0, 0), (-.8, .5, 0)), (6, 0, 8)); b = pose((6, 0, 9), (.012, -.025, -.025), (5,), (3, 0, 16), (0, 0, -20), 10, mE(.25, .06, .50, (.2, .2, -1), (-1, 0, 0)), mD(.12, -.40, .72, (0, -1, .06), (.1, 0, -1), (-.8, .2, -.6)), (-10, 0, -10)); return solo([(0, r), (9, a), (16, b), (42, b)], 42)
def cruzar():
    n = 90; k = lambda s, y=0, z=0: pose((-2, 2*s, 0), (.010*s, .01, -.012+z), (-1,), (-3+1.5*z*100*.6, 0, 2*s), (4, 5*s, -7+y), 0, ((-.075, -.165, .60+z), (.9, -.1, -.5), ((-1, -.15, .25), (0, 1, 0))), ((.075, -.205, .585+z), (-.9, -.1, -.5), ((1, -.1, .2), (0, 1, 0))), (0, 0, 9*s)); return solo([(0, k(1)), (22, k(1, 3, .006)), (45, k(-1, 14)), (68, k(-1, 11, .006))], n, True, D=.05, bD=lambda f: (0, -16*max(0, np.sin(2*np.pi*f/18))))   # o pe bate de impaciencia
def levantar_mao():
    r = pose((2,), (0, 0, -.015)); a = pose((5, 0, 0), (0, 0, -.045), (6,), (4,), (12, 0, 4), 0, None, None, (-8, 0, 0)); b = pose((-2, 5, 0), (.012, 0, .008), (-3, 7), (-3, 11), (-8, 4, 0), 9, None, ((-.27, -.06, .97), (-1, .4, 0), ((-.15, -.08, 1), (0, -1, 0))), (10, 0, 8)); c = pose((-1, 4, 0), (.010, 0, 0), (-2, 6), (-2, 10), (-6, 6, -6), 3, None, ((-.255, -.07, .965), (-1, .4, 0), ((.15, -.08, 1), (0, -1, 0))), (8, 0, -4)); return solo([(0, r), (8, a), (16, b), (26, c), (36, b), (48, c)], 48)
def mao_centro():                                    # todas as patas no meio: braco reto, palma para baixo
    r = pose((2,), (0, 0, -.015)); a = pose((0, 0, -4), (0, .02, -.03), (0,), (-2, 0, -8), (2,), 0, None, mD(.18, -.06, .62, (0, -.6, .8), (0, 0, -1), (-.9, .5, 0)), (0, 0, 6)); b = pose((9, 0, 6), (0, -.03, -.03), (8,), (6, 0, 12), (-6, 0, -10), 6, mE(.23, .02, .50, (0, 0, -1)), mD(.03, -.36, .57, (.05, -1, -.12), (0, 0, -1), (-.8, .3, -.4)), (-10, 0, -6)); c = pose((12, 0, 6), (0, -.03, -.045), (9,), (7, 0, 12), (-8, 0, -10), 10, mE(.23, .02, .50, (0, 0, -1)), mD(.03, -.36, .51, (.05, -1, -.2), (0, 0, -1), (-.8, .3, -.4)), (-14, 0, -6)); return solo([(0, r), (9, a), (18, b), (28, c), (34, b), (48, b)], 48)
PASSO, VP = 48, .285                              # passo dramatico: 48 quadros; velocidade no jogo em m/s (91 cm em 3,2 s no filme)
def passo_dramatico():
    n = PASSO; o = []; ap = .62; lp = VP/.85*ap*n/FPS
    for f in range(n+1):
        t = (f % n)/n; w = 2*np.pi*t; c, s = np.cos(w), np.sin(w); p = pose((4, 5*s, -10*c), (.020*s, 0, -.030+.018*np.cos(2*w-3.4)), (-2, 0, 6*c), (-4, 0, 13*c), (6-2*np.cos(2*w), -4*s, -11*c), 0)
        for l, g in (('E', 1), ('D', -1)): p['braco'+l] = (rot('x', 30*g*np.cos(w-.25)-4)@rot('y', -20*g), O); p['antebraco'+l] = (rot('x', -30+14*g*np.cos(w-.8)), O); p['mao'+l] = (rot('x', 14*g*np.cos(w-1.3)), O)
        for i in range(4): p['rabo%d' % (i+1)] = (R3(-10+4*np.cos(2*w-i*.7), 0, 20*np.sin(w-i*.75)), O)
        for l, q in (('E', t), ('D', (t+.5) % 1)):
            if q < ap: k = q/ap; b = np.interp(k, [0, .16, .55, 1], [-20, 0, 0, 36]); y = lp*(2*k-1)/2-.12*(1-np.cos(np.radians(max(b, 0)))); z = 0
            else: k = (q-ap)/(1-ap); e = k*k*(3-2*k); y = lp*(1-2*e)/2; b = np.interp(k, [0, .3, .75, 1], [36, 40, -14, -20]); z = .075*np.sin(np.pi*k)**1.2
            membro(p, B, 'quadril', ('coxa'+l, 'canela'+l, 'pe'+l), (y+.014, PZ+z+max(0, .1*np.sin(np.radians(b)))+max(0, -.03*np.sin(np.radians(b)))), b)
        o.append(p)
    passo_dramatico.v = lp*.85/(ap*n/FPS); return sai(o)
def abrir_porta():                                   # agarra o puxador (direita), puxa com o corpo, solta e admira
    r = pose((2,), (0, 0, -.015)); m = lambda y, z: ((-.13, y, z), (-.8, .4, -.5), ((.1, -1, .1), (1, 0, 0))); a = pose((8, 0, 6), (0, -.03, -.03), (6,), (4, 0, 12), (-2, 0, -4), 0, None, m(-.37, .66), (-6, 0, 4)); b = pose((-4, 0, -6), (0, .045, -.05), (-6,), (-6, 0, -12), (6, 0, 8), 8, mE(.24, -.04, .56, (.4, -.4, 1)), m(-.20, .64), (12, 0, 14)); c = pose((-6, 0, -16), (-.02, .06, -.04), (-6,), (-6, 0, -26), (-2, 0, 30), 14, mE(.27, .0, .60, (.6, -.2, 1)), ((-.30, .02, .62), (-.6, .8, -.2), ((-.6, -.5, .3), (.5, -1, 0))), (10, 0, -16)); return solo([(0, r), (8, a), (14, a), (24, b), (34, c), (48, c)], 48, E=-.05, D=.06)
def encantado():
    n = 90; k = lambda s, z: pose((-3, 3*s, 0), (.018*s, 0, z), (-4,), (-6,), (-20, 9*s, 4*s), 11, ((.022, -.215, .655+z), (.8, .2, -.8), ((0, -.35, 1), (-1, 0, 0))), ((-.022, -.215, .655+z), (-.8, .2, -.8), ((0, -.35, 1), (1, 0, 0))), (12, 0, 16*s)); return solo([(0, k(1, 0)), (22, k(.2, .010)), (45, k(-1, 0)), (68, k(-.2, .010))], n, True, bE=lambda f: (0, 9+8*np.cos(4*np.pi*f/90+3.1)), bD=lambda f: (0, 9+8*np.cos(4*np.pi*f/90+3.1)))
def beliscar():                                      # pinca com a ponta da pata; escapa duas vezes; olha a pata vazia
    r = pose((2,), (0, 0, -.015)); m = lambda x, y, z: ((x-.02, y, z), (-.9, .3, .1), ((.1, -1, -.25), (1, 0, -.3))); k = lambda y, z, t=0, b=0: pose((12, 0, 6), (0, -.03, -.04), (9,), (6, 0, 12+t), (-10+b, 0, -12-t), 5, mE(.22, -.10, .55, (0, -1, .1), (-.4, 0, -1)), m(-.05+t*.002, y, z), (-10, 0, 8+t))
    o = pose((0,), (0, .01, -.03), (0,), (-2, 0, 4), (14, -8, -10), 12, mE(.23, -.02, .50, (0, -.3, -1)), ((-.06, -.24, .68), (-.9, .2, -.5), ((.1, -.5, 1), (.2, 1, 0))), (0, 0, -8)); return solo([(0, r), (9, k(-.30, .74)), (14, k(-.385, .70)), (18, k(-.34, .75, -6)), (23, k(-.39, .69, 4, 4)), (27, k(-.33, .76, 8, -6)), (38, o), (54, o)], 54, E=-.03, D=.06)
JZ = .062-.338                                        # joelho no chao
def ajoelha(ps, k):                                  # k(f) 0 em pe, 1 de joelhos: a canela deita para tras
    for f, p in enumerate(ps):
        q = k(f); h = B['quadril'][1][2]+p['quadril'][1][2]-.02
        for l, y0 in (('E', .004), ('D', .03)): membro(p, B, 'quadril', ('coxa'+l, 'canela'+l, 'pe'+l), (y0+(.105+p['quadril'][1][1]-y0)*q, PZ*(1-q)+.052*q+.075*np.sin(np.pi*q)), 165*q)
    return ps
def grito_(s=0., z=0.): return pose((-9, 0, 0), (0, .015, -.150+z), (-9,), (-11,), (-26+s, 2.5*s, 0), 30+s, ((.33, -.09, .70+.012*s), (.3, .6, -.7), ((1, -.4, .55), (0, -.5, 1))), ((-.33, -.09, .70-.012*s), (-.3, .6, -.7), ((-1, -.4, .55), (0, -.5, 1))), (16, -15, 6*s))
def joelhos():
    r = pose((2,), (0, 0, -.015)); a = pose((0,), (0, 0, .004), (-3,), (-5,), (-8,), 12, mE(.24, -.10, .62, (.3, -.6, 1), (0, -1, 0)), mD(.24, -.10, .62, (-.3, -.6, 1), (0, -1, 0)), (10,)); b = pose((14,), (0, 0, -.165), (10,), (8,), (22,), 4, mE(.20, -.16, .42, (0, -1, -.4), (0, 0, -1)), mD(.20, -.16, .42, (0, -1, -.4), (0, 0, -1)), (2, -9, 0)); g = grito_(); ps = molas([(0, r), (11, a), (15, a), (25, b), (36, b), (48, g), (66, g)], 66); return sai(ajoelha(arrasta(ps), lambda f: float(sm(15, 26, np.float32(f)))))
def joelhos_grito():
    n = 60; ps = molas([(0, grito_(1.5)), (10, grito_(-2, .004)), (20, grito_(2, 0)), (30, grito_(-1.5, .006)), (40, grito_(2.5, 0)), (50, grito_(-2, .004))], n, True); ps = ajoelha(arrasta(ps, .9, True), lambda f: 1.); ps[-1] = ps[0]; return sai(ps)
def digitar():                                       # em pe, batucando num tampo a 46 cm; olhos na conta
    n = 60; g = np.random.default_rng(5); ch = []; ps = []
    for f in range(0, n, 5): i = f//5; a, b = (.0, .030) if i % 2 else (.030, .0); x = .03*np.sin(i*2.1); ch.append((f, pose((9, 0, 0), (0, 0, -.04), (9,), (5+(1 if i % 2 else -1), 0, 2*np.sin(i)), (17 if i not in (9, 10) else -2, 0, 4*np.sin(i*.9)), 0, ((.085+x, -.255, .555+a), (.9, .3, -.2), ((-.1, -1, -.55), (0, 0, -1))), ((-.085+x, -.255, .555+b), (-.9, .3, -.2), ((.1, -1, -.55), (0, 0, -1))), (0, 0, 6*np.sin(2*np.pi*i/12)))))
    return solo(ch, n, True, 1.3)
def alongar():
    r = pose((2,), (0, 0, -.015)); c = lambda t, z=.0: pose((-3, t*.4, 0), (-.0012*t, 0, z), (-4, t*.5), (-6, t*.7), (-14, t*.3, 0), 4, ((.21-.002*t, -.03, .925), (1, .3, 0), ((-.7, 0, 1), (0, 0, 1))), ((-.21-.002*t, -.03, .925), (-1, .3, 0), ((.7, 0, 1), (0, 0, 1))), (8, 0, -t*.6)); b = pose((34,), (0, .05, -.05), (24,), (16,), (14,), 2, mE(.14, -.30, .30, (0, -.2, -1), (0, 1, 0)), mD(.14, -.30, .30, (0, -.2, -1), (0, 1, 0)), (-24,)); return solo([(0, r), (12, c(0, .010)), (22, c(16)), (32, c(-16)), (40, c(0)), (52, b), (58, b), (72, r)], 72)
def ajustar_mochila():
    r = pose((2,), (0, 0, -.015)); m = lambda dz, dy=0: (((.095, -.115+dy, .665+dz), (.9, -.2, -.6), ((-.1, .3, 1), (0, 1, 0))), ((-.095, -.115+dy, .665+dz), (-.9, -.2, -.6), ((.1, .3, 1), (0, 1, 0)))); h = lambda z, x, dz, cab: pose((6-x, 0, 0), (0, 0, z), (4-x,), (4-x,), cab, 0, *m(dz+z*.8), (-x, 0, 0)); return solo([(0, r), (9, h(-.055, 0, 0, (8,))), (14, h(.008, 9, .01, (-6,))), (19, h(-.045, 0, 0, (4,))), (28, h(-.015, 3, 0, (0, 0, 22))), (36, h(-.015, 3, 0, (0, 0, -8))), (48, r)], 48)
def ver_lanterna():                                  # orgulho do equipamento: gira a lanterna na mao direita e confere de um lado e do outro
    n = 90; k = lambda s, z, g: pose((3, 2*s, 0), (.010*s, 0, -.02), (4,), (4, 0, 3*s), (14+g, 9*s, -3+4*s), 0, mE(.075, -.215, .575+z, (-.5, -1, 0), (-.6, 0, .8)), ((-.05-.02*s, -.23, .615+z), (-.9, .2, -.5), ((.25+.45*s, -1, .25), (1, .3*s, 0))), (0, 0, 9*s)); return solo([(0, k(1, 0, 0)), (24, k(.6, .012, 3)), (45, k(-1, 0, 0)), (69, k(-.6, .012, -6))], n, True)
def bater_lanterna():                                # lanterna na direita, tapa com a esquerda, espera, tapa, acende na cara
    r = pose((2,), (0, 0, -.015)); d = lambda z=0: ((-.05, -.23, .60+z), (-.9, .2, -.5), ((.1, -1, .2), (1, 0, 0))); t = lambda dy, dz, cab: pose((5, 0, 0), (0, 0, -.025), (5,), (4,), cab, 0, ((.085, -.24+dy, .66+dz), (.9, .1, -.2), ((-.8, -.6, -.3), (-.2, 0, -1))), d(-.012 if dz < 0 else 0), (0, 0, 6)); s = pose((-7, 0, 0), (0, .03, -.03), (-6,), (-6,), (-14, 6, 0), 16, mE(.25, -.05, .62, (.6, -.4, 1)), d(.03), (16, 0, -8)); return solo([(0, r), (7, t(.02, .08, (14, 4))), (11, t(-.02, -.02, (18, 6))), (15, t(.02, .06, (14, 8))), (21, t(.02, .09, (12, 10))), (25, t(-.02, -.025, (20, 6))), (31, s), (42, s)], 42)
SE = lambda x=.10, y=-.115, z=.0: ((x, y, .50+z), (.9, .4, .1), ((-.1, -1, -.3), (0, 0, -1))); SD = lambda x=.10, y=-.115, z=.0: ((-x, y, .50+z), (-.9, .4, .1), ((.1, -1, -.3), (0, 0, -1)))
def sentado():
    n = 120; k = lambda s, z, c: pose((-3, 1*s, 0), SN(0), (4+z,), (3-z,), c, 0, SE(), SD(), (18, 0, 10*s)); return banco([(0, k(1, 0, (0, 2, 4))), (30, k(.3, 2, (2, 0, 10))), (60, k(-1, 0, (-2, -3, -8))), (92, k(-.3, 2, (4, 0, -4)))], n, True)
VOLANTE = ((0, -.265, .647), .150/.85, 38)           # no espaco do ator sentado: centro, raio, inclinacao
def aro(a):                                          # ponto do aro no angulo a (0 = direita de quem dirige, 90 = em cima)
    c, r, i = VOLANTE; R = rot('x', -90+i); return R@A(-r*np.cos(np.radians(a)), 0, 0)+A(*c)+np.float32([0, np.sin(np.radians(a))*r*-np.sin(np.radians(i)), np.sin(np.radians(a))*r*np.cos(np.radians(i))])
def dirigir():                                       # o volante gira 10 graus para cada lado no mesmo laco: ver VOLANTE_GIRO
    n = 90
    def k(g, c, z=0): e, d = aro(192+g), aro(-12+g); s = .045; return pose((3, 0, 0), SN(-.01, z), (8,), (7, 0, -g*.3), c, 0, ((e[0]+.012, e[1]+s, e[2]-.015), (.8, .3, -.8), ((-.2, -1, .35), (-.8, -.5, 0))), ((d[0]-.012, d[1]+s, d[2]-.015), (-.8, .3, -.8), ((.2, -1, .35), (.8, -.5, 0))), (18, 0, 6))
    return banco([(0, k(0, (-4, 0, 0))), (18, k(10, (-4, 3, 5), .004)), (36, k(2, (-2, 0, 0))), (54, k(-10, (-5, -3, -5), .004)), (74, k(-2, (-3, 0, 14)))], n, True, bal=2)
def sacolejo():                                      # pancada no buraco: sobe do banco, bate a cabeca para baixo e assenta
    k = lambda z, x, c, b, h=0: pose((-3+x*.3,), SN(0, z), (4+x,), (3+x,), c, b, SE(.10+h, -.115, z+h), SD(.10+h, -.115, z+h), (18+x,)); r = k(0, 0, (0,), 0); return banco([(0, r), (3, k(-.018, 7, (12,), 0)), (7, k(.055, -8, (-14, 5), 16, .07)), (11, k(-.022, 9, (20, -4), 3, .02)), (16, k(.008, -2, (-4, 2), 2)), (24, r)], 24, bal=5, calma=1.6)
def rir_(P, n, passo_, f0=1.): return fala(P, [(f, f0*(1 if i % 2 else .8)) for i, f in enumerate(range(2, n, passo_))], 20)
def rir():                                           # barriga na mao, joelho mole, cabeca para tras e para baixo
    n = 60; ch = [(f, pose((10+4*c-3*u, 3*np.sin(2*np.pi*f/n), 0), (.012*np.sin(2*np.pi*f/n), 0, -.045+.016*u), (9+6*c-3*u,), (7+8*c-3*u,), (-20+22*c, 6*np.sin(2*np.pi*f/n), 0), 14, ((.04, -.20, .555+.006*u), (.9, 0, -.5), ((-1, -.2, -.1), (0, 1, 0))), mD(.23, -.10, .47+.02*u, (0, -.6, -.8), (.6, 0, -.6)), (-8*u, 0, 8*np.sin(2*np.pi*f/n)))) for f in range(0, n, 5) for u in ((f//5) % 2*2-1,) for c in (.5-.5*np.cos(2*np.pi*f/n),)]; return rir_(solo(ch, n, True, 1.2), n, 10)
def rir_sentado():
    n = 60; ch = [(f, pose((-3+6*c, 0, 0), SN(0, .006*(u+1)), (2+9*c-3*u,), (0+9*c-3*u,), (-22+34*c, 7*np.sin(2*np.pi*f/n), 0), 14, ((.05, -.19, .60), (.9, 0, -.5), ((-1, -.2, -.1), (0, 1, 0))), ((-.13, -.15, .52+.030*(u+1)*(1 if f > 25 else .1)), (-.9, .3, .2), ((.1, -1, -.2), (0, 0, -1))), (18, 0, 8*np.sin(2*np.pi*f/n)))) for f in range(0, n, 5) for u in ((f//5) % 2*2-1,) for c in (.5-.5*np.cos(2*np.pi*f/n),)]; return rir_(banco(ch, n, True, 16, 2, 1.2), n, 10)
def congelar():                                      # estala duro: queixo cai, bracos colados, cauda em pe
    r = pose((2,), (0, 0, -.015)); a = pose((-3,), (0, .012, .010), (-3,), (-5,), (-9,), 17, mE(.215, -.03, .43, (.6, -.5, -.5), (0, 0, -1)), mD(.215, -.03, .43, (-.6, -.5, -.5), (0, 0, -1)), (-34, 0, 0)); ps = molas([(0, r), (3, pose((6,), (0, 0, -.03), (4,), (3,), (8,), 0)), (7, a), (30, a)], 30, calma=1.7); tr = lambda f: .5*np.exp(-((f-14)/6.)**2)*np.sin(f*2.6)
    for f, p in enumerate(ps): R, t = p['cabeca']; p['cabeca'] = (rot('y', 2*tr(f))@R, t)
    return sai(pisa(ps))
def acenar():                                        # pula de leve e agita os dois bracos para o sensor la em cima
    r = pose((2,), (0, 0, -.015)); k = lambda s, z=0.: pose((-3, 4*s, 0), (.014*s, 0, z), (-4, 3*s), (-5, 5*s), (-22, -4*s, 0), 9, mE(.275-.03*s, -.07, .905, (.55*s, -.1, 1), (0, -1, 0)), ((-.275-.03*s, -.07, .905), (-1, .3, 0), ((-.55*s, -.1, 1), (0, -1, 0))), (8, 0, 12*s)); h = lambda s, z=0: k(s, z); a = pose((6,), (0, 0, -.05), (5,), (4,), (-4,), 0, None, None, (-8,)); return solo([(0, r), (7, a), (14, h(1, .012)), (19, h(-1)), (24, h(1, .012)), (29, h(-1)), (34, h(1, .012)), (39, h(-1)), (48, r)], 48, calma=1.15)
def olhar_tras():
    r = pose((2,), (0, 0, -.015)); a = pose((3, 0, -5), (0, 0, -.03), (2,), (2, 0, -8), (6, 0, -10)); b = pose((3, 0, 20), (.012, .01, -.030), (3, 0, 18), (2, 0, 26), (0, 6, 52), 5, mE(.23, .02, .52, (.3, .2, -1)), mD(.15, -.17, .58, (.3, -1, .4), (1, 0, 0)), (-6, 0, -12)); return solo([(0, r), (6, a), (14, b), (28, b), (42, r)], 42)
def espiar():                                        # estica o corpo para o lado, mao no batente, olha, recua
    r = pose((2,), (0, 0, -.015)); a = pose((8, 0, 0), (-.01, .01, -.06), (6,), (4,), (4,), 0, None, None, (-6, 0, 6)); b = lambda c, z=0: pose((9, 13, 0), (.062, -.02, -.045+z), (8, 9), (5, 8), (-14, 14, c), 5, ((.31, -.24, .66), (.8, .5, -.4), ((0, -.3, 1), (.5, -1, 0))), mD(.20, -.02, .52, (-.2, -.3, -1)), (-4, 0, -14)); return solo([(0, r), (9, a), (20, b(8)), (30, b(-12)), (40, b(16, .004)), (47, b(4)), (60, r)], 60)
def dancar1():                                       # rebolado: punhos girando na frente, quadril no contratempo
    n = 64; ch = []
    for i in range(16): f = i*4; w = 2*np.pi*i/16; s = np.sin(2*w); u = np.cos(4*w); g = 4*w; ch.append((f, pose((6, 11*s, 8*np.cos(2*w)), (.036*s, 0, -.045+.022*u), (3, -8*s), (2, -8*s, -10*np.cos(2*w)), (4*u, 9*s, 8*np.sin(w)), 8+6*u, ((.055, -.225+.045*np.cos(g), .60+.055*np.sin(g)), (.9, .2, -.4), ((-1, -.2, .1), (0, 1, 0))), ((-.055, -.225-.045*np.cos(g), .60-.055*np.sin(g)), (-.9, .2, -.4), ((1, -.2, .1), (0, 1, 0))), (4, 0, 30*np.cos(2*w)))))
    c = lambda s: lambda f: (0, max(0, 22*np.sin(4*np.pi*f/64)*s)); return solo(ch, n, True, 1.35, bE=c(-1), bD=c(1))
def dancar2():                                       # galinha com orgulho: cotovelo batendo, pescoco indo e vindo, pisada alternada
    n = 48; ch = []
    for i in range(16): f = i*3; w = 2*np.pi*i/16; u = np.cos(4*w); s = np.sin(w); z = .055*u; ch.append((f, pose((12, 0, 9*s), (.022*s, .02, -.055+.018*u), (6,), (4, 0, 12*s), (-22-16*u, 0, 6*s), 9+9*u, ((.185+z, -.02, .635+z*.6), (1, .3, .45), ((-.8, -.5, .2), (0, 0, -1))), ((-.185-z, -.02, .635+z*.6), (-1, .3, .45), ((.8, -.5, .2), (0, 0, -1))), (-26+12*u, 0, 14*s))))
    st = lambda s: lambda f: (.055*max(0, np.sin(2*np.pi*f/48)*s), 0); return solo(ch, n, True, 1.5, bE=st(1), bD=st(-1))
def comemorar():
    r = pose((2,), (0, 0, -.015)); a = pose((14,), (0, .02, -.10), (10,), (8,), (10,), 0, mE(.20, .06, .44, (0, .5, -1)), mD(.20, .06, .44, (0, .5, -1)), (-18,)); V = lambda z, s, c: pose((-6, 0, 0), (0, 0, z), (-6,), (-8,), (-18, c, 0), 22, ((.20+.02*s, -.04, .945), (1, .3, 0), ((.3, -.1, 1), (0, -1, 0))), ((-.20-.02*s, -.04, .945), (-1, .3, 0), ((-.3, -.1, 1), (0, -1, 0))), (16, 0, c)); b = pose((8,), (0, 0, -.07), (6,), (2,), (-4,), 14, mE(.20, -.17, .70, (0, -.3, 1)), mD(.20, -.17, .70, (0, -.3, 1)), (-10,)); ps = arrasta(molas([(0, r), (8, a), (14, V(.01, 1, 0)), (20, V(.01, 1, 8)), (26, b), (32, V(.0, 1, -8)), (40, V(.0, -1, 6)), (54, V(-.01, 0, 0))], 54, calma=1.25)); alto = lambda f: .13*max(0, np.sin(np.pi*(f-13)/11)) if 13 < f < 24 else .06*max(0, np.sin(np.pi*(f-29)/8)) if 29 < f < 37 else 0
    pula = lambda f: (alto(f)*.86, 30*min(1, alto(f)/.05)); [p.update(quadril=(p['quadril'][0], (p['quadril'][1][0], p['quadril'][1][1], p['quadril'][1][2]+alto(f)))) for f, p in enumerate(ps)]; return sai(pisa(ps, bE=pula, bD=pula))
def empurrar_mala():                                 # duas maos na bagagem que nao cabe: encosta, forca, quase cai para a frente
    r = pose((2,), (0, 0, -.015)); m = lambda y, z: (((.10, y, z), (.9, .4, -.5), ((0, -.35, 1), (0, -1, 0))), ((-.10, y, z), (-.9, .4, -.5), ((0, -.35, 1), (0, -1, 0)))); a = pose((4,), (0, .05, -.06), (2,), (0,), (0,), 0, *m(-.17, .62), (4,)); b = pose((20,), (0, -.02, -.055), (14,), (6,), (-14,), 6, *m(-.40, .66), (-22,)); c = pose((25,), (0, -.045, -.065), (16,), (8,), (2, 5), 0, *m(-.42, .63), (-28,)); return solo([(0, r), (8, a), (14, b), (19, c), (23, b), (27, c), (36, r)], 36, E=-.07, D=.10, bD=lambda f: (0, 28*float(sm(10, 15, np.float32(f))*sm(36, 29, np.float32(f)))))
def biscoito_(y, z, cur=0., c=0.): return pose((4+cur*.4, 0, 0), (0, .01-.0006*cur, -.02), (5+cur*.5,), (3+cur*.4,), (c, 0, 0), 2, ((.072, y, z), (.9, .2, -.7), ((-.75, -.62, .20), (-.45, .80, -.35))), ((-.072, y, z), (-.9, .2, -.7), ((.75, -.62, .20), (.45, .80, -.35))), (6, 0, c))
def segurar_biscoito(): return solo([(0, biscoito_(-.285, .640)), (15, biscoito_(-.287, .645, 0, 2)), (30, biscoito_(-.285, .640)), (45, biscoito_(-.283, .636, 0, -2))], 60, True)   # as duas patas na frente do peito; o biscoito mora no osso maoD
def oferecer_biscoito(): return solo([(0, biscoito_(-.375, .610, 14)), (15, biscoito_(-.379, .616, 15, 2)), (30, biscoito_(-.375, .610, 14)), (45, biscoito_(-.371, .606, 13, -2))], 60, True)
MAO_FONE = lambda s: ((s*.221, -.124, .666), (-s*.60, -.10, .32), (-s*.42, .62, -.66))     # punho, dedos e palma na concha do fone, no espaco parado do peito
def nos_fones(P, k=(1, 1), extra=0.):
    M = matrizes(B, P)[IX['peito']]; R = M[:3, :3]
    for l, s, q in (('E', 1, k[0]), ('D', -1, k[1])):
        if q: a, d, p = MAO_FONE(s); braco(P, l, (M@np.r_[np.array(a)+(0, 0, extra), 1])[:3], tuple(R@A(s*.9, .2, -.7)), (R@un(A(*d)[None])[0], R@un(A(*p)[None])[0]))
    return P
def apertar_fones():                                 # agarra as conchas dos fones no pescoco e se encolhe na gola
    k = lambda x, y: nos_fones(pose((10, 0, 0), (0, .02, -.055), (9,), (7, 0, 0), (6+x, y, 0), 0, None, None, (-14,)), extra=.002*x); return solo([(0, k(0, 0)), (18, k(3, 2)), (36, k(0, 0)), (54, k(3, -2))], 72, True)
PRIMEIRA = dict(Sentado=sentado, Dirigir=dirigir, FalarCalmo=falar_calmo, FalarBravo=falar_bravo, CruzarBracos=cruzar, Encantado=encantado, Joelhos=joelhos, JoelhosGrito=joelhos_grito, Congelar=congelar, OlharTras=olhar_tras, AbrirPorta=abrir_porta, PassoDramatico=passo_dramatico, MaoCentro=mao_centro, VerLanterna=ver_lanterna)
SEGUNDA = dict(Acenar=acenar, AjustarMochila=ajustar_mochila, Alongar=alongar, Apontar=apontar, BaterLanterna=bater_lanterna, Beliscar=beliscar, Comemorar=comemorar, Digitar=digitar, EmpurrarMala=empurrar_mala, Espiar=espiar, LevantarMao=levantar_mao, Negar=negar, Rir=rir, RirSentado=rir_sentado, Sacolejo=sacolejo, Dancar1=dancar1, Dancar2=dancar2, SegurarBiscoito=segurar_biscoito, OferecerBiscoito=oferecer_biscoito, ApertarFones=apertar_fones)
CLIPES = list({**PRIMEIRA, **(SEGUNDA if 'tudo' in sys.argv else {})}.items())   # segunda leva: acrescente 'tudo' no fim do comando
LACOS = {'VerLanterna', 'FalarCalmo', 'FalarBravo', 'CruzarBracos', 'PassoDramatico', 'Encantado', 'JoelhosGrito', 'Digitar', 'Sentado', 'Dirigir', 'Rir', 'RirSentado', 'Dancar1', 'Dancar2', 'SegurarBiscoito', 'OferecerBiscoito', 'ApertarFones'}; SOLTOS = {'Sentado', 'Dirigir', 'Sacolejo', 'RirSentado'}
def confere(nome, ps):
    M = np.stack([matrizes(B, p, r) for p, r in ps]); g = (0, '', 0)
    for n in B: R = M[:, IX[n], :3, :3]; a = np.degrees(np.arccos(np.clip((np.einsum('kij,kij->k', R[1:], R[:-1])-1)/2, -1, 1))); g = max(g, (float(a.max()), n, int(a.argmax())))
    sola = [min((M[k, IX['pe'+l]]@np.r_[q, 1])[2] for q in (A(*B['pe'+l][2])+[0, 0, -.027], A(B['pe'+l][1][0], .045, 0))) for k in range(len(ps)) for l in 'ED']; volta = float(np.abs(M[0]-M[-1]).max()) if nome in LACOS else 0; rosto_ = (M[:, IX['cabeca']]@np.r_[0, -.24, .90, 1])[:, :3]; dm = min(float(ln((M[k, IX['mao'+l]]@np.r_[A(*B['mao'+l][2]), 1])[:3]-(M[k, IX['cabeca']]@np.r_[0, -.05, .92, 1])[:3])) for k in range(len(ps)) for l in 'ED')
    print('%-15s %3d q %.1fs giro/q %3.0f %s@%d  sola %+.3f..%+.3f  volta %.4f  braco curto %.3f  mao-cabeca %.2f' % (nome, len(ps)-1, (len(ps)-1)/FPS, *g, min(sola), max(sola), volta, max(braco.falta, 0), dm)); braco.falta = 0.; return M
def acrescenta(entra, sai_): FC.B = B; FC.confere = confere; FC.CLIPES = [(n, FPS, lambda f=f: GV.cauda_livre(B, f())) for n, f in CLIPES]; FC.acrescenta(entra, sai_)
def previa(arq, pasta, nome, quadros):
    corpo_ = previa.c = getattr(previa, 'c', None) or corpo(arq); ps = dict(CLIPES)[nome](); M = confere(nome, ps); im = []
    for q in quadros:
        d = Cena(); d.add('Chao', np.float32([(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)]), np.array([(0, 1, 2), (0, 2, 3)]), srgb('4a4c52'), 'plastico'); nome in SOLTOS and d.add('banco', *box_mesh((0, .02, .145), (.16, .16, .145+.039)), srgb('6a4a30'), 'plastico')
        for V, N, C, F, W, m in corpo_: v, n = posar(V, N, W, M[q]); d.add('f', v, F, C, m if m in MATS else 'pele', n)
        d.h = []; r = [np.ascontiguousarray(tone(render(d, 190, 230, 3, e, (0, -.03, .60), 30, [(1.5, -2.2, 2.4, .3, 15, 15, 14), (-2, -1, 2, .3, 9, 10, 13)], sky=(.07, .07, .08, .13, .13, .15), depth=2), 1.4)) for e in ((.55, -2.55, .95), (-2.5, -.6, .85))]
        cv2.putText(r[0], '%s %d' % (nome[:12], q), (5, 14), 0, .42, (255, 220, 60), 1); im.append(np.vstack(r))
    return np.hstack(im)
def corpo(arq): FC.B = B; return corpo_glb(arq)
if __name__ == '__main__':
    a = sys.argv
    if a[1] == 'previa': cv2.imwrite(a[3], np.vstack([previa(a[2], a[3], x.split(':')[0], [int(q) for q in x.split(':')[1].split(',')]) for x in a[4:] if ':' in x])[..., ::-1])
    elif a[1] == 'confere': [confere(n, f()) for n, f in CLIPES]; 'PassoDramatico' in dict(CLIPES) and print('passo dramatico %.3f m/s no jogo' % passo_dramatico.v)
    else: acrescenta(a[1], a[2])
