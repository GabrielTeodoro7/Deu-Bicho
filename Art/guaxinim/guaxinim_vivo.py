"""Guaxinim com esqueleto e animacoes.  python3 guaxinim_vivo.py saida.glb qualidade fracao_do_pelo
As pernas saem de cinematica inversa: na velocidade nominal (VEL, em m/s no jogo) o pe apoiado nao desliza."""
import sys
from guaxinim import *
from esqueleto import matrizes, posar, membro
from exportar_fiscal import pele
ESC, FPS = .85, 30                                # escala no jogo
CICLO = {'Andar': (10, 1.50, .60), 'Correr': (8, 3.40, .36), 'Furtivo': (13, .80, .66), 'Rastejar': (30, .65, .5), 'Mancar': (14, 1.25, .64)}   # quadros, m/s, fracao apoiada
AL = 1.35                                          # pernas 35% mais longas que na escultura: passo de gente
def estica(z): return np.where(z < .25, z*AL, z+.25*(AL-1))
CAB = 1.22                                         # cabeca maior que a esculpida, em volta do osso; o que veste a cabeca passa por cresce()
def cresce(V, w=1., z0=.67+.25*(AL-1)): p = np.float32([0, .02, z0]); return (p+(V-p)*(1+(CAB-1)*np.broadcast_to(w, len(V))[:, None])).astype(np.float32)
def esticados(B): return {n: (p, (*a[:2], float(estica(np.float64(a[2])))), (*b[:2], float(estica(np.float64(b[2]))))) for n, (p, a, b) in B.items()}
RABO = [(-.010, .050, .295), (-.064, .110, .285), (-.122, .166, .232), (-.150, .188, .160), (-.143, .172, .105), (-.122, .140, .078)]   # pompom do lado direito dela, da prancha
def ossos_(cab=CAB, RABO=RABO):                    # dom.py pede o esqueleto antigo: ossos_(1, TP)
    B = {'raiz': (None, (0, 0, 0), (0, 0, .1)), 'quadril': ('raiz', (0, .01, .27), (0, .01, .36)), 'coluna': ('quadril', (0, .015, .38), (0, .015, .47)), 'peito': ('coluna', (0, .02, .48), (0, .02, .6)), 'cabeca': ('peito', (0, .02, .67), (0, .02, .85))}
    B['queixo'] = ('cabeca', (0, -.075, .768), (0, -.2, .742))
    for s, n in ((1, 'E'), (-1, 'D')):
        J = lambda x, y, z: (s*x, y, z)
        B['braco'+n] = ('peito', J(.12, .015, .575), J(.212, .008, .42)); B['antebraco'+n] = ('braco'+n, J(.212, .008, .42), J(.24, -.027, .31)); B['mao'+n] = ('antebraco'+n, J(.24, -.027, .31), J(.243, -.035, .25))
        B['coxa'+n] = ('quadril', J(.101, 0, .25), J(.122, -.005, .155)); B['canela'+n] = ('coxa'+n, J(.122, -.005, .155), J(.14, .014, .05)); B['pe'+n] = ('canela'+n, J(.14, .014, .05), J(.142, -.08, .02))
    for i in range(4): B['rabo%d' % (i+1)] = ('rabo%d' % i if i else 'quadril', RABO[i], RABO[i+1])
    for s, n in ((1, 'E'), (-1, 'D')):              # rosto: so no fim, para os 22 primeiros nao mudarem de lugar
        J = lambda x, y, z: (s*x, y, z); o = J(*EYE); B['olho'+n] = ('cabeca', o, J(EYE[0], EYE[1]-.05, EYE[2])); B['palp'+n] = ('cabeca', o, J(EYE[0], EYE[1]-.05, EYE[2])); B['sobr'+n] = ('cabeca', J(.068, -.125, .893), J(.110, -.110, .893)); B['orelha'+n] = ('cabeca', J(.135, .0, .925), J(.155, 0, 1.0)); B['canto'+n] = ('cabeca', J(.075, -.110, .775), J(.085, -.095, .780))
    B['oculos'] = ('cabeca', (0, -.150, .846), (0, -.200, .846)); B['bone'] = ('cabeca', (0, .022, .900), (0, .022, 1.018)); B['fones'] = ('peito', (0, .060, .690), (0, -.120, .650)); B['mochila'] = ('peito', (0, .050, .610), (0, .090, .420))
    for s, n in ((1, 'E'), (-1, 'D')): B['cordao'+n] = ('peito', (s*.036, -.165, .632), (s*.036, -.175, .574)); B['cordao'+n+'2'] = ('cordao'+n, (s*.036, -.175, .574), (s*.036, -.180, .505))
    f = lambda p: (p[0], .02+(p[1]-.02)*cab, .67+(p[2]-.67)*cab); g = lambda p: (p[0]*cab, *f(p)[1:])
    return {n: (p, g(a), g(b)) if p == 'cabeca' else (p, a, b) for n, (p, a, b) in B.items()}
