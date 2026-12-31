"""Gestos do filme V3 para a Cinematica V4 (Art/cinema/v4.json).
python3 gestos_v3.py Guaxinim.glb saida.glb        acrescenta os clipes (malha, pele e clipes antigos ficam byte a byte)
python3 gestos_v3.py confere                       braco curto, sola e contato do par, em cm
As molas dao antecipacao, peso e atraso; depois delas o contato e resolvido quadro a quadro (mesa, caixa, carrinho, a mao do outro). Medidas do filme em metros do mundo, na escala de cada um.
Orelha, sobrancelha e palpebra sao do UMartAnim (mola da orelha e expressao do plano): aqui so corpo, queixo e cauda. Rode depois de menu_clipes.py."""
import sys
_a, sys.argv = sys.argv, sys.argv[:1]
import atuacao as AT
sys.argv = _a
from atuacao import *
QUEM = ('Bandit', 'Chonky', 'Sneaky', 'Sparky'); ESCALA = [np.float64(k)*.85 for k in ((1.05, 1.02, 1.05), (1.16, 1.18, .97), (.97, .97, 1.06), (.90, .90, .87))]; CAB = (1.10, 1.20, 1., 1.28)      # AMartRaccoon::Tailor e cabeca.py
H0 = A(0, .02, .7575); SENTA_ = -.205
def mundo(h, pos, face, p): f = np.radians(face); F, L = A(np.cos(f), np.sin(f)), A(np.sin(f), -np.cos(f)); p = np.float64(p)*ESCALA[h]; return np.r_[np.float64(pos)[:2]-p[1]*F+p[0]*L, p[2]]
def corpo_(h, pos, face, w): f = np.radians(face); F, L = A(np.cos(f), np.sin(f)), A(np.sin(f), -np.cos(f)); d = np.float64(w[:2])-np.float64(pos)[:2]; return np.array([d@L, -d@F, w[2]])/ESCALA[h]
def curva(*ch):                                      # valor (ou vetor) no quadro f, entre chaves, com u*u*(3-2u)
    t = [k for k, _ in ch]; V = np.array([np.atleast_1d(np.float64(v)) for _, v in ch])
    def g(f): i = int(np.clip(np.searchsorted(t, f, 'right')-1, 0, len(t)-2)); u = float(np.clip((f-t[i])/(t[i+1]-t[i]), 0, 1)); u = u*u*(3-2*u); v = V[i]*(1-u)+V[i+1]*u; return float(v[0]) if len(v) == 1 else v
    return g
def pernas(p, E, D):                                 # E, D = (y, altura, bico, abre em graus)
    for l, (y, z, g, a) in (('E', E), ('D', D)):
        s = 1 if l == 'E' else -1; membro(p, B, 'quadril', ('coxa'+l, 'canela'+l, 'pe'+l), (y, PZ+z+max(0, .1*np.sin(np.radians(g)))), g); p['coxa'+l] = (rot('z', s*a)@p['coxa'+l][0], O)
def gruda(p, l, alvo, mao, k=1., polo=None, ombro=O):
    if k <= .001: return
    q = braco(dict(p), l, alvo, polo, mao, ombro)
    for n in ('braco'+l, 'antebraco'+l, 'mao'+l): r = GV.junta({n: p[n]}, {n: q[n]}, min(1., k)); p[n] = r[n]
def anima(ch, n, laco=False, pe=None, toque=(), calma=1.):
    """ch: poses-chave; pe(f) -> (E, D); toque: funcoes (f, p) que prendem as maos depois das molas"""
    ps = arrasta(molas(ch, n, laco, calma), .8, laco); pe = pe or (lambda f: ((.004, 0, 0, 0), (.03, 0, 0, 0)))
    for f in range(n if laco else n+1): pernas(ps[f], *pe(f)); [t(f, ps[f]) for t in toque]
    if laco: ps[-1] = ps[0]
    return sai(ps)
chapada = lambda s, dentro=.2: ((-s*dentro, -1, -.12), (0, .1, -1))       # mao aberta sobre um tampo
# ---------------------------------------------------------------- 1 na mesa (tampo a 46 cm): um jeito para cada um
def na_mesa(h):
    z = .46/ESCALA[h][2]+.030; n = 120; w = lambda f, k=1, a=0: np.sin(2*np.pi*k*f/n+a)
    if h == 0:                                       # o chefe: bracos abertos no tampo, o peso troca de lado, um tapinha
        k = lambda s, c, x=9: pose((13, 0, 2*s), (.020*s, -.035, -.045), (9, -2*s), (5, 0, 3*s), (x, 2*s, c), 0, None, None, (-6, 0, 9*s)); t = curva((0, 0), (76, 0), (81, .035), (85, 0), (89, .022), (92, 0), (120, 0))
        return anima([(0, k(1, 6)), (34, k(1, 14, 5)), (60, k(-1, -8)), (92, k(-1, -14, 13))], n, True, lambda f: ((-.02, 0, 0, 5), (.07, 0, 0, 7)), [lambda f, p: gruda(p, 'E', (.185, -.375, z), chapada(1)), lambda f, p: gruda(p, 'D', (-.185, -.375, z+t(f)), chapada(-1))])
    if h == 1:                                       # fome: as duas maos na barriga, que ronca
        k = lambda s, c, x, y=0: pose((3, 0, 2*s), (.018*s, .0, -.035-y), (6, 3*s), (9+y*150, 0, 2*s), (x, 6*s, c), 0, None, None, (0, 0, 8*s)); r = lambda f: .010*np.exp(-((f-70)/5)**2)*np.sin(f*2.4)
        return anima([(0, k(1, -4, 14)), (45, k(-1, 6, 10)), (68, k(-1, 2, 20, .02)), (84, k(1, -2, 16))], n, True, lambda f: ((-.02, 0, 0, 9), (.02, 0, 0, 9)), [lambda f, p, l=l, s=s: gruda(p, l, (s*.055, -.275+.004*w(f, 3)+r(f), .585+.025*(s > 0)), ((-s, -.35, -.25), (0, 1, -.1)), 1, (s, .1, -.6), (-s*.030, -.050, 0)) for l, s in (('E', 1), ('D', -1))], .8)
    if h == 2:                                       # debrucada nos antebracos, entediada; os dedos da direita batucam
        k = lambda s, c, x, y: pose((16, 0, -2*s), (.016*s, -.03, -.065), (13, 3*s), (9, 0, -3*s), (x, y, c), 0, None, None, (-10, 0, 14*s)); d = lambda f: .012*max(0, np.sin(f*1.05))*(40 < f % 120 < 64)
        return anima([(0, k(1, -8, -8, 6)), (38, k(1, 4, -4, 8)), (70, k(-1, 14, -9, -5)), (100, k(-1, 0, -2, -3))], n, True, lambda f: ((-.05, 0, 0, 0), (.10, .012, 26, 0)), [lambda f, p: gruda(p, 'E', (.085, -.335, z), ((-1, -.35, -.05), (0, .1, -1)), 1, (.9, .1, -.4)), lambda f, p: gruda(p, 'D', (-.115, -.365, z+d(f)), ((.35, -1, -.10-8*d(f)), (0, .1, -1)), 1, (-.9, .1, -.4))])
    k = lambda s, c, x, u=0: pose((6, 0, 0), (.008*s, -.02, -.012+u), (7,), (4, 0, 2*s), (x, 3*s, c), 0, None, None, (10, 0, -12)); t = lambda f: .0016*np.sin(f*2*np.pi/6)       # o menor: pendurado na borda, so os olhos por cima
    return anima([(0, k(1, 10, -2)), (24, k(1, 14, -6, .014)), (52, k(-1, -20, 0)), (74, k(-1, -14, 2, -.01)), (96, k(1, 6, -4, .010))], n, True, lambda f: ((-.01, .012, 14, 0), (.02, .012, 14, 0)), [lambda f, p, l=l, s=s: gruda(p, l, (s*.105, -.318+t(f), z-.012), ((-s*.15, -1, -.55), (0, .5, -1)), 1, (s, .1, -.6)) for l, s in (('E', 1), ('D', -1))], 1.2)
