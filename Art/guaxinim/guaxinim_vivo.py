"""Guaxinim com esqueleto e animacoes.  python3 guaxinim_vivo.py saida.glb qualidade fracao_do_pelo
As pernas saem de cinematica inversa: na velocidade nominal (VEL, em m/s no jogo) o pe apoiado nao desliza."""
import sys
from guaxinim import *
from esqueleto import matrizes, posar
from exportar import mechas
from exportar_fiscal import pele
ESC, FPS = 1.15, 30                                # escala no jogo
CICLO = {'Andar': (14, 1.70, .60), 'Correr': (11, 3.70, .36), 'Furtivo': (18, .90, .66), 'Rastejar': (30, .65, .5)}   # quadros, m/s, fracao apoiada
AL = 1.35                                          # pernas 35% mais longas que na escultura: passo de gente
def estica(z): return np.where(z < .25, z*AL, z+.25*(AL-1))
def ossos_():
    B = {'raiz': (None, (0, 0, 0), (0, 0, .1)), 'quadril': ('raiz', (0, .01, .27), (0, .01, .36)), 'coluna': ('quadril', (0, .015, .38), (0, .015, .47)), 'peito': ('coluna', (0, .02, .48), (0, .02, .6)), 'cabeca': ('peito', (0, .02, .67), (0, .02, .85))}
    for s, n in ((1, 'E'), (-1, 'D')):
        J = lambda x, y, z: (s*x, y, z)
        B['braco'+n] = ('peito', J(.12, .015, .575), J(.212, .008, .42)); B['antebraco'+n] = ('braco'+n, J(.212, .008, .42), J(.24, -.027, .31)); B['mao'+n] = ('antebraco'+n, J(.24, -.027, .31), J(.243, -.035, .25))
        B['coxa'+n] = ('quadril', J(.101, 0, .25), J(.122, -.005, .155)); B['canela'+n] = ('coxa'+n, J(.122, -.005, .155), J(.14, .014, .05)); B['pe'+n] = ('canela'+n, J(.14, .014, .05), J(.142, -.08, .02))
    for i in range(4): B['rabo%d' % (i+1)] = ('rabo%d' % i if i else 'quadril', TP[i], TP[i+1])
    return B
RIG = {n: 'cabeca' for n in ('Olho', 'Nariz', 'Dentes', 'Bone', 'Fivela', 'Bigodes')}; RIG.update({n: 'peito' for n in ('Mochila', 'FivelaMochila', 'SacoMochila', 'SacoMochila2')})
def pesos_(nome, P, B):
    nm = list(B); ix = {n: i for i, n in enumerate(nm)}; W = np.zeros((len(P), len(nm)), np.float32); lado = lambda s: P[:, 0]*s
    if nome in RIG: W[:, ix[RIG[nome]]] = 1; return W
    if nome == 'Cabeca': k = sm(.62, .7, P[:, 2]); W[:, ix['cabeca']] = k; W[:, ix['peito']] = 1-k; return W
    if nome == 'Rabo':
        s, _ = rabo_s(P); u = s*4-.5; i = np.clip(np.floor(u), 0, 2).astype(int); k = np.clip(u-i, 0, 1); k = k*k*(3-2*k); r = np.arange(len(P)); W[r, ix['rabo1']+i] = 1-k; W[r, ix['rabo1']+i+1] = k; b = sm(.12, .0, s)[:, None]; W *= 1-b; W[:, ix['quadril']] += b[:, 0]; return W
    if nome == 'Garra':
        for s, n in ((1, 'E'), (-1, 'D')): W[lado(s) > 0, ix['pe'+n]] = 1
        return W
    usa = {'Maos': ('antebraco', 'mao'), 'Corpo': ('quadril', 'coluna', 'coxa', 'canela', 'pe', 'antebraco', 'braco', 'mao')}.get(nome, ('quadril', 'coluna', 'peito', 'braco', 'antebraco', 'coxa'))   # resto: moletom e o que esta preso nele
    q = mir(P); bracal = sm(.135, .19, q[:, 0]) if nome != 'Maos' else np.ones(len(P)); bracal = np.where((P[:, 2] < .27) | (nome not in ('Maos', 'Corpo') and P[:, 2] < .36), 0 if nome != 'Maos' else 1, bracal)
    if nome == 'Corpo': bracal = (np.minimum(cone(q, (.15, .01, .55), (.212, .008, .42), .05, .042), cone(q, (.212, .008, .42), (.236, -.022, .325), .043, .029)) < .014)*1.   # o quadril passa a 3 cm do punho
    if nome not in ('Maos', 'Corpo'):                 # manga: distancia ao eixo do braco contra o tronco
        bracal = sm(.012, -.03, cone(q, (.12, .015, .575), (.225, -.01, .4), .07, .07))*sm(.075, .15, q[:, 0])*(P[:, 2] > .34)
    for n in nm:
        base = n.rstrip('ED') if n[-1] in 'ED' and n not in ('raiz',) else n
        if base not in usa: continue
        s = {'E': 1, 'D': -1}.get(n[-1]) if base != n else None; d = np.maximum(cone(P, B[n][1], B[n][2], 0, 0), .004); w = d**-4.
        if s: w = w*(lado(s) > (0 if 'bra' in n or 'mao' in n else -.004)); w = w*(sm(-.02, .03, lado(s)) if base == 'coxa' else 1)
        w = w*(bracal if base in ('braco', 'antebraco', 'mao') else 1-bracal)
        if base == 'coxa' and nome != 'Corpo': w = w*.25*sm(.36, .29, P[:, 2])   # a barra do moletom so acompanha a coxa
        W[:, ix[n]] = w
    vazio = W.sum(1) < 1e-9; W[vazio, ix['quadril' if nome == 'Corpo' else 'peito']] = 1
    t = np.sort(W, 1)[:, -4][:, None]; W[W < t] = 0; return W/W.sum(1, keepdims=True)