def rosto_(P, B, J, orelha, lat=None):             # pesos do rosto pela posicao: pele, sobrancelha e fio no mesmo lugar andam juntos. lat: 1 na divisa da mandibula
    ix = {n: i for i, n in enumerate(B)}; W = np.zeros((len(P), len(B)), np.float32); q = mir(P); x, y, z = q.T; c, _, zc = J['boca']; frente = y < .02
    s0 = np.array(J['sob']); d = np.abs(z-np.interp(x, s0[:, 0], s0[:, 1])); sob = sm(.030, .010, d)*sm(.004, .022, x)*sm(.155, .125, x)*frente*sm(1.0, 1.5, np.hypot((x-EYE[0])/J['ab'][0], (z-EYE[2]-J['cz'])/J['ab'][1])+1.0*(z < EYE[2]))
    can = np.exp(-(((x-c)/.046)**2+((z-zc)/.034)**2+((y-J['yc'])/.050)**2)**1.2)*.96; ore = sm(.010, .045, orelha.v(P))*sm(.016, .004, orelha(P)); qx = 0 if lat is None else sm(.93, .48, lat)*(1-can)
    r = 1-sm(.62, .70, z); W[:, ix['peito']] = r; W[:, ix['queixo']] = qx; dn = x*0+1
    for s, n in ((1, 'E'), (-1, 'D')):
        l = P[:, 0]*s > 0
        for k, w in (('sobr', sob), ('canto', can), ('orelha', ore)): W[l, ix[k+n]] = w[l]
    t = W.sum(1, keepdims=True); W = np.where(t > 1, W/np.maximum(t, 1), W); W[:, ix['cabeca']] = np.clip(1-W.sum(1), 0, 1); return W/W.sum(1, keepdims=True)