# ---------------------------------------------------------------- 2 bracos cruzados: antebraco sobre antebraco, uma mao escondida embaixo do outro braco
def cruza(p, y=0., z=0., k=1., x=0.):                # o ombro avanca, como em gente: sem isso o braco curto nao alcanca o outro lado
    gruda(p, 'D', (-.030-x, -.215+y, .598+z), ((1, .10, -.10), (0, 1, 0)), k, (-1, -.05, -.75), (.034, -.052, -.004)); gruda(p, 'E', (.024+x, -.262+y, .622+z), ((-1, .22, .16), (0, 1, .1)), k, (1, -.05, -.75), (-.034, -.052, .004))
def bracos_fechados(h):
    n = 120; b = h == 1; dy, dz = (-.060, .030) if b else (0, 0); r = lambda f: .006*np.sin(4*np.pi*f/n)
    k = lambda s, c, x, u=0: pose((-3, 2*s, 0), (.014*s, .012, -.016), (-2-u*.4, -1.5*s), (-4-u, 0, 2*s), (x, 6*s, c), 0, None, None, (0, 0, 10*s))
    return anima([(0, k(1, -6, 2)), (30, k(1, 8, -2, 3)), (62, k(-1, 14, 3)), (92, k(-1, 2, 0, 3))], n, True, lambda f: ((.0, 0, 0, 3), (.045, 0, -14*max(0, np.sin(f*2*np.pi/15))*(66 < f < 111), 6)), [lambda f, p: cruza(p, dy, dz+r(f), 1, .012 if b else 0)])
# ---------------------------------------------------------------- 3 e 4 o carrinho: grade de tras a 33 cm do corpo, borda a 53 cm do fundo do cesto
VC = 2.478                                           # m/s no plano 8.2
def empurrar_carrinho():                             # a barra fica acima dos olhos dele: empurra pela grade, com o corpo todo
    c, v = 6, 11; n = c*v; ap = .42; L = VC/ESCALA[0][1]*v/FPS*ap/2; ps = []; ce = curva((0, (0, 0)), (14, (8, -4)), (30, (-4, 3)), (44, (6, -8)), (66, (0, 0)))
    for f in range(n):
        t = f/v; w = 2*np.pi*t; C, S = np.cos(w), np.sin(w); z, x = ce(f); p = pose((13, 3*S, -7*C), (.010*S, -.03, -.075+.020*np.cos(2*w-2.6)), (4, 0, 4*C), (2+2*np.cos(2*w), 0, 9*C), (-13-2*np.cos(2*w-.6)+x, -2.5*S, -6*C+z), 3, None, None)
        for i in range(4): p['rabo%d' % (i+1)] = (R3(-12+5*np.cos(2*w-i*.7), 0, 14*np.sin(w-i*.8)), O)
        pe = []
        for q in (t % 1, (t+.5) % 1):
            if q < ap: k = q/ap; b = np.interp(k, [0, .16, .5, 1], [-12, 0, 0, 40]); pe.append((L*(2*k-1)-.12*(1-np.cos(np.radians(max(b, 0))))+.150, max(0, -.03*np.sin(np.radians(b))), b, 0))
            else: k = (q-ap)/(1-ap); e = k*k*(3-2*k); pe.append((L*(1-2*e)+.150, .115*np.sin(np.pi*k)**1.2, np.interp(k, [0, .25, .75, 1], [40, 50, -6, -12]), 0))
        pernas(p, *pe)
        for l, s in (('E', 1), ('D', -1)): gruda(p, l, (s*.150, -.385, .760+.006*S*s), ((-s*.12, -1, .35), (0, -.35, -1)), 1, (s, .25, -.6), (0, -.045, .01))
        ps.append(p)
    ps.append(ps[0]); return sai(ps)
def soltar_carrinho():                               # a rodinha travou: as maos ficam no ar, os pes patinam
    n = 40; e = lambda z, y=-.33: ((.165, y, z), (.9, .2, -.5), ((-.1, -.8, .7), (0, -1, -.2))); d = lambda z, y=-.33: ((-.165, y, z), (-.9, .2, -.5), ((.1, -.8, .7), (0, -1, -.2)))
    return anima([(0, pose((13,), (0, -.03, -.075), (4,), (2,), (-13,), 4, e(.760, -.360), d(.760, -.360), (-12,))), (5, pose((18,), (0, -.06, -.09), (7,), (5,), (-22,), 10, e(.82, -.36), d(.80, -.36), (-18,))), (13, pose((-10, 0, 6), (.01, .06, -.12), (-7,), (-6, 0, 6), (4,), 22, e(.86, -.24), d(.92, -.22), (24,))), (22, pose((-3, 0, -3), (0, .03, -.07), (-3,), (-4,), (-5,), 16, e(.83, -.27), d(.86, -.26), (12,))), (40, pose((0,), (0, .01, -.05), (0,), (-2,), (-7,), 14, e(.82, -.28), d(.84, -.27), (6,)))],
                 n, False, lambda f: ((curva((0, .10), (6, .16), (14, -.17), (24, -.11), (40, -.08))(f), .02*np.exp(-((f-10)/3)**2), curva((0, 20), (8, 34), (15, -16), (24, 0), (40, 0))(f), 3), (curva((0, -.05), (7, -.13), (16, -.06), (24, .07), (40, .07))(f), .03*np.exp(-((f-18)/3)**2), curva((0, 0), (8, -10), (20, 10), (28, 0), (40, 0))(f), 5)), calma=1.25)