# ---------------------------------------------------------------- poses
O = (0, 0, 0); X_ = lambda a: (rot('x', a), O)
def gira(x=0, y=0, z=0): return (rot('z', z)@rot('y', y)@rot('x', x), O)
def perna(P, B, n, alvo, bico):
    """dobra coxa e canela para o tornozelo chegar em alvo (y, z), joelho para frente (-Y); bico = inclinacao do pe"""
    M = matrizes(B, P); nm = list(B); Rq = M[nm.index('quadril')]; h = (Rq@np.r_[B['coxa'+n][1], 1])[1:3]; a, b, c = (np.array(B[k+n][1], float) for k in ('coxa', 'canela', 'pe')); u, v = (b-a)[1:], (c-b)[1:]; l1, l2 = ln(u), ln(v)
    d = np.array(alvo)-h; r = np.clip(ln(d), abs(l1-l2)+.01, (l1+l2)*.997); base = np.arctan2(d[1], d[0]); k = np.arccos(np.clip((l1*l1+r*r-l2*l2)/(2*l1*r), -1, 1))
    t1 = base-k; j = h+l1*np.array([np.cos(t1), np.sin(t1)]); p = h+r*np.array([np.cos(base), np.sin(base)]); t2 = np.arctan2(*(p-j)[::-1]); g = np.degrees
    G1 = rot('x', g(t1-np.arctan2(u[1], u[0]))); G2 = rot('x', g(t2-np.arctan2(v[1], v[0]))); Q = Rq[:3, :3]
    P['coxa'+n] = (Q.T@G1, O); P['canela'+n] = (G1.T@G2, O); P['pe'+n] = (G2.T@rot('x', bico), O)
def rabo_pose(P, z, x=0):
    for i in range(4): P['rabo%d' % (i+1)] = gira(x=x, z=z*(1-.0*i))