RIG = {n: 'cabeca' for n in ('Olho', 'Nariz', 'Dentes', 'Bone', 'Fivela', 'Bigodes')}; RIG.update({n: 'peito' for n in ('Mochila', 'FivelaMochila', 'SacoMochila', 'SacoMochila2')})
def pesos_(nome, P, B):
    nm = list(B); ix = {n: i for i, n in enumerate(nm)}; W = np.zeros((len(P), len(nm)), np.float32); lado = lambda s: P[:, 0]*s
    boca = P[:, 2]-(.757-(P[:, 0]/.047)**2*.013)      # abaixo da linha da boca e na frente: mandibula
    if nome == 'Dentes': k = (boca < 0)*1.; W[:, ix['queixo']] = k; W[:, ix['cabeca']] = 1-k; return W
    if nome in RIG: W[:, ix[RIG[nome]]] = 1; return W
    if nome == 'Cabeca': k = sm(.62, .7, P[:, 2]); j = sm(.004, -.004, boca)*sm(-.085, -.13, P[:, 1])*sm(.066, .05, np.abs(P[:, 0]))*(P[:, 2] > .7); W[:, ix['cabeca']] = k*(1-j); W[:, ix['queixo']] = k*j; W[:, ix['peito']] = 1-k; return W
    if nome == 'Rabo':
        s, _ = rabo_s(P); u = s*4-.5; i = np.clip(np.floor(u), 0, 2).astype(int); k = np.clip(u-i, 0, 1); k = k*k*(3-2*k); r = np.arange(len(P)); W[r, ix['rabo1']+i] = 1-k; W[r, ix['rabo1']+i+1] = k; b = sm(.12, .0, s)[:, None]; W *= 1-b; W[:, ix['quadril']] += b[:, 0]; return W
    if nome == 'Garra':
        for s, n in ((1, 'E'), (-1, 'D')): W[lado(s) > 0, ix['pe'+n]] = 1
        return W
    usa = {'Maos': ('antebraco', 'mao'), 'Corpo': ('quadril', 'coluna', 'coxa', 'canela', 'pe', 'antebraco', 'braco', 'mao')}.get(nome, ('quadril', 'coluna', 'peito', 'braco', 'antebraco', 'coxa'))   # resto: moletom e o que esta preso nele
    q = mir(P); bracal = sm(.135, .19, q[:, 0]) if nome != 'Maos' else np.ones(len(P)); bracal = np.where((P[:, 2] < .27) | (nome not in ('Maos', 'Corpo') and P[:, 2] < .36), 0 if nome != 'Maos' else 1, bracal)
    if nome == 'Corpo': bracal = (np.minimum(cone(q, (.15, .01, .55), (.212, .008, .42), .05, .042), cone(q, (.212, .008, .42), (.236, -.022, .325), .043, .029)) < .014)*1.   # o quadril passa a 3 cm do punho
    if nome == 'Tronco': bracal = 0*bracal
    elif nome not in ('Maos', 'Corpo'):                 # manga: distancia ao eixo do braco contra o tronco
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
def perna(P, B, n, alvo, bico): membro(P, B, 'quadril', ('coxa'+n, 'canela'+n, 'pe'+n), alvo, bico)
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
def mancar(B, f):                                   # ferido: a perna direita nao aguenta, a mao segura as costelas
    n = CICLO['Mancar'][0]; P, _ = marcha(B, 'Mancar', f); w = 2*np.pi*f/n; dor = .5+.5*np.cos(w-np.pi*1.25); q = P['quadril']; P['quadril'] = (q[0]@rot('y', 9*dor)@rot('x', 7), (q[1][0]-.02*dor, q[1][1], q[1][2]-.035*dor)); P['coluna'] = gira(9, -7*dor); P['peito'] = gira(8, 6*dor, 10); P['cabeca'] = gira(-14+10*dor, -9*dor, 0)
    P['bracoD'] = (rot('x', -34)@rot('y', 4)@rot('z', 38), O); P['antebracoD'] = (rot('x', -86)@rot('z', 40), O); return P, O
def cocar(B, f, n=75):                              # tique de guaxinim: esfrega as patas, fareja, olha por cima do ombro
    P, _ = parado(B, f % 90, 90); k = np.interp(f, [0, 10, 44, 54, n], [0, 1, 1, 0, 0]); g = np.interp(f, [0, 46, 54, 66, n], [0, 0, 1, 1, 0]); r = np.sin(f*1.5)
    for lado, s in (('E', 1), ('D', -1)): P['braco'+lado] = (P['braco'+lado][0]@rot('x', -34*k)@rot('z', -26*s*k), O); P['antebraco'+lado] = (rot('x', -20-66*k+9*r*s*k)@rot('z', -28*s*k), O)
    c = P['cabeca'][0]; P['cabeca'] = (c@rot('z', 62*g)@rot('x', (12+4*np.sin(f*2.1))*k-6*g), O); P['peito'] = (P['peito'][0]@rot('z', 20*g)@rot('x', 6*k), O); return P, O