BORDA = lambda s, y=-.09: ((s*.285, y, .53/ESCALA[1][2]+.022), (s, .5, -.3), ((s*.15, -1, -.1), (0, 0, -1)))
def no_cesto(f): return (-.225, .036, 0, 15), (-.205, .036, 0, 13)
def no_carrinho():                                   # segura na borda, respira, joga os bracos: a melhor noite da vida dele
    n = 72; T_ = lambda f: .010*np.sin(f*2*np.pi/6)+.006*np.sin(f*2*np.pi/4); g = lambda s, z, x, y=-.10: ((s*x, y, z), (s, .3, -.2), ((s*.25, -.15, 1), (-s*.2, -1, 0)))
    b = pose((-2,), (0, .055, SENTA_+.036), (4,), (4,), (-4, 0, 0), 6, BORDA(1), BORDA(-1), (20, 0, 0)); a = pose((6,), (0, .045, SENTA_+.010), (12,), (10,), (8,), 0, BORDA(1, -.05), BORDA(-1, -.05), (10,)); v = lambda s: pose((-7, 2*s, 0), (.006*s, .055, SENTA_+.060), (-6, 2*s), (-10, 3*s, 4*s), (-20, 4*s, 6*s), 24, g(1, .765+.012*s, .235), g(-1, .765-.012*s, .235), (30, 0, 8*s))
    k = curva((0, 1), (11, 1), (15, 0), (60, 0), (65, 1), (72, 1)); ps = anima([(0, b), (10, a), (17, v(1)), (27, v(-1)), (37, v(1)), (48, v(-1)), (62, a)], n, True, no_cesto, [lambda f, p, l=l, s=s: gruda(p, l, BORDA(s)[0], BORDA(s)[2], k(f), BORDA(s)[1]) for l, s in (('E', 1), ('D', -1))], 1.2)
    for f, (p, _) in enumerate(ps[:-1]): q = p['quadril']; p['quadril'] = (q[0], (q[1][0], q[1][1], q[1][2]+max(0, T_(f)))); pernas(p, *no_cesto(f)); [gruda(p, l, BORDA(s)[0], BORDA(s)[2], k(f), BORDA(s)[1]) for l, s in (('E', 1), ('D', -1))]
    ps[-1] = ps[0]; return ps
def no_carrinho_panico():                            # o carrinho freia e ele nao: vai para a frente, agarra a borda, os olhos ja sabem
    g = lambda s, x, y, z: ((s*x, y, z), (s, .3, -.2), ((s*.3, -.5, 1), (-s*.2, -1, 0))); k = curva((0, 0), (9, 1), (24, 1), (27, 0), (40, 0))
    return anima([(0, pose((-7,), (0, .055, SENTA_+.06), (-6,), (-10,), (-18,), 24, g(1, .235, -.10, .765), g(-1, .235, -.10, .765), (30,))), (5, pose((-16,), (0, .085, SENTA_+.04), (-12,), (-10,), (14,), 16, g(1, .27, -.02, .72), g(-1, .27, -.02, .72), (36,))), (12, pose((14, 0, 8), (0, -.02, SENTA_+.05), (16, 5), (14, 6), (-26, -6), 26, BORDA(1, -.16), BORDA(-1, -.16), (-14, 0, 14))), (24, pose((20, 0, -6), (0, -.07, SENTA_+.10), (18, -5), (16, -6), (-34, 5), 26, BORDA(1, -.18), BORDA(-1, -.18), (-24, 0, -14))), (40, pose((26,), (0, -.12, SENTA_+.17), (16,), (12,), (-36,), 26, g(1, .22, -.26, .72), g(-1, .22, -.26, .72), (-30,)))], 40, False, no_cesto, [lambda f, p, l=l, s=s: gruda(p, l, BORDA(s, -.17)[0], BORDA(s)[2], k(f), BORDA(s)[1]) for l, s in (('E', 1), ('D', -1))], 1.3)
# ---------------------------------------------------------------- 5 o puxao na poca: os dois no mesmo relogio, frente a frente
PC, PB, NP = (48.48, 80.15), (49.13, 80.15), 108
GRIP = curva((0, (.320, .400)), (7, (.305, .385)), (17, (.355, .455)), (21, (.375, .440)), (29, (.375, .330)), (33, (.350, .345)), (48, (.335, .340)), (55, (.325, .335)), (68, (.320, .470)), (76, (.325, .545)), (88, (.315, .525)), (108, (.325, .530)))    # onde as maos se encontram: longe do Chonky, altura
def _no_grip(h, f, p):
    u, z = GRIP(f); pos, face = ((PC, 0.), (PB, 180.))[h == 0]
    for l, s in (('E', 1), ('D', -1)):
        v = s*(1 if h == 1 else -1); w = np.r_[pos[0]*0+PC[0]+u, PC[1]-v*.085, z]; a = corpo_(h, pos, face, w); a[1] += .040/ESCALA[h][1]; gruda(p, l, a, ((-s*.30, -1, .05), (-s*.5, 0, -1) if h == 0 else (-s*.5, 0, 1)), 1, (s, .3, -.7), (-s*.01, -.055, .008))
def puxao_chonky():
    r = lambda x, c, z, y=0., q=0., b=0, cx=0, t=0: pose((q, t, 0), (0, y, z), (x*.5,), (x*.5,), (cx, t, c), b, None, None, (22 if z < -.12 else 4, 0, 6*t)); S = SENTA_
    ch = [(0, r(2, 0, S, cx=-10)), (7, r(-5, 0, S-.004, cx=-4)), (17, r(14, 0, S+.055, -.03, 8, 5, -22)), (21, r(18, 0, S+.040, -.03, 10, 12, -24)), (29, r(18, 0, S, -.03, 6, 18, -32)), (34, r(10, 0, S+.012, -.02, 2, 10, -22)), (43, r(8, 10, S, -.01, 2, 2, -14, 5)), (52, r(22, 0, S-.004, -.04, 8, 2, -10)), (66, r(12, 0, -.10, .03, 12, 4, -18)), (76, r(-4, 0, -.012, .035, -3, 6, 2)), (84, r(5, 24, -.035, .02, 2, 0, 4, -4)), (96, r(0, 34, -.020, .025, -1, 0, 2, 5)), (108, r(3, 30, -.026, .022, 0, 0, 5, 3))]
    e = curva((0, (-.315, 17)), (50, (-.300, 17)), (58, (-.190, 12)), (70, (-.035, 6)), (108, (-.020, 5))); return anima(ch, NP, False, lambda f: ((e(f)[0], 0, curva((0, -38), (46, -34), (56, 0), (108, 0))(f), e(f)[1]), (e(f)[0]+curva((0, .03), (60, .02), (74, .06), (84, .02), (108, .05))(f), .03*np.exp(-((f-80)/3)**2), curva((0, -34), (46, -38), (56, 0), (108, 0))(f), e(f)[1])), [lambda f, p: _no_grip(1, f, p)], 1.05)