def marcha(B, nome, f):
    n, v, ap = CICLO[nome]; t = f/n; w = 2*np.pi*t; L = v/ESC*n/FPS*ap/2; ag = nome == 'Furtivo'; co = nome == 'Correr'; P = {}; c, s = np.cos(w), np.sin(w)
    alto = .19 if co else .3; baixa = .105 if ag else .055 if co else .035; bob = (.026 if co else .012)*np.cos(4*np.pi*(t-(.43 if co else .3))); incl = 26 if ag else 20 if co else 5
    P['quadril'] = (rot('x', incl*.45)@rot('z', (-9 if co else -7)*c)@rot('y', 3.5*s), (.012*s*(0 if co else 1), .02 if ag else 0, -baixa+bob))
    P['coluna'] = gira(incl*.3, 0, 5*c); P['peito'] = gira(incl*.25+2*np.cos(2*w), 0, (13 if co else 9)*c); P['cabeca'] = gira(-incl*.85-2*np.cos(2*w-.6), -2.5*s, -7*c)
    for lado, q in (('E', t), ('D', t+.5)):
        q %= 1; z0 = .05*AL
        if q < ap: k = q/ap; b = np.interp(k, [0, .16, .55, 1], [-16, 0, 0, 34 if not ag else 20]); y = L*(2*k-1)-.12*(1-np.cos(np.radians(max(b, 0)))); z = 0
        else: k = (q-ap)/(1-ap); e = k*k*(3-2*k); y = L*(1-2*e); b = np.interp(k, [0, .25, .75, 1], [34 if not ag else 20, 46 if co else 30, -8, -16]); z = (.15 if co else .06)*np.sin(np.pi*k)**1.2
        perna(P, B, lado, (y+.014, z0+z+max(0, .1*np.sin(np.radians(b)))+max(0, -.03*np.sin(np.radians(b)))), b)
    amp = 46 if co else 26 if not ag else 12
    for lado, g in (('E', 1), ('D', -1)):
        P['braco'+lado] = (rot('x', g*amp*c+(-8 if co else 0)-(30 if ag else 0))@rot('y', -(20 if co else 12)*g), O); P['antebraco'+lado] = X_((-78 if co else -62 if ag else -20)+g*(12 if co else 9)*np.cos(w-.5)); P['mao'+lado] = X_(8*g*np.cos(w-1))
    for i in range(4): P['rabo%d' % (i+1)] = gira(x=(-9 if co else -3)+3*np.cos(2*w-i*.7), z=(13 if co else 9)*np.sin(w-i*.8))
    return P, O
def parado(B, f, n, ag=False):
    w = 2*np.pi*f/n; r = np.sin(w*2); s = np.sin(w); P = {}; i_ = 26 if ag else 2
    P['quadril'] = (rot('x', i_*.45)@rot('y', 1.5*s), (.014*s, .02 if ag else 0, (-.105 if ag else -.012)+.003*r)); P['coluna'] = gira(i_*.3+1.2*r); P['peito'] = gira(i_*.25-1.5*r); P['cabeca'] = gira(-i_*.85+1.5*np.sin(2*w-.7), 2*np.sin(w+.5), 11*np.sin(w-.4)+4*np.sin(3*w))
    perna(P, B, 'E', (.004, .05*AL), 0); perna(P, B, 'D', (.04, .05*AL), 0)
    for lado, g in (('E', 1), ('D', -1)): P['braco'+lado] = (rot('x', -(32 if ag else 5)+2*r)@rot('y', -13*g), O); P['antebraco'+lado] = X_(-(62 if ag else 20)+2*np.sin(2*w-.5))
    for i in range(4): P['rabo%d' % (i+1)] = gira(z=10*np.sin(w-i*.7), x=2*np.sin(2*w-i))
    return P, O
def chao_(B, f, n, anda):                          # de bruços; rasteja puxando um braco por vez
    w = 2*np.pi*f/n; c, s = np.cos(w), np.sin(w); k = 1. if anda else 0.; r = np.sin(w)*(1-k); P = {}
    P['quadril'] = (rot('x', 84)@rot('y', 7*c*k)@rot('z', 6*s*k), (0, .18, -.19+.012*np.abs(s)*k)); P['coluna'] = gira(-7+1.5*r, 0, 8*c*k); P['peito'] = gira(-9+2*r, 0, 9*c*k); P['cabeca'] = gira(-34*k-14*(1-k)+3*r, (1-k)*16, (1-k)*28-9*c*k)
    for lado, g in (('E', 1), ('D', -1)):
        q = g*c*k; P['braco'+lado] = (rot('x', -118-34*q)@rot('y', -34*g), O); P['antebraco'+lado] = X_(-52+34*q-(1-k)*14); P['mao'+lado] = X_(20)
        dob = .5+.5*g*(-c if anda else 1); P['coxa'+lado] = (rot('x', 2-46*dob)@rot('y', (-14-26*dob)*g), O); P['canela'+lado] = X_(6+72*dob); P['pe'+lado] = X_(52)
    for i in range(4): P['rabo%d' % (i+1)] = gira(x=-16, z=5*np.sin(w-i*.7))
    return P, O