def tremer(B, f, n=48):                             # medo: encolhido, patas na boca, olha para os lados aos trancos
    P, _ = parado(B, 0, 60, True); w = 2*np.pi*f/n; t = np.sin(f*np.pi*.75); o = np.interp(f, [0, 10, 13, 24, 27, 38, 41, n], [0, 0, 40, 40, -38, -38, 0, 0]); q = P['quadril']; P['quadril'] = (q[0], (.004*t, q[1][1], -.075)); P['cabeca'] = (rot('z', o)@rot('x', -14+1.5*t), O); P['peito'] = gira(12+1.2*t, 0, o*.25)
    for lado, s in (('E', 1), ('D', -1)): perna(P, B, lado, (.02+.02*s, .05*AL), 0); P['braco'+lado] = (rot('x', -58+1.5*t)@rot('z', -30*s), O); P['antebraco'+lado] = (rot('x', -84+2*t)@rot('z', -20*s), O)
    for i in range(4): P['rabo%d' % (i+1)] = gira(z=-16, x=8)                                          # rabo colado no corpo
    return P, O
def ofegar(B, f, n=24):                             # sem folego: maos nos joelhos, o tronco inteiro respira
    P, _ = parado(B, 0, 60, True); r = np.sin(2*np.pi*f/n); q = P['quadril']; P['quadril'] = (q[0]@rot('x', 6), (0, .05, -.06)); P['coluna'] = gira(16+4*r); P['peito'] = gira(15-6*r); P['cabeca'] = gira(-34+7*r)
    for lado, s in (('E', 1), ('D', -1)): perna(P, B, lado, (.01+.03*s, .05*AL), 0); P['braco'+lado] = (rot('x', -62-3*r)@rot('y', 6*s), O); P['antebraco'+lado] = X_(-12)
    return P, O
def segurar(B, f): P, _ = parado(B, 0, 90); [P.update({'braco'+l: (rot('x', -52)@rot('z', -14*s), O), 'antebraco'+l: (rot('x', -44)@rot('z', -10*s), O), 'mao'+l: X_(-20)}) for l, s in (('E', 1), ('D', -1))]; return P, O   # so os bracos sao usados, por cima do andar
def prateleira(B, f, n=22):                         # estica na ponta dos pes, puxa da prateleira e joga na mochila
    P0, _ = parado(B, 0, 90); P1 = dict(P0); P1['quadril'] = (rot('x', 6)@rot('z', 12), (0, -.03, .035)); P1['coluna'] = gira(8); P1['peito'] = gira(4, 0, 16); P1['cabeca'] = gira(-20); P1['bracoD'] = (rot('x', -128)@rot('y', 6), O); P1['antebracoD'] = X_(-6); P1['maoD'] = X_(18); P1['bracoE'] = (rot('x', -70)@rot('y', -10), O); P1['antebracoE'] = X_(-30); [perna(P1, B, l, (.03, .05*AL+.05), 34) for l in 'ED']
    P2 = dict(P0); P2['bracoD'] = (rot('x', -150)@rot('y', 16), O); P2['antebracoD'] = X_(-100); P2['peito'] = gira(-4, 0, -14); P2['cabeca'] = gira(0, 0, -26); e = lambda x: x*x*(3-2*x); k = np.interp(f, [0, 6, 9, 15, n], [0, 1, 1, 2, 3])
    return (junta(P0, P1, e(k)) if k <= 1 else junta(P1, P2, e(k-1)) if k <= 2 else junta(P2, P0, e(k-2))), O