def puxao_bandit():
    r = lambda x, c, z, y=0., q=0., b=0, cx=0, t=0: pose((q, t, 0), (0, y, z), (x*.5,), (x*.5,), (cx, t, c), b, None, None, (22 if z < -.12 else -6, 0, 8*t)); S = SENTA_
    ch = [(0, r(26, 0, -.075, .02, 14, cx=-14)), (7, r(34, 0, -.12, -.02, 18, cx=-16)), (17, r(4, 0, -.090, .070, -8, 8, 6)), (20, r(0, 0, -.095, .085, -12, 14, 8)), (24, r(18, 0, -.05, .045, -16, 24, -18, 8)), (30, r(18, 0, S-.006, -.005, 0, 22, -24)), (34, r(10, 0, S+.020, -.005, -3, 14, -20)), (39, r(14, 0, S, -.010, 0, 6, -14)), (47, r(13, -12, S, -.010, 0, 2, -8, -6)), (54, r(24, 0, S-.004, .050, 8, 2, -6)), (66, r(12, 0, -.10, .045, 12, 6, -12)), (76, r(-5, 0, -.010, .035, -4, 6, 4)), (84, r(6, -8, -.035, .02, 3, 2, 8, 4)), (94, r(1, -30, -.020, .025, 0, 0, 12, -5)), (108, r(4, -24, -.026, .022, 1, 0, 14, -3))]
    e = curva((0, (.04, 0, 0)), (17, (-.10, 0, -8)), (20, (-.13, .01, -18)), (24, (-.27, .10, -40)), (30, (-.285, .03, -44)), (34, (-.280, 0, -34)), (50, (-.270, 0, -20)), (58, (-.17, 0, 0)), (72, (-.03, 0, 0)), (108, (-.02, 0, 0))); d = curva((0, (.14, 0, 12)), (17, (-.02, 0, 0)), (20, (-.10, 0, -14)), (24, (-.21, .13, -46)), (30, (-.265, .05, -48)), (34, (-.265, 0, -38)), (50, (-.255, 0, -26)), (59, (-.15, 0, 0)), (74, (.03, 0, 0)), (80, (.05, .03, 10)), (86, (.06, 0, 0)), (108, (.05, 0, 0)))
    return anima(ch, NP, False, lambda f: ((*e(f), 3), (*d(f), 3)), [lambda f, p: _no_grip(0, f, p)], 1.15)
# ---------------------------------------------------------------- 6 a calculadora
APA = lambda y=-.330, z=.625, x=.045: ((x, y, z), (.9, .2, -.7), ((-.75, -.60, .10), (-.15, .10, 1)))
def calculadora_na_mao():                            # indicador batendo tecla, cada vez mais rapido; no fim, uma pausa que nao promete nada
    n = 90; bate = (4, 11, 17, 24, 29, 33, 37, 41, 44, 47, 50, 53, 56, 59, 62, 74); b = lambda f: max(np.exp(-((f-k)/1.5)**2) for k in bate); k = lambda x, c=0, t=0, z=0: pose((5,), (0, 0, -.025+z), (7,), (7, 0, 0), (x, t, c), 0, None, None, (0, 0, 8 if t > 0 else -8)); tx = lambda f: .012*np.sin(f*1.9)
    return anima([(0, k(8)), (22, k(10, 2, 4)), (45, k(13, 0, 5, -.008)), (64, k(12, -2, 3, -.008)), (70, k(12, 4, -8)), (80, k(14, 2, -6))], n, True, None, [lambda f, p: gruda(p, 'E', *APA()[::2], 1, APA()[1]), lambda f, p: gruda(p, 'D', (-.080+tx(f), -.325, .700-.024*b(f)), ((.80, -.45, -.62-.35*b(f)), (.2, .3, -1)), 1, (-1, .2, -.25))], 1.1)
def calculadora_vira():                              # sacode perto da orelha, escuta, olha de novo e mostra a tela para os outros
    n = 90; k = lambda x, c, t, z=0, p=6, r=0: pose((4,), (0, 0, -.02+z), (5,), (p, t*.4, c*.3), (x, t, c), 0, None, None, (r, 0, -10)); ch = [(0, k(10, 0, 3)), (9, k(8, 4, -6)), (16, k(0, 6, 16)), (31, k(2, 8, 18)), (38, k(9, 0, 0)), (50, k(12, 0, 2, -.01, 9)), (58, k(4, 0, 0, .006, 0)), (68, k(8, -4, -5, -.02, 4, 10)), (90, k(7, -2, -7, -.035, 8, 14))]
    o = curva((0, (.045, -.330, .625)), (9, (.075, -.250, .69)), (17, (.205, -.115, .905)), (31, (.205, -.115, .905)), (39, (.045, -.330, .635)), (52, (.045, -.330, .625)), (60, (.050, -.385, .640)), (90, (.050, -.380, .615))); d = curva((0, (-.75, -.60, .10)), (9, (-.7, -.6, .3)), (17, (-.35, -.35, 1)), (31, (-.35, -.35, 1)), (39, (-.75, -.60, .10)), (52, (-.75, -.60, .10)), (60, (-.60, -.25, .85)), (90, (-.60, -.30, .80))); u = curva((0, (-.15, .10, 1)), (9, (-.5, .1, 1)), (17, (-1, .2, .2)), (31, (-1, .2, .2)), (39, (-.15, .10, 1)), (52, (-.15, .10, 1)), (60, (-.35, -1, .1)), (90, (-.35, -1, .1))); sac = lambda f: .016*np.sin(f*2.5)*(18 < f < 30)
    m = curva((0, (-.080, -.325, .700)), (10, (-.10, -.24, .66)), (34, (-.13, -.21, .60)), (46, (-.080, -.325, .690)), (56, (-.12, -.22, .62)), (68, (-.20, -.20, .60)), (90, (-.20, -.18, .57)))
    return anima(ch, n, False, None, [lambda f, p: gruda(p, 'E', o(f)+A(0, 0, sac(f)), (tuple(d(f)), tuple(u(f))), 1, (1, .2, -.5)), lambda f, p: gruda(p, 'D', m(f), ((.45, -.9, -.3), (.6, .2, .8) if f > 60 else (.2, .3, -1)), 1, (-1, .2, -.4))], 1.1)