def junta(P, Q, k):
    from scipy.spatial.transform import Rotation as R_, Slerp
    o = {}
    for n in {**P, **Q}: a, b = P.get(n, (np.eye(3), O)), Q.get(n, (np.eye(3), O)); o[n] = (Slerp([0, 1], R_.from_matrix(np.stack([a[0], b[0]])))(k).as_matrix(), tuple(A(*a[1])*(1-k)+A(*b[1])*k))
    return o
def cair(B, f, n=24):                               # leva a pancada, os joelhos cedem, bate no chao e assenta
    P0, _ = parado(B, 0, 90); P1 = dict(P0); P1['quadril'] = (rot('x', -14)@rot('z', 22), (.02, .05, -.13)); P1['coluna'] = gira(-12, 0, 16); P1['peito'] = gira(-10, 8, 14); P1['cabeca'] = gira(26, 14, -20)
    for lado, g in (('E', 1), ('D', -1)): perna(P1, B, lado, (.02+.05*g, .05*AL), 0); P1['braco'+lado] = (rot('x', -60)@rot('y', -58*g), O); P1['antebraco'+lado] = X_(-34)
    P2, _ = chao_(B, 0, 60, False); k = np.interp(f, [0, 5, 15, n], [0, 1, 2, 2]); e = lambda x: x*x*(3-2*x)
    P = junta(P0, P1, e(k)) if k <= 1 else junta(P1, P2, (k-1)**1.7); q = P['quadril']; P['quadril'] = (q[0], (q[1][0], q[1][1], q[1][2]+.035*np.exp(-((f-18)/1.6)**2))); return P, O
def levantar(B, f, n=30):
    P0, _ = chao_(B, 0, 60, False); P2, _ = parado(B, 0, 90); P1, _ = parado(B, 0, 60, True); P1['braco'+'E'] = X_(-20); P1['bracoD'] = X_(-36); P1['antebracoE'] = X_(-24); P1['peito'] = gira(24); k = np.interp(f, [0, 16, n], [0, 1, 2]); e = lambda x: x*x*(3-2*x)
    return (junta(P0, P1, e(k)) if k <= 1 else junta(P1, P2, e(k-1))), O
def pegar(B, f, n=16):                              # abaixa, cata com a direita e joga para a mochila
    P0, _ = parado(B, 0, 90); P1, _ = parado(B, 0, 60, True); P1['peito'] = gira(24, 0, 14); P1['bracoD'] = (rot('x', -66)@rot('y', 4), O); P1['antebracoD'] = X_(-12); P1['cabeca'] = gira(-8); P2 = dict(P0); P2['bracoD'] = (rot('x', -150)@rot('y', 16), O); P2['antebracoD'] = X_(-96); P2['peito'] = gira(-4, 0, -12); e = lambda x: x*x*(3-2*x)
    k = np.interp(f, [0, 5, 7, 12, n], [0, 1, 1, 2, 3]); return (junta(P0, P1, e(k)) if k <= 1 else junta(P1, P2, e(k-1)) if k <= 2 else junta(P2, P0, e(k-2))), O
def apanhar(B, f, n=16):                            # pancada que nao derruba: tranco para tras e recupera
    P0, _ = parado(B, 0, 90); P1 = dict(P0); P1['quadril'] = (rot('x', -10)@rot('z', 18), (.03, .06, -.05)); P1['coluna'] = gira(-14, 0, 14); P1['peito'] = gira(-14, 10, 16); P1['cabeca'] = gira(22, 16, -26)
    for lado, g in (('E', 1), ('D', -1)): perna(P1, B, lado, (.05+.08*g, .05*AL), 0); P1['braco'+lado] = (rot('x', -50)@rot('y', -52*g), O); P1['antebraco'+lado] = X_(-50)
    k = np.interp(f, [0, 3, 6, n], [0, 1, .92, 0]); return junta(P0, P1, k*k*(3-2*k)), O
def no_ar(B, f, n=30):                             # salto: joelhos recolhidos, bracos abertos
    P, _ = parado(B, 0, 90); w = 2*np.pi*f/n; P['coluna'] = gira(10); P['cabeca'] = gira(-8)
    for lado, g in (('E', 1), ('D', -1)): perna(P, B, lado, (-.05+.07*g, .05*AL+.11+.03*g), 22); P['braco'+lado] = (rot('x', -28+4*np.sin(w))@rot('y', -62*g), O); P['antebraco'+lado] = X_(-34)
    for i in range(4): P['rabo%d' % (i+1)] = gira(x=-12+3*np.sin(w-i))
    return P, O