def puxado(B, f, n=24):                             # pendurado pelo tornozelo direito: a outra perna esperneia, as patas arranham o chao
    w = 2*np.pi*f/n; P = dict(quadril=(rot('z', 9*np.sin(w)), O), coluna=gira(-9+4*np.sin(w), 0, 9*np.sin(w)), peito=gira(-12, 0, 13*np.sin(w-.5)), cabeca=gira(-26+7*np.sin(2*w), 0, 20*np.sin(w-1))); P['coxaD'] = (rot('y', 6), O); P['canelaD'] = X_(0); P['peD'] = X_(38)
    q = np.sin(2*w); P['coxaE'] = (rot('x', -34-34*q)@rot('y', -14), O); P['canelaE'] = X_(62+34*np.cos(2*w)); P['peE'] = X_(20)
    for lado, g in (('E', 1), ('D', -1)): c = np.sin(w+(np.pi if g < 0 else 0)); P['braco'+lado] = (rot('x', -132-30*c)@rot('y', -20*g), O); P['antebraco'+lado] = X_(-34+26*c); P['mao'+lado] = X_(24)
    for i in range(4): P['rabo%d' % (i+1)] = gira(x=-10, z=14*np.sin(w-i*.8))
    return P, O
def titulo(B, f, n, quem):                           # tela de titulo: quatro no escuro, espiando o Fiscal por cima do ombro (+X)
    w = 2*np.pi*f/n; r = np.sin(2*w); t = np.sin(f*np.pi*2/3)*.6; P, _ = parado(B, 0, 90); s = np.sin(w); q = P['quadril']
    def braco(l, a, b, m=O, ab=O): P['braco'+l] = (rot('z', a[2])@rot('y', a[1])@rot('x', a[0]), O); P['antebraco'+l] = (rot('z', b[2])@rot('y', b[1])@rot('x', b[0]), O); P['mao'+l] = (rot('z', m[2])@rot('y', m[1])@rot('x', m[0]), O)
    if quem == 0:                                  # o da lanterna: passo a frente, encolhe quando algo la atras se mexe
        k = np.exp(-((f/n-.62)*14)**2); P['quadril'] = (rot('x', 6), (.006*s, 0, -.03-.02*k)); P['coluna'] = gira(5+r, 0, 5); P['peito'] = gira(3-1.4*r, 0, 9+2*s); P['cabeca'] = gira(-2+3*k, 5+2*s, 14+7*s+10*k)
        braco('D', (-30+1.5*r, 8, 10), (-52, 0, 20+3*s)); braco('E', (-14+r, -24, 0), (-62+2*r, 0, -34))
    elif quem == 1:                                # abracado nas latas, treme sem parar
        P['quadril'] = (rot('x', 8), (.0035*t, .02, -.07)); P['coluna'] = gira(8+1.2*r); P['peito'] = gira(6-1.2*r, 0, 4+.8*t); P['cabeca'] = gira(-10+1.6*t, 5+1.1*t, 10+6*s)
        for l, g in (('E', 1), ('D', -1)): braco(l, (-34+.9*t, -6*g, -24*g), (-66+t, 0, -38*g))
    elif quem == 2:                                # parou de mastigar: so os olhos e a cabeca acompanham
        P['quadril'] = (rot('x', 5), (0, .01, -.04)); P['coluna'] = gira(6+r); P['peito'] = gira(2-1.3*r, 0, 6); P['cabeca'] = gira(-4+1.2*r, -4, 18+9*np.sin(w-.6)); P['queixo'] = X_(6)
        braco('D', (-36, 6, 20), (-72+r, 0, 34)); braco('E', (-22, -6, -14), (-86+r, 0, -40))
    else:                                          # dedo na boca: psiu
        k = np.exp(-((f/n-.35)*12)**2); P['quadril'] = (rot('x', 10), (.0025*t, .02, -.10)); P['coluna'] = gira(10+r); P['peito'] = gira(8-1.2*r, 0, 6); P['cabeca'] = gira(-16+.8*t, -5, 10+8*s-30*k)
        braco('E', (-124+1.2*r, -24, -36), (-12+r, -7, 36)); braco('D', (-30, 8, 26), (-88+t, 0, 40))
    perna(P, B, 'E', (.03, .05*AL), 0); perna(P, B, 'D', (-.05 if quem == 0 else .02, .05*AL), 0)
    for i in range(4): P['rabo%d' % (i+1)] = gira(z=(5 if quem == 1 else 11)*np.sin(w-i*.8)-(14 if quem in (1, 3) else 0), x=2*r)
    return P, O