# ---------------------------------------------------------------- 7 a mao na boca do chefe (plano 2.11: fala dele em .25, o Nao dela em 1.10, ele volta em 1.97)
TB, TS, NT = ((.27, -.78), 84.), ((.74, -.76), 98.), 102
def boca_de(p): M = matrizes(B, p)[IX['cabeca']]; return (M@np.r_[H0+A(0, -.282, .112), 1])[:3], M[:3, :3]       # ja no tamanho final da cabeca dele
def tapar_bandit():
    e = lambda x, y, z, d=(0, -.4, 1): ((x, y, z), (.8, .3, -.6), (d, (-.2, -1, .2))); m = lambda x, y, z, d=(0, -.4, 1): ((-x, y, z), (-.8, .3, -.6), (d, (.2, -1, .2)))
    r = pose((3,), (0, 0, -.02), (3,), (2,), (4,), 0, mE(.17, -.18, .50), mD(.17, -.18, .50)); sobe = pose((-3, 0, 3), (0, .01, .004), (-4,), (-7, 0, 5), (-8, 3, 6), 9, mE(.22, -.14, .52, (.4, -1, .2), (0, 0, 1)), m(.200, -.180, .900, (0, -.15, 1)), (12, 0, 6)); acento = pose((3, 0, 1), (0, -.01, -.012), (3,), (3, 0, 0), (1, 2, 2), 16, mE(.23, -.17, .55, (.5, -1, .3), (0, 0, 1)), m(.185, -.225, .860, (0, -.35, 1)), (-4, 0, -4)); pego = pose((-1, 3, 2), (.016, .008, .0), (0, 4), (-2, 4, 2), (-3, 6, -7), 2, mE(.235, -.13, .56, (.6, -.6, .7), (0, -1, 0)), m(.200, -.195, .885, (0, -.1, 1)), (22, 0, 10)); preso = pose((0, 3, 1), (.018, .006, -.004), (1, 4), (-1, 4, 1), (-1, 7, -5), 1, mE(.230, -.14, .555, (.6, -.6, .7), (0, -1, 0)), m(.200, -.195, .875, (0, -.1, 1)), (20, 0, 8))
    solta_ = pose((4,), (0, -.012, -.02), (4,), (4, 0, 4), (6, 0, 8), 6, mE(.20, -.20, .54, (.3, -1, .1), (0, 0, 1)), m(.19, -.21, .74, (0, -.6, .8)), (-8, 0, -8)); q1 = pose((0, 0, 7), (.006, 0, -.012), (0,), (-3, -5, 6), (-3, -2, 10), 12, mE(.235, -.22, .635, (.5, -1, .5), (-.2, 0, 1)), m(.215, -.20, .60, (-.4, -1, .4)), (6, 0, 10)); q2 = pose((4, 0, 6), (.004, -.01, -.035), (4,), (4, -5, 5), (5, -2, 10), 9, mE(.225, -.23, .575, (.5, -1, .1), (-.2, 0, 1)), m(.205, -.21, .55, (-.4, -1, .1)), (-6, 0, -6)); fim_ = pose((3, 0, 3), (0, 0, -.03), (4,), (5, -3, 3), (8, 0, 9), 0, mE(.19, -.16, .47), mD(.19, -.16, .47), (-2, 0, 4))
    return anima([(0, r), (8, sobe), (17, acento), (26, sobe), (33, pego), (38, preso), (54, preso), (60, solta_), (67, q1), (76, q2), (84, q1), (92, q2), (102, fim_)], NT, False, lambda f: ((-.01, 0, 0, 3), (.045, 0, 0, 5)), calma=1.2)
def tapar_sneaky():                                  # nao olha para ele em nenhum momento
    par = tapar_bandit(); c = lambda y, t, x=0, z=0, h=0, b=0, r=0: pose((0, y*.45, 0), (y*.0030, 0, -.020+z), (1, y*.55), (1, y*.75, h), (x, -y*1.25+t, 14), b, None, None, (0, 0, r)); k = curva((0, 0), (25, 0), (32, 1), (56, 1), (62, 0), (102, 0)); cz = curva((0, 1), (22, 1), (28, 0), (76, 0), (88, 1), (102, 1)); ce = curva((0, 1), (24, 1), (34, 1), (102, 1))
    def mao(f, p):
        a, R = boca_de(par[f][0]); w = mundo(0, *TB, a+R@A(.058, -.040, -.012)); alvo = corpo_(2, *TS, w); gruda(p, 'D', alvo, ((-1, -.10, .22), (.12, 1, .05)), k(f), (-.4, -.3, -1), (-.035, -.050, .025))
    flick = lambda f, p: gruda(p, 'D', (-.215, -.19, .60+.02*np.sin((f-64)*1.6)*(f < 76)), ((-.5, -.6, -.6-.5*np.sin((f-64)*1.6)*(f < 76)), (0, 0, -1)), curva((0, 0), (58, 0), (65, 1), (75, 1), (84, 0), (102, 0))(f), (-1, .2, -.4))
    return anima([(0, c(0, 0, -2)), (16, c(1, 3, -4)), (25, c(5, 4, 1, -.012)), (32, c(-23, -2, -5, .004, 14, 0, 14)), (38, c(-22, 0, -4, 0, 12, 0, 12)), (52, c(-22, 4, -6, 0, 12, 2, 12)), (61, c(-3, 2, 0, -.008, 0, 0, -6)), (74, c(1, 0, 3)), (90, c(2, 5, -4)), (102, c(2, 4, -3))], NT, False, None, [lambda f, p: cruza(p, 0, 0, cz(f)), mao, flick], 1.15)
# ---------------------------------------------------------------- 8 o mapa: papel de 42 x 30 cm preso na mao esquerda
def mostrar_mapa():
    n = 135; z = curva((0, .600), (10, .575), (19, .665), (32, .640), (62, .625), (92, .620), (106, .650), (122, .610), (135, .600)); E_ = lambda f: ((.225, -.300, z(f)), ((-.75, -.65, .1), (-.65, .75, 0)))
    k = lambda q, x, c, u=0, t=0, b=0, r=0: pose((q, 0, c*.25), (.0007*c, 0, -.02+u), (q*.6,), (q*.5, 0, c*.3), (x, t, c), b, None, None, (r, 0, -c*.4)); ch = [(0, k(2, 0, 0)), (9, k(8, 6, 0, -.035)), (18, k(-8, -12, 6, .020, 3, 12, 14)), (34, k(-2, -4, 12, 0, 0, 6)), (46, k(-9, -12, -14, .012, -4, 18, 16)), (58, k(4, 4, -10, -.02, 0, 6)), (67, k(8, 14, -2, -.03, 3, 5)), (84, k(7, 10, 4, -.025, -3, 8)), (98, k(-4, -8, 8, .006, 3, 10, 8)), (118, k(0, -2, -8, 0, 0, 2))]
    a = curva((0, (-.225, -.300, .600)), (9, (-.225, -.300, .575)), (18, (-.225, -.300, .665)), (31, (-.225, -.300, .640)), (44, (-.290, -.120, .900)), (54, (-.285, -.170, .860)), (64, (-.090, -.350, .690)), (67, (-.090, -.335, .672)), (71, (-.095, -.355, .700)), (74, (-.090, -.335, .672)), (80, (-.050, -.345, .640)), (87, (-.050, -.333, .625)), (97, (-.225, -.300, .650)), (106, (-.225, -.300, .650)), (122, (-.225, -.300, .610)), (135, (-.225, -.300, .600)))
    seg = curva((0, 1), (30, 1), (38, 0), (88, 0), (96, 1), (135, 1)); ab = curva((0, 0), (34, 0), (43, 1), (55, 1), (62, 0), (135, 0))
    def d_(f, p): s, o = seg(f), ab(f); D = A(.75, -.65, .1)*s+(1-s)*(A(-.6, -.25, 1)*o+A(.62, .10, -.55)*(1-o)); U = A(.65, .75, 0)*s+(1-s)*(A(.2, -1, 0)*o+A(.45, .85, .1)*(1-o)); gruda(p, 'D', a(f), (tuple(D), tuple(U)), 1, (-1, .1, -.5))
    return anima(ch, n, True, lambda f: ((-.02, 0, 0, 4), (.05, 0, 0, 6)), [lambda f, p: gruda(p, 'E', *E_(f), 1, (1, .1, -.6)), d_])