def clipes(B):
    laco = lambda g, n: [g(k % n) for k in range(n+1)]; o = [('Parado', FPS, laco(lambda f: parado(B, f, 90), 90), 'LINEAR'), ('FurtivoParado', FPS, laco(lambda f: parado(B, f, 60, True), 60), 'LINEAR')]
    o += [(k, FPS, laco(lambda f, k=k: marcha(B, k, f), CICLO[k][0]), 'LINEAR') for k in ('Andar', 'Correr', 'Furtivo')]+[('Ar', FPS, laco(lambda f: no_ar(B, f), 30), 'LINEAR'), ('Caido', FPS, laco(lambda f: chao_(B, f, 60, False), 60), 'LINEAR'), ('Rastejar', FPS, laco(lambda f: chao_(B, f, 30, True), 30), 'LINEAR')]
    return o+[(k, FPS, [g(B, f) for f in range(n+1)], 'LINEAR') for k, g, n in (('Cair', cair, 24), ('Levantar', levantar, 30), ('Pegar', pegar, 16), ('Apanhar', apanhar, 16))]
def modelo(q, frac, dens=.5):
    import escultura as E
    E.Q = q; rng = np.random.default_rng(1); c = guaxinim(rng, dens); B0 = ossos_(); W = [pesos_(p[0], p[1], B0) for p in c.p]; pecas = list(c.p)
    for nome, H, seg, k in zip(('Cabeca', 'Corpo', 'Maos', 'Rabo'), c.h, (4, 4, 2, 5), (1, 1, .5, 1)):
        if frac <= 0: break
        V, F, N, C = mechas(H, seg, frac*k, rng); m = len(V)//(2*seg+1); raiz_ = (V[:m]+V[m:2*m])/2; pecas.append(('Pelo'+nome, V, F, N, C, 'pelo')); W.append(np.tile(pesos_(nome, raiz_, B0), (2*seg+1, 1)))
    V, F = join([tube([b[:3], b[3:6]], b[6]*1.3, 4) for b in c.h[-1]]); pecas.append(('Bigodes', V, F, normals(V, F), np.broadcast_to(srgb('d8d0c8'), V.shape), 'pelo')); W.append(pesos_('Bigodes', V, B0))
    pecas = [(n, np.c_[V[:, :2], estica(V[:, 2])].astype(np.float32), F, N, np.clip(C, 0, 1)*np.ones_like(V), m) for n, V, F, N, C, m in pecas]
    B = {n: (p, (*a[:2], float(estica(np.float64(a[2])))), (*b[:2], float(estica(np.float64(b[2]))))) for n, (p, a, b) in B0.items()}; c.p = pecas; c.h = []; return c, W, B
def confere(B):
    """o pe apoiado anda para tras na velocidade do corpo e nao afunda"""
    nm = list(B)
    for k in ('Andar', 'Correr', 'Furtivo'):
        n, v, ap = CICLO[k]; ys = [(matrizes(B, marcha(B, k, f)[0])[nm.index('peE')]@np.r_[B['peE'][1], 1])[1:3] for f in np.arange(.1*n*ap, .8*n*ap, .1)]; m = np.diff([y for y, _ in ys])*10*FPS*ESC; print(k, 'pe apoiado %.2f..%.2f m/s, corpo %.2f' % (m.min(), m.max(), v)); assert np.abs(m-v).max() < .12*v
if __name__ == '__main__':
    MATS['pelo'] = (.65, .04, 0, 0, 0); c, W, B = modelo(float(sys.argv[2]), float(sys.argv[3])); confere(B); L = clipes(B)
    for nome, _, ps, _ in L:                        # queda e levantada: nada atravessa o piso
        if nome in ('Cair', 'Levantar'): ps[:] = [(P, (0, 0, max(0, -min(posar(V[::7], N[::7], w[::7], matrizes(B, P))[0][:, 2].min() for (_, V, _, N, _, _), w in zip(c.p, W))))) for P, _ in ps]
    pele(sys.argv[1], 'Guaxinim', c, W, B, L)