TITULO = (120, 90, 150, 132)
def clipes_titulo(B): return [('Titulo%d' % k, FPS, [titulo(B, f % n, n, k) for f in range(n+1)], 'LINEAR') for k, n in enumerate(TITULO)]
def clipes(B): return [(n, f, cauda_livre(B, ps), m) for n, f, ps, m in clipes_(B)]
def clipes_(B):
    laco = lambda g, n: [g(k % n) for k in range(n+1)]; o = [('Parado', FPS, laco(lambda f: parado(B, f, 90), 90), 'LINEAR'), ('FurtivoParado', FPS, laco(lambda f: parado(B, f, 60, True), 60), 'LINEAR')]
    o += [(k, FPS, laco(lambda f, k=k: marcha(B, k, f), CICLO[k][0]), 'LINEAR') for k in ('Andar', 'Correr', 'Furtivo')]+[('Mancar', FPS, laco(lambda f: mancar(B, f), 14), 'LINEAR'), ('Tremer', FPS, laco(lambda f: tremer(B, f), 48), 'LINEAR'), ('Ofegar', FPS, laco(lambda f: ofegar(B, f), 24), 'LINEAR'), ('Puxado', FPS, laco(lambda f: puxado(B, f), 24), 'LINEAR'), ('Segurar', FPS, [segurar(B, 0)]*2, 'LINEAR'), ('Ar', FPS, laco(lambda f: no_ar(B, f), 30), 'LINEAR'), ('Caido', FPS, laco(lambda f: chao_(B, f, 60, False), 60), 'LINEAR'), ('Rastejar', FPS, laco(lambda f: chao_(B, f, 30, True), 30), 'LINEAR')]
    return o+[(k, FPS, [g(B, f) for f in range(n+1)], 'LINEAR') for k, g, n in (('Cocar', cocar, 75), ('PegarPrateleira', prateleira, 22), ('Cair', cair, 24), ('Levantar', levantar, 30), ('Pegar', pegar, 16), ('Apanhar', apanhar, 16))]+clipes_titulo(B)
def cauda_pontos(B, ps, F=1):                      # secoes da cauda (z, raio) e folga contra as pernas, em metros
    nm = list(B); K = [(i, k) for i in range(4) for k in (0, .5)]+[(3, 1)]; X = [np.r_[np.float64(B['rabo%d' % (i+1)][1])*(1-k)+np.float64(B['rabo%d' % (i+1)][2])*k, 1] for i, k in K]; r = np.interp(np.linspace(0, 1, 9), np.linspace(0, 1, 6), [.040, .076, .101, .105, .088, .038])*1.05*F
    M = ps if isinstance(ps, np.ndarray) else np.stack([matrizes(B, p, z) for p, z in ps]); T = np.stack([(M[:, nm.index('rabo%d' % (i+1))]@x)[:, :3] for (i, _), x in zip(K, X)], 1); pe = np.full(len(M), 9.)
    for l in 'ED':
        for o, rp in (('coxa', .060), ('canela', .045)):
            m = M[:, nm.index(o+l)]; a, b = ((m@np.r_[B[o+l][q], 1])[:, :3] for q in (1, 2)); e = b-a; t = np.clip(np.einsum('kvi,ki->kv', T[:, 4:]-a[:, None], e)/(e*e).sum(1)[:, None], 0, 1); pe = np.minimum(pe, (np.sqrt(((T[:, 4:]-a[:, None]-t[..., None]*e[:, None])**2).sum(-1))-rp-r[4:]*.8).min(1))
    return (T[..., 2]-r*np.sqrt(np.clip(1-0*r, 0, 1))*.95).min(1), pe