# ---------------------------------------------------------------- 9 atras da caixa (42 cm): agachado com as patas na borda; e o mergulho
def caixa_z(h): return .423/ESCALA[h][2]+.020
def patas_na_borda(h, k=lambda f: 1., y=-.300): return [lambda f, p, l=l, s=s: gruda(p, l, (s*.110, y, caixa_z(h)), ((-s*.12, -1, -.75), (0, .7, -1)), k(f), (s, .2, -.6), (0, -.03, 0)) for l, s in (('E', 1), ('D', -1))]
AGACHA = ((-.115, 12), (-.115, 9), (-.105, 14), (-.055, 8))                 # quanto desce o quadril e o quanto o tronco inclina, para os olhos passarem da borda
def agachado(h):
    dz, x = AGACHA[h]; n = 120; tr = .0012 if h == 3 else 0; k = lambda s, c, u=0, y=0, t=0: pose((x+y, 0, 2*s), (.012*s, .02, dz+u), (x*.7,), (x*.5, 0, 3*s), (-1.9*x+3-y*.6, t, c), 0, None, None, (18, 0, 16*s))
    ch = [[(0, k(1, 6)), (26, k(1, 16, .012)), (58, k(-1, -14, .0, 2)), (90, k(-1, 2, -.012, 3))], [(0, k(1, -10, 0, 0, 5)), (34, k(1, 4, .010, 3, 6)), (70, k(-1, 20, -.006, 0, -5)), (96, k(-1, 10))], [(0, k(1, -6)), (18, k(1, -20, .014, 0, -5)), (52, k(-1, 18, .006, 2, 5)), (86, k(-1, 10, -.01))], [(0, k(1, 8, -.02)), (14, k(1, -16, .016)), (36, k(-1, 14, .012)), (50, k(-1, 18, -.03)), (78, k(1, -8, .004)), (100, k(-1, 4, -.012))]][h]
    ps = anima(ch, n, True, lambda f: ((-.045, .02, 22, 13), (.075, .035, 38, 9)), patas_na_borda(h), 1.15 if h == 3 else .9)
    for f, (p, _) in enumerate(ps[:-1]): q = p['peito']; p['peito'] = (q[0], (tr*np.sin(f*2*np.pi/5), 0, 0)) if tr else q
    return ps
VOLTA = (52, 36, 62, 74)                             # quando cada um sobe de novo: o faminto primeiro, o pequeno por ultimo
def abaixar(h):                                      # some em .3 s com as patas ainda na borda; as orelhas sobem antes dos olhos
    dz, x = AGACHA[h]; n = 105; v = VOLTA[h]; a = lambda u=0, c=0, y=0, t=0: pose((x+y, 0, 0), (0, .02, dz+u), (x*.7,), (x*.5, 0, c*.2), (-1.9*x+3-y*.6, t, c), 0, None, None, (18, 0, 8)); fundo = pose((46,), (0, .10, -.175), (26,), (22,), (16,), 0, None, None, (4, 0, 10)); meio = lambda c, t: pose((30,), (0, .055, -.160), (16,), (12,), (-24, t, c), 0, None, None, (10, 0, 12)); s = 1 if h % 2 else -1
    return anima([(0, a()), (4, a(.030, 0, -5)), (10, fundo), (15, fundo), (v-16, fundo), (v-6, meio(12*s, 5*s)), (v+4, meio(-10*s, -4*s)), (v+12, a(-.030, 6*s, 4)), (v+20, a(-.012, 14*s))]+([(105, a(-.016, -8*s))] if v+20 < 100 else []), n, False, lambda f: ((-.045, .02, 22, 13), (.075, .035, 38, 9)), patas_na_borda(h), 1.35)
# ---------------------------------------------------------------- 10 a 15
def segurar_moeda():                                 # moeda diante do focinho, como quem segura um passarinho
    n = 90; k = lambda s, x, u=0: pose((-1, 0, 0), (.010*s, 0, -.012+u), (-1, 2*s), (-3, 0, 3*s), (x, 7*s, -5), 4, None, None, (10, 0, 12*s)); r = lambda f: .006*np.sin(2*np.pi*f/45)
    return anima([(0, k(1, -4)), (24, k(1, -8, .010)), (46, k(-1, -2)), (70, k(-1, -7, .010))], n, True, None, [lambda f, p: gruda(p, 'D', (-.105, -.285, .800+r(f)), ((.30, -.55, .85), (.75, .55, 0)), 1, (-1, .1, -.5), (0, -.035, .02)), lambda f, p: gruda(p, 'E', (.070, -.300, .635+r(f)), ((-1, -.35, .25), (0, .4, 1)), 1, (1, .1, -.6), (-.025, -.045, 0))], .9)
def moeda_caida():                                   # a esperanca acaba de cima para baixo: orelha, cabeca, ombro, mao
    n = 90; k = lambda x, q, u, c=0: pose((q, 0, 0), (0, 0, -.012+u), (q*1.2,), (q*1.4,), (x, 4, c), 0, None, None, (-8 if q > 3 else 6, 0, 0)); a = curva((0, (-.105, -.285, .800)), (12, (-.105, -.285, .805)), (34, (-.130, -.290, .560)), (40, (-.130, -.285, .572)), (90, (-.130, -.285, .560))); b = curva((0, (.070, -.300, .635)), (16, (.075, -.300, .640)), (40, (.150, -.230, .500)), (90, (.150, -.225, .495))); o = curva((0, 0), (14, 0), (34, 1), (90, 1))
    return anima([(0, k(-6, -1, .004)), (8, k(-9, -2, .010)), (20, k(12, 2, -.010)), (38, k(26, 8, -.040, -4)), (56, k(24, 7, -.034, 3)), (64, k(24, 5, -.022, 3)), (72, k(28, 9, -.046, 3)), (90, k(27, 8, -.042, 3))], n, False, None, [lambda f, p: gruda(p, 'D', a(f), (tuple(A(.30, -.55, .85)*(1-o(f))+A(.35, -1, -.35)*o(f)), tuple(A(.75, .55, 0)*(1-o(f))+A(.3, .1, 1)*o(f))), 1, (-1, .1, -.5), (0, -.030, .02*(1-o(f)))), lambda f, p: gruda(p, 'E', b(f), ((-.4, -1, -.4), (0, .4, 1)), 1, (1, .1, -.6), (0, -.03, 0))], .85)