def cauda_livre(B, ps, pernas=True):               # desvia a cauda, com folga no tempo, nos quadros em que ela entraria no chao ou numa perna
    from scipy.ndimage import gaussian_filter1d
    def gira_(a): return [({**p, 'rabo1': (rot('z', z)@rot('x', x)@p.get('rabo1', (np.eye(3), O))[0], p.get('rabo1', (0, O))[1])}, q) for (p, q), (x, z) in zip(ps, a)]
    def custo(a): z, l = cauda_pontos(B, gira_(a)); return np.maximum(-.004-z, 0)*3+(np.maximum(.004-l, 0) if pernas else 0)
    n = len(ps); base = custo(np.zeros((n, 2)))
    if base.max() < .006: return ps
    G_ = np.array([(x, z) for x in range(-60, 61, 15) for z in range(-75, 76, 15)], float); K = np.stack([custo(np.tile(g, (n, 1))) for g in G_], 1)+3e-5*np.abs(G_).sum(1)
    ciclo = np.abs(matrizes(B, *ps[0])-matrizes(B, *ps[-1])).max() < 1e-6; muda = 2.2e-3*np.abs(G_[:, None]-G_[None]).sum(-1)/15; F = K[0]; tr = []       # caminho mais barato e continuo entre os desvios
    for f in range(1, n): q = F[:, None]+muda; tr.append(q.argmin(0)); F = q.min(0)+K[f]
    i = int(F.argmin()); c = [i]
    for t in tr[::-1]: i = int(t[i]); c.append(i)
    a = G_[c[::-1]]; md = 'wrap' if ciclo else 'nearest'; a = np.r_[gaussian_filter1d(a[:-1], 2.5, 0, mode=md), a[:1]] if ciclo else gaussian_filter1d(a, 2.5, 0, mode=md); a = a if not ciclo else np.r_[a[:-1], a[:1]]; o = gira_(a); return o if custo(a).max() < base.max() else ps
def cauda_mede(B, L):
    z0, p0 = cauda_pontos(B, [(parado(B, 0, 90)[0], O)]); o = [(n, *cauda_pontos(B, ps)) for n, ps in L]; c = min(o, key=lambda q: q[1].min()); p = min(o, key=lambda q: q[2].min())
    return [('no chao: pior %.1f cm em %s q%d (parado %.1f)' % (-100*c[1].min(), c[0], c[1].argmin(), -100*z0[0]),), ('nas pernas: pior %.1f cm em %s q%d (parado %.1f)' % (-100*p[2].min(), p[0], p[2].argmin(), -100*p0[0]),), ('Cair: %.1f cm no chao' % (-100*dict((n, z) for n, z, _ in o)['Cair'].min()),)]
def confere(B):
    """o pe apoiado anda para tras na velocidade do corpo e nao afunda"""
    nm = list(B)
    for k in ('Andar', 'Correr', 'Furtivo'):
        n, v, ap = CICLO[k]; ys = [(matrizes(B, marcha(B, k, f)[0])[nm.index('peE')]@np.r_[B['peE'][1], 1])[1:3] for f in np.arange(.1*n*ap, .8*n*ap, .1)]; m = np.diff([y for y, _ in ys])*10*FPS*ESC; print(k, 'pe apoiado %.2f..%.2f m/s, corpo %.2f' % (m.min(), m.max(), v)); assert np.abs(m-v).max() < .2*v
if __name__ == '__main__':
    import bichos; MATS['pelo'] = (.65, .04, 0, 0, 0); c, W, B = bichos.cria('Bandit', float(sys.argv[2]), float(sys.argv[3])); confere(B); L = clipes(B)
    for nome, _, ps, _ in L:                        # queda e levantada: nada atravessa o piso
        if nome in ('Cair', 'Levantar'): ps[:] = [(P, (0, 0, max(0, -min(posar(V[::7], N[::7], w[::7], matrizes(B, P))[0][:, 2].min() for (_, V, _, N, _, _), w in zip(c.p, W))))) for P, _ in ps]
    pele(sys.argv[1], 'Guaxinim', c, W, B, L)