def bolsos_vazios():                                 # enfia, puxa os dois forros, mostra o nada; depois a bolsinha de boca para baixo e a moeda cai em 2,55 s
    n = 105; k = lambda q, x, u=0, c=0, t=0, b=0: pose((q, 0, 0), (0, 0, -.018+u), (q*.8,), (q*.7, 0, c*.3), (x, t, c), b, None, None, (-q, 0, c*.6)); e = curva((0, (.130, -.255, .500)), (8, (.115, -.255, .470)), (16, (.115, -.250, .465)), (23, (.225, -.275, .545)), (30, (.215, -.270, .520)), (52, (.215, -.270, .515)), (62, (.190, -.220, .480)), (105, (.185, -.200, .480))); d = curva((0, (-.130, -.255, .500)), (8, (-.115, -.255, .470)), (16, (-.115, -.250, .465)), (23, (-.225, -.275, .545)), (30, (-.215, -.270, .520)), (50, (-.215, -.270, .515)), (60, (-.120, -.300, .720)), (66, (-.115, -.335, .800)), (70, (-.115, -.335, .770)), (73, (-.115, -.335, .800)), (76, (-.115, -.335, .765)), (105, (-.115, -.320, .740))); ab = curva((0, 0), (17, 0), (24, 1), (52, 1), (60, 0), (105, 0)); vi = curva((0, 0), (54, 0), (64, 1), (105, 1))
    return anima([(0, k(3, 6)), (9, k(8, 14, -.02)), (17, k(10, 16, -.028)), (24, k(-6, -7, .012, 0, 5, 8)), (34, k(0, -2, 0, 8, 7)), (50, k(1, 0, 0, -8, 5)), (62, k(2, -2, 0, -6, 0, 4)), (72, k(4, 6, -.006, -6, -5)), (79, k(8, 22, -.020, -6, -4)), (105, k(8, 20, -.022, -4, 3))], n, False, None, [lambda f, p: gruda(p, 'E', e(f), (tuple(A(-.35, -.35, -1)*(1-ab(f))+A(.45, -1, .1)*ab(f)), tuple(A(-.2, 1, 0)*(1-ab(f))+A(-.2, 0, 1)*ab(f))), 1, (1, .2, -.5)), lambda f, p: gruda(p, 'D', d(f), (tuple((A(.35, -.35, -1)*(1-ab(f))+A(-.45, -1, .1)*ab(f))*(1-vi(f))+A(.25, -.65, -.75)*vi(f)), tuple((A(.2, 1, 0)*(1-ab(f))+A(.2, 0, 1)*ab(f))*(1-vi(f))+A(.7, .6, -.3)*vi(f))), 1, (-1, .2, -.4))])
AC, AB = ((48.44, 80.20), 86.), ((49.02, 80.22), 97.)
def _ombro_de(h, p): s = 1 if h == 0 else -1; M = matrizes(B, p)[IX['peito']]; return (M@np.r_[(-s*.105, .065, .745), 1])[:3]      # atras do pescoco do outro
def _abraco(h):                                      # lado a lado, molhados: um braco no ombro do outro, cabecas baixas que se encostam
    n = 90; s = -1 if h == 0 else 1; u = .0 if h == 0 else -.004; k = lambda g, x, t, z=0: pose((3, 3*s*g, 0), (s*(.010+.004*g), .0, -.022+z+u), (5, 3*s), (7, 3*s, 0), (x, 3*s+t, 2*s), 0, None, None, (-10, 0, 6*s)); return anima([(0, k(1, 17, 0)), (24, k(.4, 19, 2, -.006)), (46, k(-.4, 16, -1)), (70, k(.6, 20, 2, -.006))], n, True, lambda f: ((-.01, 0, 0, 3), (.03, 0, 0, 3)), calma=.8)
def _abraca(h):
    eu, ele = _abraco(h), _abraco(1-h); s = -1 if h == 0 else 1; l = 'D' if s < 0 else 'E'; o = 'E' if s < 0 else 'D'; m, y = ((AB, AC) if h == 0 else (AC, AB))
    for f in range(len(eu)-1):
        p = eu[f][0]; alvo = corpo_(h, *m, mundo(1-h, *y, _ombro_de(1-h, ele[f][0])+A(0, .02*(h == 1), .035-.075*(h == 1)))); gruda(p, l, alvo, ((s*.8, -.55, -.35), (0, -.35, -1)), 1, (s*.6, .9, -.2), (s*.02, 0, .015)); gruda(p, o, (-s*.150, -.215, .490), ((s*.3, -.5, -1), (s, .2, 0)), .8, (-s, .3, -.4))
    eu[-1] = eu[0]; return eu
def frigideira_na_cabeca():                          # veste, ajeita com as duas maos, da duas pancadinhas de prova e abre os bracos: "fome"
    n = 95; k = lambda q, x, u=0, t=0, b=0, r=0: pose((q, 0, 0), (0, 0, -.015+u), (q*.7,), (q*.6,), (x, t, 0), b, None, None, (r, 0, t)); al = curva((0, (-.120, -.290, .720)), (6, (-.115, -.290, .660)), (15, (-.205, -.150, .955)), (22, (-.215, -.120, .935)), (32, (-.215, -.120, .930)), (37, (-.235, -.140, .900)), (40, (-.215, -.125, .940)), (43, (-.235, -.140, .900)), (46, (-.215, -.125, .940)), (56, (-.225, -.250, .640)), (95, (-.220, -.240, .600))); ae = curva((0, (.110, -.290, .660)), (8, (.115, -.290, .640)), (16, (.205, -.150, .950)), (22, (.215, -.120, .935)), (32, (.215, -.120, .930)), (42, (.190, -.230, .600)), (56, (.225, -.250, .640)), (95, (.220, -.240, .600))); o = curva((0, 0), (8, 0), (15, 1), (46, 1), (55, 0), (95, 0)); w = curva((0, 0), (46, 0), (56, 1), (95, 1))
    def mao(f, p, l, s, a): c = o(f); D = A(-s*.4, -.8, .25)*(1-c)*(1-w(f))+A(-s*.55, -.1, 1)*c+A(s*.45, -1, .35)*w(f); U = A(-s*.2, .2, 1)*(1-c)*(1-w(f))+A(-s, .15, -.2)*c+A(0, 0, 1)*w(f); gruda(p, l, a(f), (tuple(D), tuple(U)), 1, (s, .2, -.3), (0, -.01, .035*c))
    return anima([(0, k(4, 8)), (6, k(9, 16, -.035)), (15, k(-3, 6, .012, 0, 4, 12)), (20, k(3, 14, -.022)), (30, k(0, -4, 0, 5)), (38, k(0, -6, 0, 7)), (47, k(0, -8, .004, 5)), (56, k(-4, -9, .008, -6, 6, 12)), (72, k(0, -3, -.004, -8)), (95, k(1, -4, -.006, -6))], n, False, None, [lambda f, p: mao(f, p, 'E', 1, ae), lambda f, p: mao(f, p, 'D', -1, al)])
def mao_na_testa():                                  # a mao sobe devagar, o rosto e que cai nela; o suspiro desce os ombros
    n = 96; k = lambda q, x, u=0, t=0, c=0: pose((q, 0, 0), (0, 0, -.015+u), (q*.9,), (q,), (x, t, c), 0, None, None, (-q*2, 0, 0)); g = curva((0, 0), (5, 0), (15, 1), (78, 1), (90, 0), (96, 0)); esf = lambda f: .012*np.sin((f-40)*.5)*(40 < f < 66)
    def mao(f, p): M = matrizes(B, p)[IX['cabeca']]; gruda(p, 'D', (M@np.r_[H0+A(-.075, -.262+esf(f)*.3, .150+esf(f)), 1])[:3], tuple(tuple(M[:3, :3]@A(*v)) for v in ((.35, .10, 1), (.15, 1, -.1))), g(f), (-.8, -.5, -1), (0, -.045, .035))
    return anima([(0, k(1, 0)), (6, k(-3, -7, .010)), (17, k(9, 27, -.030, 4, 6)), (24, k(8, 24, -.026, 3, 5)), (38, k(5, 22, -.012, 3, 4)), (54, k(10, 28, -.042, 3, -4)), (76, k(9, 27, -.038, 3, 4)), (96, k(4, 8, -.02))], n, False, None, [mao, lambda f, p: gruda(p, 'E', (.185, -.14, .475), ((0, -.4, -1), (-1, 0, 0)), .85, (1, .3, -.4))], .95)
def maos_na_cabeca():                                # a ervilha caiu: patas nas bochechas, focinho para o ceu, joelhos cedendo
    n = 66; k = lambda q, x, u=0, t=0, b=0: pose((q, 0, 0), (0, 0, -.015+u), (q*.8,), (q*.7,), (x, t, 0), b, None, None, (-q*1.6, 0, 0)); g = curva((0, 0), (4, 0), (12, 1), (66, 1)); tr = lambda f: .004*np.sin(f*2.1)*(f > 14)
    def mao(f, p, l, s): M = matrizes(B, p)[IX['cabeca']]; gruda(p, l, (M@np.r_[H0+A(s*(.205+tr(f)), -.115, .120), 1])[:3], tuple(tuple(M[:3, :3]@A(*v)) for v in ((-s*.12, .10, 1), (-s, .1, 0))), g(f), (s, -.3, -.7), (s*.01, -.030, .040))
    return anima([(0, k(3, 10)), (5, k(12, 22, -.045)), (13, k(-10, -26, .010, 0, 26)), (24, k(-8, -24, -.030, 7, 26)), (35, k(-9, -26, -.045, -7, 24)), (46, k(-7, -24, -.060, 6, 26)), (66, k(-6, -22, -.075, -3, 22))], n, False, lambda f: ((-.02, 0, 0, 4), (.03, 0, 0, 4)), [lambda f, p, l=l, s=s: mao(f, p, l, s) for l, s in (('E', 1), ('D', -1))], 1.1)
CLIPES_V3 = [('NaMesa'+q, lambda h=h: na_mesa(h)) for h, q in enumerate(QUEM)]+[('CruzarBracosFechado', lambda: bracos_fechados(2)), ('CruzarBracosBarriga', lambda: bracos_fechados(1)), ('EmpurrarCarrinho', empurrar_carrinho), ('SoltarCarrinho', soltar_carrinho), ('NoCarrinho', no_carrinho), ('NoCarrinhoPanico', no_carrinho_panico), ('PuxaoChonky', puxao_chonky), ('PuxaoBandit', puxao_bandit), ('CalculadoraNaMao', calculadora_na_mao), ('CalculadoraVira', calculadora_vira), ('TaparBocaBandit', tapar_bandit), ('TaparBocaSneaky', tapar_sneaky), ('MostrarMapa', mostrar_mapa)]
CLIPES_V3 += [('Agachado'+q, lambda h=h: agachado(h)) for h, q in enumerate(QUEM)]+[('Abaixar'+q, lambda h=h: abaixar(h)) for h, q in enumerate(QUEM)]+[('SegurarMoeda', segurar_moeda), ('MoedaCaida', moeda_caida), ('BolsosVazios', bolsos_vazios), ('AbracoBandit', lambda: _abraca(0)), ('AbracoChonky', lambda: _abraca(1)), ('FrigideiraNaCabeca', frigideira_na_cabeca), ('MaoNaTesta', mao_na_testa), ('MaosNaCabeca', maos_na_cabeca)]
LACOS_V3 = {n for n, _ in CLIPES_V3 if n.startswith(('NaMesa', 'Cruzar', 'Agachado', 'Abraco')) or n in ('EmpurrarCarrinho', 'NoCarrinho', 'CalculadoraNaMao', 'MostrarMapa', 'SegurarMoeda')}
def acrescenta_v3(entra, saida): FC.B = B; AT.LACOS |= LACOS_V3; FC.CLIPES = [(n, FPS, lambda f=f, n=n: GV.cauda_livre(B, f(), n[:5] not in ('NoCar', 'Puxao'))) for n, f in CLIPES_V3]; FC.confere = AT.confere; FC.acrescenta(entra, saida)
def palma(p, l, k=1., fora=0.):                      # ponto na mao: k ao longo dos dedos (1 = osso, 1.6 = unha), fora = para o lado da palma
    M = matrizes(B, p)[IX['mao'+l]]; a, b = (np.float64(B['mao'+l][q]) for q in (1, 2)); return (M@np.r_[a+(b-a)*k, 1])[:3]+M[:3, :3]@A(-fora if l == 'E' else fora, 0, 0)
def ponta(h, p, l): M = matrizes(B, p)[IX['mao'+l]]; return (M@np.r_[np.float64(B['mao'+l][1])+(np.float64(B['mao'+l][2])-B['mao'+l][1])*.75, 1])[:3]
if __name__ == '__main__':
    a = sys.argv
    if a[1] != 'confere': acrescenta_v3(a[1], a[2])
    else:
        AT.LACOS |= LACOS_V3; [AT.confere(n, f()) for n, f in CLIPES_V3]
        c, b = puxao_chonky(), puxao_bandit(); d = [float(ln(mundo(1, PC, 0, ponta(1, c[f][0], l))-mundo(0, PB, 180, ponta(0, b[f][0], m)))) for f in range(NP+1) for l, m in (('E', 'D'), ('D', 'E'))]; print('puxao: maos a no maximo %.1f cm uma da outra, mediana %.1f' % (100*max(d), 100*np.median(d)))
        c, b = tapar_sneaky(), tapar_bandit(); d = [float(ln(mundo(2, *TS, ponta(2, c[f][0], 'D'))-mundo(0, *TB, boca_de(b[f][0])[0]))) for f in range(33, 56)]; print('tapar a boca: palma a no maximo %.1f cm da boca' % (100*max(d)))
