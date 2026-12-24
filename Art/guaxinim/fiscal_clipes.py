"""Clipes do Fiscal: luz na cara, arrastar pela corrente, a visita na jaula e os quatro do menu; e o que vale para todos: mao que nao fura o chao, avental e corrente com peso.
python3 fiscal_clipes.py Fiscal.glb saida.glb           acrescenta ao GLB (malha, pele e clipes antigos ficam byte a byte)
python3 fiscal_clipes.py previa Fiscal.glb pasta Clipe quadro,quadro,...
python3 fiscal_clipes.py confere                        testa o ciclo do menu: laco, emendas, mao no chao"""
import json, struct, sys
from pathlib import Path
from golpe import *
from titulo import ler, acc
import exportar_fiscal as X_
B = ossos(); IX = {n: i for i, n in enumerate(B)}; GRADE = -.70   # plano das barras, em metros a frente dos pes
MAO = {l: maoj(b, fr) for l, b, fr in (('E', BR_E, 0), ('D', BR_D, 1))}
def gira(e, g): return np.eye(3) if abs(g) < 1e-6 else R_.from_rotvec(un(A(*e)[None])[0]*np.radians(g)).as_matrix()
def eixos(a, b): a = un(np.float64(a)[None])[0]; b = np.float64(b); b = un((b-a*(b@a))[None])[0]; return np.stack([a, b, np.cross(a, b)], 1)
def braco3(P, l, alvo, polo, mao=None):             # dois ossos no espaco: o cotovelo aponta para polo, a palma para mao=(dedos, palma)
    M = matrizes(B, P); G = M[IX['peito']]; a, b, c = (np.float64(B[n+l][1]) for n in ('braco', 'antebraco', 'mao')); S = (G@np.r_[a, 1])[:3]+G[:3, :3]@np.float64(P.get('braco'+l, (0, O))[1]); u, v = b-a, c-b; l1, l2 = ln(u), ln(v); t = np.float64(alvo)-S; r = ln(t); braco3.falta = max(braco3.falta, r-(l1+l2)*.985); q = min(r, (l1+l2)*.985); e = t/r
    s = np.float64(polo); s = un((s-e*(s@e))[None])[0]; x = (l1*l1+q*q-l2*l2)/(2*q); J = e*x+s*np.sqrt(max(l1*l1-x*x, 1e-6)); n0 = np.cross(u, v); n1 = np.cross(J, e*q-J); G1 = eixos(J, n1)@eixos(u, n0).T; G2 = eixos(e*q-J, n1)@eixos(v, n0).T
    P['braco'+l] = (G[:3, :3].T@G1, P.get('braco'+l, (0, O))[1]); P['antebraco'+l] = (G1.T@G2, O)
    if isinstance(mao, np.ndarray): P['mao'+l] = (G2.T@mao, O)
    elif mao: _, d, _, _, _ = MAO[l]; cur = np.float64(PALMA[l]); P['mao'+l] = (G2.T@eixos(*mao)@eixos(d, cur).T, O)
    else: P['mao'+l] = (np.eye(3), O)
    return P
braco3.falta = 0.; PALMA = dict(E=(-.8, -.25, -.55), D=(0, -.1, -1))
def garras(P, e, d):                                 # fecha os dedos (graus por junta) no eixo certo de cada mao
    for l, g in (('E', e), ('D', d)):
        ax = np.cross(MAO[l][1], PALMA[l])
        for j in range(5): k = g*(1-.06*j) if j < 4 else g*.55; P['dedo%d%s1' % (j, l)] = (gira(ax, k), O); P['dedo%d%s2' % (j, l)] = (gira(ax, k*1.25), O)
    return P
def ponto(P, osso, p): return (matrizes(B, P)[IX[osso]]@np.r_[np.float64(p), 1])[:3]
def de_pe(respira=0., cab=(12, 26, 0), boca=-28, mexe=0):
    P = corpo(rot('x', 4), (0, .02, -.045), rot('x', 13+respira), rot('x', 5-.5*respira), (-.10, .07), (.17, .07)); P['bracoD'] = (rot('x', 54+.6*respira)@rot('z', -12), O); P['antebracoD'] = (rot('x', 36), O); P['maoD'] = (rot('x', -16), O); P['bracoE'] = (rot('x', -2+.6*respira), O); P['antebracoE'] = (rot('x', -9), O)
    rosto(P, *cab, boca, .07); return garras(P, 8+mexe, 10+mexe)
def ombros(P, z):                                    # encolhe: so desloca a raiz dos bracos
    for l in 'ED': P['braco'+l] = (P.get('braco'+l, (np.eye(3), O))[0], (0, -.01, z))
    return P
def pisa(ps, pe):                                    # as molas movem o quadril; os pes voltam para o chao. pe[lado] = [(quadro, y)], z sobe no meio do passo
    for f, (P, r) in enumerate(ps):
        for l, g, h in (('E', 0, .07), ('D', 16, .125)):   # o de tras fica na ponta
            k = pe[l]; i = min(max(np.searchsorted([q for q, _ in k], f, 'right')-1, 0), len(k)-2); u = np.clip((f-k[i][0])/(k[i+1][0]-k[i][0]), 0, 1); u = u*u*(3-2*u); y = k[i][1]*(1-u)+k[i+1][1]*u; membro(P, B, 'quadril', ('coxa'+l, 'canela'+l, 'pe'+l), (y-r[1], h-r[2]+min(.09, .5*abs(k[i+1][1]-k[i][1]))*np.sin(np.pi*u)), g, -1)
    return ps
def barra(ps):                                       # palma nenhuma passa do plano da grade
    for P, r in ps:
        M = matrizes(B, P, r)
        for l in 'ED':
            sobra = GRADE+.03-(M[IX['mao'+l]]@np.r_[B['mao'+l][2], 1])[1]
            if sobra > 0: p = lambda n: (M[IX[n+l]]@np.r_[B[n+l][1], 1])[:3]; w = p('mao'); braco3(P, l, w+(0, sobra, 0)-np.array(r), p('antebraco')-(p('braco')+w)/2, M[IX['mao'+l]][:3, :3].copy())
    return ps
# ---------------------------------------------------------------- luz
def escudo(P):                                       # antebraco esquerdo atravessado na frente dos olhos, onde quer que a cabeca esteja
    M = matrizes(B, P)[IX['cabeca']]; R = M[:3, :3]@RH; olho = (M@np.r_[mundo(A(0, -.10, .02)), 1])[:3]; return braco3(P, 'E', olho+R@A(-.13, -.12, -.01), (.9, -.45, -.15))
def proteger():
    P0 = de_pe(); P1 = corpo(rot('x', -4), (.0, .10, -.05), rot('x', -14)@rot('z', 8), rot('x', -6)@rot('z', 10), (-.10, .07), (.17, .07)); rosto(P1, -16, 18, 46, 12, .02); P1['bracoE'] = (rot('x', -50)@rot('y', 26), O); P1['antebracoE'] = (rot('x', -62), O); P1['bracoD'] = (rot('x', 20)@rot('z', 30), O); P1['antebracoD'] = (rot('x', -10), O); garras(ombros(P1, .03), -20, -22)
    def base(tor, vira, boca, dy=.20): P = corpo(rot('x', 2)@rot('z', 6), (.03, dy, -.13), rot('x', 4)@rot('z', 10+tor), rot('x', 2)@rot('z', 8+tor), (.10, .07), (.46, .07)); rosto(P, 10, 26, vira, boca, .0, .02); return ombros(P, .035)
    def sweep(tor, alvo, polo, vira, boca, g, m): return garras(braco3(escudo(base(tor, vira, boca)), 'D', alvo, polo, m), 24, g)
    C = sweep(0, (-.55, -.05, 1.05), (-1, .5, 0), 44, -6, 10, ((-.2, -.8, -.3), (0, -.2, -1))); D1 = sweep(-20, (-.82, -.10, 1.34), (-.4, .8, .4), 40, 6, -18, ((-.8, -.5, .3), (.3, -.9, 0))); D2 = sweep(13, (.10, -.78, 1.02), (-.9, .0, .5), 48, 12, -8, ((.8, -.6, -.1), (.6, .7, -.3)))
    D3 = sweep(-20, (-.76, -.34, 1.56), (-.6, .7, -.4), 34, -4, -18, ((-.6, -.4, .7), (.3, -.9, 0))); D4 = sweep(13, (.02, -.80, 1.26), (-.9, 0, -.4), 42, 10, -8, ((.7, -.7, -.1), (.6, .7, -.3)))
    F = corpo(rot('x', 4), (.01, .18, -.09), rot('x', 13)@rot('z', 8), rot('x', 5), (.10, .07), (.40, .07)); rosto(F, 14, 30, 16, -20, .05); F['bracoE'] = (rot('x', -30)@rot('y', 10), O); F['antebracoE'] = (rot('x', -58), O); F['bracoD'] = (rot('x', 40)@rot('z', -4), O); F['antebracoD'] = (rot('x', 22), O); F['maoD'] = (rot('x', -10), O); garras(F, 16, 14)
    ps = fisica([(0, P0), (4.5, P1), (6, P1), (10.5, C), (13, D1), (16, D1), (22, D2), (25, D2), (31, D3), (33, D3), (39, D4), (41, D4), (49, F), (51, F)], 48, 30)
    for f, (P, r) in enumerate(ps): k = float(np.clip((f-4)/6, 0, 1)*np.clip((44-f)/7, 0, 1)); k = k*k*(3-2*k); Q = escudo(dict(P)); P.update(junta({n: P[n] for n in ('bracoE', 'antebracoE', 'maoE')}, {n: Q[n] for n in ('bracoE', 'antebracoE', 'maoE')}, k))
    return pisa(ps, dict(E=[(0, -.10), (12, -.10), (20, .10), (99, .10)], D=[(0, .17), (3, .17), (12, .46), (40, .46), (48, .40)]))
def incomodo():
    P0 = de_pe(); P1 = corpo(rot('x', 0), (.02, .06, -.05), rot('x', 5)@rot('z', 7), rot('x', -2)@rot('z', 6), (-.10, .07), (.17, .07)); rosto(P1, 4, 46, 30, -36, .03); P1.update(bracoD=(rot('x', 44)@rot('z', 2), O), antebracoD=(rot('x', 20), O), maoD=(rot('x', -26), O), bracoE=(rot('x', -14)@rot('y', 8), O), antebracoE=(rot('x', -30), O)); garras(ombros(P1, .05), 30, 34); P2 = dict(P1); P2['cabeca'] = (girocab(rx=2, ry=34, rz=16), P1['cabeca'][1]); P2['mandibula'] = (girocab(rx=-22), O)
    return pisa(fisica([(0, P0), (4, P1), (11, P1), (17, P2), (24, P2)], 24, 30), dict(E=[(0, -.10), (1, -.10)], D=[(0, .17), (1, .17)]))
# ---------------------------------------------------------------- corrente
PASSADA, APOIO = .92, .60                            # metros por apoio; velocidade natural = PASSADA/(APOIO*2 s)
def rebocar(f, n=48):
    t = f/n; a = 2*np.pi*t; s, c = np.sin(a), np.cos(a); t2 = np.cos(2*a+.5); tranco = .5+.5*np.cos(2*a-.4)          # a carga atrasa e puxa o ombro a cada passo
    P = dict(quadril=(rot('x', 17+2*t2)@rot('z', 9*c)@rot('y', 4*s), (.02*s, .05, -.165-.020*t2)), coluna=(rot('x', 17+3*tranco)@rot('z', -6*c-7)@rot('y', -3*s), O), peito=(rot('x', 5)@rot('z', -7*c-11)@rot('y', -5), O))
    for l, fase in (('E', 0.), ('D', .5)):
        q = (t+fase) % 1
        if q < APOIO: y, z, g = PASSADA*(q/APOIO-.5), .105*sm(.66, 1, q/APOIO), 27*sm(.66, 1, q/APOIO)-12*sm(.16, 0, q/APOIO)
        else: k = (q-APOIO)/(1-APOIO); e = k*k*(3-2*k); y, z, g = PASSADA*(.5-e), .105*(1-k)+.07*np.sin(np.pi*k), 27*(1-k)**2+10*np.sin(np.pi*k)-12*k*k
        membro(P, B, 'quadril', ('coxa'+l, 'canela'+l, 'pe'+l), (.10+y, .065+z), g, -1)
    braco3(P, 'D', (-.30, .24+.012*tranco, .90+.008*t2), (-1, -.1, .5), ((.25, .75, -.62), (.8, -.1, .4)))
    P['bracoE'] = (rot('x', -20-24*c)@rot('y', 9), O); P['antebracoE'] = (rot('x', -26-14*c), O); P['maoE'] = (rot('x', -8*c), O)
    est = 15*np.exp(-((t-.57)*22)**2); rosto(P, -6+4*t2, 18+9*np.sin(a-.9)+est, 5*np.sin(a-.6), -22+7*np.sin(2*a-1), .10, 0, 8); garras(P, 14+5*s, 66); return P, O
# ---------------------------------------------------------------- jaula
def na_grade(ry=20., rx=0., boca=-20., ap=0., tor=0., r=0.):   # curvado, testa nas barras, dedos em volta delas
    P = corpo(rot('x', 30+r), (0, .475, -.20), rot('x', 20-r)@rot('y', tor*.5), rot('x', 6)@rot('y', tor*.5), (.02, .07), (.50, .07)); rosto(P, -8+rx, ry, 0, boca, .06, .0, 26)
    for l, s in (('E', 1), ('D', -1)): braco3(P, l, (s*.335, GRADE+.055, 1.16), (s*1., .15, -.55), ((-s*1., -.12, .16), (-s*.25, -1, 0)))
    return garras(P, 50+ap, 50+ap)
def grade(f, n=72):
    a = 2*np.pi*f/n; e = chave(f, [(0, 16), (18, 18), (24, 40), (40, 44), (44, 6), (47, -16), (62, -14), (n, 16)]); return na_grade(e, 3*np.sin(a), -20+11*np.sin(3*a-.4)+5*np.sin(5*a), 6*np.sin(2*a), 3*np.sin(a-.5), 1.3*np.sin(2*a)), O
def bater():
    G, _ = grade(0)
    def P_(q, dy, col, pei, y, z, x, boca, rx, ab, polo=(1, .3, -.2)):
        P = corpo(rot('x', q), (0, dy, -.17), rot('x', col), rot('x', pei), (.02, .07), (.50, .07)); rosto(P, rx, 8, 0, boca, .08, 0, 24)
        for l, s in (('E', 1), ('D', -1)): braco3(P, l, (s*x, y, z), (s*polo[0], *polo[1:]), ((-s*.25, -.25, 1), (0, -1, -.2)))
        return garras(P, ab, ab)
    R = P_(12, .52, -6, -10, GRADE+.50, 1.50, .36, -4, -10, -14); H = P_(32, .49, 24, 10, GRADE+.06, 1.42, .30, 14, -16, 6); V = P_(30, .505, 21, 8, GRADE+.07, 1.36, .31, 20, -22, 16)
    return barra(pisa(fisica([(0, G), (6.5, R), (8.5, R), (12, H), (14, H), (18, V), (22, V), (32, G), (35, G)], 33, 30), dict(E=[(0, .02), (1, .02)], D=[(0, .50), (1, .50)])))
def imovel(f, n=96):                                 # nada se mexe. quase nada.
    a = 2*np.pi*f/n; k = 0 if not 58 <= f <= 66 else (.6, 1, 1, .3, -.25, .1, .7, .15, 0)[f-58]; P = de_pe(1.1*np.sin(2*a), (10+2*k, 14+11*k, -6*k), -33); return P, O
# ---------------------------------------------------------------- menu: Espreita -> Mao -> Vira -> Recua -> Espreita, 20 s sem emenda
PALMO = (-.31, -.84, .305)                            # punho direito com a mao pousada; as pontas ficam uns 35 cm a frente dele
def curvo(dq=(0, .10, -.045), q=16, col=25, pei=23, vira=0., cab=(-16, 22, 0), punho=(-.29, -.66, .80), dedo=((0, -.25, -1), (0, 1, -.2)), ergue=0., ombro=0., polo=(-1, .35, .25), esq=(.40, -.24, .50), abre=(16, 14), olha=40):
    P = corpo(rot('x', q)@rot('z', vira*.15), dq, rot('x', col)@rot('z', vira*.35), rot('x', pei)@rot('z', vira*.5), (-.06, .07), (.30, .07)); rosto(P, cab[0]+20, *cab[1:], -30, .04, .0, olha)
    P['bracoD'] = (np.eye(3), (0, -.03*ombro, .035*ombro)); braco3(P, 'D', punho, polo, dedo); braco3(P, 'E', esq, (1, .5, .2), ((-.05, -.10, -1), (-.9, -.1, .1))); return garras(P, *abre)
def pousa(P, toque):                                  # cada dedo procura o chao: toque[j] = 0 no ar, 1 com a ponta encostada
    ax = np.cross(MAO['D'][1], PALMA['D']); M = matrizes(B, P); G = M[IX['maoD']]
    for j in range(5):
        a, b, c = (np.float64(x) for x in (B['dedo%dD1' % j][1], B['dedo%dD2' % j][1], B['dedo%dD2' % j][2])); f = 30 if j < 4 else 4; gs = np.arange(-90, 70, 3.)
        z = (G[:3, :3]@(a[:, None]+np.stack([gira(ax, g)@((b-a)+gira(ax, f)@(c-b)) for g in gs], 1)))[2]+G[2, 3]-.013; i = np.flatnonzero((z[:-1] > 0) & (z[1:] <= 0)); g = gs[i[0]]+3*z[i[0]]/(z[i[0]]-z[i[0]+1]) if len(i) else gs[np.argmin(abs(z))]; u, v = P['dedo%dD1' % j][0], P['dedo%dD2' % j][0]; livre = (G@np.r_[a+u@((b-a)+v@(c-b)), 1])[2]-.013; k = max(float(toque[j]), float(sm(.05, 0, livre))); Q = junta({'a': (u, O), 'b': (v, O)}, {'a': (gira(ax, g), O), 'b': (gira(ax, f), O)}, k); P['dedo%dD1' % j], P['dedo%dD2' % j] = Q['a'], Q['b']
    return P
CHAO = ((-.06, -.40, -.92), (0, .92, -.40))           # palma quase em pe: a mao fica armada sobre os dedos
def espreitar(**k): return curvo(**k)
def finca(P, k):                                      # a mao pousada nao escorrega: k=1 crava o punho em PALMO, seja qual for a mola do tronco
    if k <= 0: return P
    Q = braco3(dict(P), 'D', PALMO, (-1, .35, .25), CHAO); n = ('bracoD', 'antebracoD', 'maoD'); P.update(junta({x: P[x] for x in n}, {x: Q[x] for x in n}, float(k))); return P
def menu_poses():
    E = espreitar; R0 = E(); return dict(
        R0=R0,
        # espreita: a cabeca anda 40 graus em quatro segundos, engasga no meio, trava, e volta num tranco
        r1=E(cab=(-15, 23, 7)), r2=E(cab=(-14, 25, 19)), r3=E(cab=(-14, 26, 27)), r4=E(cab=(-12, 31, 42), vira=3), r5=E(cab=(-11, 35, 45), vira=3),
        # mao: recolhe (antecipacao), estica por cima, para no ar, cai o peso, e o corpo desce em cima dela
        a1=E(dq=(0, .15, -.035), q=12, col=20, pei=18, cab=(-20, 16, 4), punho=(-.26, -.50, 1.00), dedo=((0, -.1, -1), (0, 1, 0)), ombro=1, abre=(16, 34)),
        a2=E(dq=(0, .06, -.055), q=19, col=26, pei=24, vira=8, cab=(-20, 10, -4), punho=(-.33, -.90, .74), dedo=((0, -.8, -.6), (0, .3, -1)), ombro=.6, abre=(16, -16)),
        a3=E(dq=(0, .03, -.065), q=17, col=25, pei=23, vira=9, cab=(-21, 8, -6), punho=(-.31, -.86, .49), dedo=((-.03, -.62, -.78), (0, .78, -.62)), ombro=.2, abre=(16, -26)),
        a4=E(dq=(0, .02, -.07), q=17, col=25, pei=24, vira=9, cab=(-22, 8, -6), punho=(-.31, -.84, .365), dedo=CHAO, ombro=.3, abre=(16, -14)),
        b1=E(dq=(0, .0, -.10), q=20, col=27, pei=25, vira=10, cab=(-26, 18, -16), punho=PALMO, dedo=CHAO, ombro=1.1, abre=(18, 0)),
        b2=E(dq=(0, .01, -.09), q=18, col=26, pei=25, vira=9, cab=(-24, 24, -22), punho=PALMO, dedo=CHAO, ombro=.9, abre=(18, 0)),
        # vira: so a cabeca estala; tronco e quadril chegam depois
        v1=E(dq=(0, .01, -.09), q=18, col=26, pei=25, vira=9, cab=(-30, 0, 52), punho=PALMO, dedo=CHAO, ombro=1.1, abre=(26, 0)),
        v2=E(dq=(.02, .02, -.085), q=17, col=25, pei=23, vira=22, cab=(-28, -6, 44), punho=PALMO, dedo=CHAO, ombro=1.0, abre=(20, 0)),
        # recua: descola a mao, arrasta o peso para tras e volta a pose do comeco
        s1=E(dq=(.02, .05, -.08), q=16, col=25, pei=22, vira=20, cab=(-26, -2, 40), punho=(-.31, -.80, .40), dedo=((0, -.5, -.87), (0, .87, -.5)), ombro=1.2, abre=(20, 8)),
        s2=E(dq=(0, .15, -.035), q=13, col=21, pei=19, vira=10, cab=(-18, 8, 30), punho=(-.27, -.54, .92), dedo=((0, -.1, -1), (0, 1, 0)), ombro=1, abre=(18, 32)))
RESP = [(0, 0), (9, .15), (14, .9), (17, .8), (21, 1.25), (48, 1.2), (60, .55), (66, .6), (92, 0), (118, -.1), (122, .5), (125, .35), (130, 1.1), (150, 1.05), (164, .1), (180, 0)]   # puxa em dois trancos, segura, solta devagar
def folego(ps, ks, forca=1.):                         # entra por cima da pose: costela abre, ombro sobe, a cabeca compensa
    for f, (P, r) in enumerate(ps):
        b = chave(f, ks)*forca; M0 = matrizes(B, P)
        P['peito'] = (P['peito'][0]@rot('x', -2.6*b), P['peito'][1]); P['coluna'] = (P['coluna'][0]@rot('x', -1.2*b), P['coluna'][1]); P['cabeca'] = (P['cabeca'][0]@girocab(rx=2.6*b), P['cabeca'][1])
        for l in 'ED': w = M0[IX['mao'+l]]; p = lambda n: (M0[IX[n+l]]@np.r_[np.float64(B[n+l][1]), 1])[:3]; braco3(P, l, p('mao'), p('antebraco')-(p('braco')+p('mao'))/2, w[:3, :3].copy())
    return ps
def solta(ps, alvo, n=12):                            # os ultimos n quadros entregam exatamente a pose alvo
    N_ = len(ps)-1
    for f in range(N_-n, N_+1): k = (f-N_+n)/n; k = k*k*(3-2*k); ps[f] = (junta(ps[f][0], alvo[0], k), tuple(np.float64(ps[f][1])*(1-k)+np.float64(alvo[1])*k))
    return ps
def tique(ps, js, qs, g):                             # um dedo tem um espasmo
    for f, k in zip(qs, (.5, 1, .2, .7, 0)):
        for n in js: P = ps[f][0]; P[n] = (P[n][0]@gira(np.cross(MAO[n[5]][1], PALMA[n[5]]), g*k), P[n][1])
    return ps
_menu = {}
def menu_clip(nome):
    if not _menu:
        K = menu_poses(); pes = dict(E=[(0, -.06), (1, -.06)], D=[(0, .30), (1, .30)]); mola = lambda ks, n: fisica([(f, K[k]) for f, k in ks], n, 30)
        e = pisa(mola([(0, 'R0'), (22, 'R0'), (52, 'r1'), (84, 'r2'), (94, 'r2'), (97, 'r3'), (128, 'r4'), (130, 'r5'), (133, 'r4'), (158, 'r4'), (162, 'R0'), (180, 'R0')], 180), pes); ini = (e[0][0], e[0][1])
        e = solta(tique(tique(folego(e, RESP), ['dedo2D1', 'dedo2D2'], range(70, 75), 16), ['dedo1E1', 'dedo3E1'], range(141, 146), 14), ini)
        m = mola([(0, 'R0'), (8, 'R0'), (26, 'a1'), (38, 'a1'), (62, 'a2'), (84, 'a3'), (100, 'a3'), (106, 'a4'), (128, 'a4'), (134, 'b1'), (146, 'b1'), (158, 'b2'), (180, 'b2')], 180); m = pisa(m, pes)
        TOQUE = (112, 107, 116, 121, 129)             # quadro em que cada dedo encosta: o do meio primeiro, o polegar por ultimo
        folego(m, [(0, 0), (10, 0), (22, 1.2), (60, 1.1), (84, .9), (100, 1.1), (132, 1.0), (140, -.3), (180, 0)])
        for f, (P, r) in enumerate(m): pousa(finca(P, sm(116, 134, f)), [sm(q-4, q, f) for q in TOQUE])
        fim = lambda k: (lambda q: (pousa(finca(q[0], 1), [1]*5), q[1]))(pisa([(dict(K[k]), O)], pes)[0]); solta(m, fim('b2'))
        v = pisa(mola([(0, 'b2'), (17, 'b2'), (20, 'v1'), (44, 'v1'), (62, 'v2'), (90, 'v2')], 90), pes); folego(v, [(0, 0), (12, .3), (17, .9), (70, .85), (84, 0), (90, 0)])
        for P, r in v: pousa(finca(P, 1), [1]*5)
        solta(v, fim('v2'))
        c = pisa(mola([(0, 'v2'), (16, 'v2'), (30, 's1'), (38, 's1'), (62, 's2'), (92, 's2'), (120, 'R0'), (150, 'R0')], 150), pes); folego(c, [(0, 0), (20, .9), (60, 1.1), (96, .2), (150, 0)])
        LARGA = (20, 26, 23, 29, 17)
        for f, (P, r) in enumerate(c): pousa(finca(P, sm(34, 20, f)), [1-sm(q, q+6, f) for q in LARGA])
        solta(c, ini); veste(e, 30); L = [(P, r) for ps in (m, v[1:], c[1:]) for P, r in ps]; veste(L, 30, entra=e[0][0], sai=e[0][0]); _menu.update(MenuEspreita=e, MenuMao=L[:181], MenuVira=L[180:271], MenuRecua=L[270:])
    return _menu[nome]
# ---------------------------------------------------------------- vale para todos os clipes: chao, avental e corrente
ESTEIRA = dict(Andar=1.35, Correr=1.9, Quadrupede=1.9, Rebocar=PASSADA/(APOIO*2))   # o chao foge para tras nos clipes que andam no lugar (m/s)
def gira_ate(a, b): a, b = np.float64(a), np.float64(b); e = np.cross(a, b); s = ln(e); return np.eye(3) if s < 1e-9 else R_.from_rotvec(e/s*np.arctan2(s, a@b)).as_matrix()
def acima(ps, h=.013):                               # os bracos compridos demais nao atravessam o piso
    for P, r in ps:
        M = matrizes(B, P, r)
        for l in 'ED':
            z = min((M[IX['dedo%d%s%d' % (j, l, e)]]@np.r_[np.float64(B['dedo%d%s%d' % (j, l, e)][k]), 1])[2] for j in range(5) for e, k in ((1, 1), (2, 1), (2, 2))); z = min(z, (M[IX['mao'+l]]@np.r_[np.float64(B['mao'+l][1]), 1])[2]-.02)
            if z < h-.002: p = lambda n: (M[IX[n+l]]@np.r_[np.float64(B[n+l][1]), 1])[:3]; braco3(P, l, p('mao')+(0, 0, h-z)-np.float64(r), p('antebraco')-(p('braco')+p('mao'))/2, M[IX['mao'+l]][:3, :3].copy())
    return ps
def igual(a, b): return ln(np.float64(a[1])-np.float64(b[1])) < 1e-4 and all(np.abs(np.float64(a[0].get(n, (np.eye(3), O))[0])-b[0].get(n, (np.eye(3), O))[0]).max() < 2e-3 for n in {**a[0], **b[0]})
def veste(ps, fps, esteira=0., entra=None, sai=None):
    """acrescenta os ossos pano* e elo* a cada pose. Clipe que fecha em si mesmo sai fechado; entra/sai = pose de outro clipe com que este emenda"""
    n = len(ps)-1; laco = entra is None and n > 1 and igual(ps[0], ps[-1]); M = np.stack([matrizes(B, P, r) for P, r in ps]); el = ['elo%d' % (i+1) for i in range(ELO_N)]; an, qu = IX['antebracoD'], IX['quadril']; topo = np.float64(B['elo1'][1]); seg = ELO_P*ELOS/ELO_N; pn = list(PANO)
    fora = {k: np.float64((np.sin(a), -np.cos(a), 0)) for k, a in PANO.items()}; anc = np.einsum('fij,j->fi', M[:, an, :3, :3], topo)+M[:, an, :3, 3]; dt = 1/fps; sub = max(1, int(round(240/fps))); h = dt/sub; baixo = np.float64((0, 0, -1))
    def estica(a, b):                                # b fica a um elo de a, sem furar o piso
        e = b-a; e = e/(ln(e)+1e-9)*seg
        if a[2]+e[2] < .0085: z = np.clip(.0085-a[2], -seg, seg); e = np.r_[e[:2]/(ln(e[:2])+1e-9)*np.sqrt(max(seg*seg-z*z, 0)), z]
        return a+e
    def rasante(d, o, f, k):                         # agachado, o pano dobra e arrasta em vez de furar o piso
        d = d/ln(d); z = -max((M[f, IX['pano'+k]]@np.r_[np.float64(B['pano'+k][1]), 1])[2]-.03, .02)/.68
        if d[2] < z: h_ = d*(1, 1, 0)+o*(1, 1, 0)*.4; d = h_/(ln(h_)+1e-9)*np.sqrt(1-z*z)+np.r_[0, 0, z]
        return d
    def alvo(f, k):                                  # pende pelo peso, mas a coxa empurra
        G = M[f, qu, :3, :3]; o = G@fora[k]; d = .7*baixo+.3*(G@baixo); d = d/ln(d); m = [M[f, IX['coxa'+l], :3, :3]@un((np.float64(B['coxa'+l][2])-B['coxa'+l][1])[None])[0] for l in 'ED' if k in 'FT' or k == l]; falta = max(max(q@o for q in m)*.92+.03-d@o, 0) if k in 'FT' else max(max(q@o for q in m)*.6-d@o, 0); return rasante(d+o*falta, o, f, k)
    if entra: X = np.array([entra['_elo'][i] for i in range(ELO_N+1)]); D = {k: entra['_pano'][k].copy() for k in pn}
    else: X = anc[0]+np.arange(ELO_N+1)[:, None]*seg*np.float64((.02, .06, -1)); D = {k: alvo(0, k) for k in pn}
    V = np.zeros_like(X); W = {k: np.zeros(3) for k in pn}; hist = []; ordem = list(range(n+1)) if entra else [0]*int(2*fps)+list(range(n+1)); volta = 1
    if laco: ordem = list(range(n))*max(3, int(np.ceil(4*fps/n)))+[n]; volta = n
    ant = ordem[0]
    for q, f in enumerate(ordem):
        a0, a1 = anc[ant], anc[f]; ant = f if f < n or not laco else 0
        if laco and f == 0: a0 = anc[0] if q == 0 else anc[n-1]
        for s in range(sub if q else 1):
            V[:, 2] -= 9.8*h; V *= .9992; chao = X[:, 2] < .0135; V[chao, :2] += ((0, esteira)-V[chao, :2])*min(1, 9*h); Y = X+V*h; Y[0] = a0+(a1-a0)*(s+1)/sub
            for it in range(6):
                for i in range(ELO_N): e = Y[i+1]-Y[i]; L = ln(e)+1e-9; c = e*(1-seg/L); w0 = 0 if i == 0 else .5; Y[i] += c*w0; Y[i+1] -= c*(1-w0)
                Y[1:, 2] = np.maximum(Y[1:, 2], .0085)
            for i in range(ELO_N):                   # aperto final, do punho para a ponta: nenhum elo estica
                Y[i+1] = estica(Y[i], Y[i+1])
            V = np.clip((Y-X)/h, -9, 9); X = Y
            for k in pn: t = alvo(f, k); W[k] += ((t-D[k])*190-W[k]*8.5)*h; D[k] = D[k]+W[k]*h; o = M[f, qu, :3, :3]@fora[k]; g = t@o*.9-D[k]@o; D[k] = rasante(D[k]+o*max(g, 0)*(k in 'FT'), o, f, k)
        hist.append((X.copy(), {k: D[k].copy() for k in pn}))
    H_ = hist[-(n+1):]
    def corrige(X, a):                               # depois de misturar, os elos voltam ao comprimento
        Y = X.copy(); Y[0] = a
        for i in range(ELO_N): Y[i+1] = estica(Y[i], Y[i+1])
        return Y
    fim = None
    if laco: fim, m = hist[-(2*n+1):-n], max(3, n//3)
    if sai is not None: fim, m = [(sai['_elo'], sai['_pano'])]*(n+1), int(1.3*fps)
    if fim:
        for f in range(n-m, n+1): k = (f-n+m)/m; k = k*k*(3-2*k); H_[f] = (corrige(H_[f][0]*(1-k)+fim[f][0]*k, anc[f]), {q: un((H_[f][1][q]*(1-k)+fim[f][1][q]*k)[None])[0] for q in pn})
    for f, (P, r) in enumerate(ps):
        X, D = H_[f] if not (laco and f == n) else H_[0]; P['_elo'], P['_pano'] = X, D; Gp = M[f, an, :3, :3]
        for i, e in enumerate(el): G = gira_ate(Gp@baixo, un((X[i+1]-X[i])[None])[0])@Gp; P[e] = (Gp.T@G, O); Gp = G
        Gq = M[f, qu, :3, :3]
        for k in pn: P['pano'+k] = (Gq.T@gira_ate(Gq@baixo, D[k])@Gq, O)
    return ps
def pronto(nome, fps, ps):                           # do jeito que vai para o GLB
    if 'elo1' not in B or '_elo' in ps[0][0]: return ps
    ps = [(dict(P), r) for P, r in ps]; return veste(acima(ps), fps, ESTEIRA.get(nome, 0.))
CLIPES = [('ProtegerOlhos', 30, proteger), ('Incomodo', 30, incomodo), ('Rebocar', 24, lambda: [rebocar(f % 48) for f in range(49)]), ('Grade', 24, lambda: pisa([grade(f % 72) for f in range(73)], dict(E=[(0, .02), (1, .02)], D=[(0, .50), (1, .50)]))), ('BaterGrade', 30, bater), ('Imovel', 24, lambda: pisa([imovel(f % 96) for f in range(97)], dict(E=[(0, -.10), (1, -.10)], D=[(0, .17), (1, .17)])))]+[(n, 30, lambda n=n: menu_clip(n)) for n in ('MenuEspreita', 'MenuMao', 'MenuVira', 'MenuRecua')]
def confere(nome, ps):                               # sem tranco entre quadros, laco fechado, pes no chao, bracos que alcancam
    M = np.stack([matrizes(B, p, r) for p, r in ps]); passo_ = (0,)
    for n in B: R = M[:, IX[n], :3, :3]; g = np.degrees(np.arccos(np.clip((np.einsum('kij,kij->k', R[1:], R[:-1])-1)/2, -1, 1))); passo_ = max(passo_, (g.max()*(0 if n[:4] in ('dedo', 'pano') or n[:3] == 'elo' else 1), n, int(g.argmax())))
    pe = [min((M[k, IX['pe'+l]]@np.r_[A(*B['pe'+l][2]), 1])[2] for l in 'ED') for k in range(len(ps))]; m = [(M[:, IX['mao'+l]]@np.r_[A(*B['mao'+l][2]), 1])[:, :3] for l in 'ED']; laco = max(np.abs(M[0]-M[-1]).max(), 0)
    print('%-14s %d quadros  giro max/quadro %s  pe mais baixo %.3f..%.3f  palma E y %.2f..%.2f  palma D x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f  volta %.4f  falta %.3f' % (nome, len(ps), '%.0f %s@%d' % passo_, min(pe), max(pe), m[0][:, 1].min(), m[0][:, 1].max(), *(q for k in range(3) for q in (m[1][:, k].min(), m[1][:, k].max())), laco, braco3.falta)); return M, m
def acrescenta(entra, sai):
    j, b0 = ler(entra); b = bytearray(b0); nm = [j['nodes'][k]['name'] for k in j['skins'][0]['joints']]; assert nm == list(B), 'esqueleto diferente'; Y = np.float32([(1, 0, 0), (0, 0, 1), (0, -1, 0)])
    for n, k in zip(nm, j['skins'][0]['joints']): pai = B[n][0]; assert np.abs(np.float32(j['nodes'][k]['translation'])-Y@np.float32(np.subtract(B[n][1], B[pai][1] if pai else (0, 0, 0)))).max() < 1e-4, 'repouso diferente: '+n
    L = [(n, fps, pronto(n, fps, f()), 'LINEAR') for n, fps, f in CLIPES]; [confere(n, ps) for n, _, ps, _ in L]; tmp = sai+'.tmp'; c = Cena(); c.add('v', np.eye(3, dtype=np.float32), np.array([(0, 1, 2)]), 0, 'pele'); X_.pele(tmp, 'x', c, [np.eye(3, len(nm))], B, L); k, e = ler(tmp); Path(tmp).unlink()
    novos = {n for n, *_ in CLIPES}; velhos = [a['name'] for a in j['animations'] if a['name'] not in novos]; j['animations'] = [a for a in j['animations'] if a['name'] not in novos]; m = {}
    def leva(i):
        if i not in m:
            a = dict(k['accessors'][i]); v = k['bufferViews'][a['bufferView']]
            while len(b) % 4: b.append(0)
            j['bufferViews'].append(dict(buffer=0, byteOffset=len(b), byteLength=v['byteLength'])); b.extend(e[v['byteOffset']:v['byteOffset']+v['byteLength']]); a['bufferView'] = len(j['bufferViews'])-1; j['accessors'].append(a); m[i] = len(j['accessors'])-1
        return m[i]
    for a in k['animations']:
        for s in a['samplers']: s['input'], s['output'] = leva(s['input']), leva(s['output'])
        j['animations'].append(a)
    while len(b) % 4: b.append(0)
    j['buffers'][0]['byteLength'] = len(b); t = json.dumps(j).encode(); t += b' '*(-len(t) % 4); open(sai, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28+len(t)+len(b))+struct.pack('<II', len(t), 0x4E4F534A)+t+struct.pack('<II', len(b), 0x004E4942)+bytes(b))
    a, x = ler(entra); y, z = ler(sai); assert a['meshes'] == y['meshes'] and a['skins'] == y['skins'] and a['accessors'] == y['accessors'][:len(a['accessors'])] and z[:len(x)] == x and [q['name'] for q in y['animations']] == velhos+[n for n, *_ in CLIPES]; print(sai, [q['name'] for q in y['animations']])
def corpo_glb(arq):
    j, b = ler(arq); Y = np.float32([(1, 0, 0), (0, 0, 1), (0, -1, 0)]); o = []
    for p in j['meshes'][0]['primitives']:
        a = p['attributes']; V, N, C, J, w = (acc(j, b, a[k]) for k in ('POSITION', 'NORMAL', 'COLOR_0', 'JOINTS_0', 'WEIGHTS_0')); W = np.zeros((len(V), len(B)), np.float32); np.add.at(W, (np.arange(len(V))[:, None], J), w); o.append((V@Y, N@Y, C[:, :3]/65535., acc(j, b, p['indices']).reshape(-1, 3), W, j['materials'][p['material']]['name'].split('_')[-1]))
    return o
def previa(glb_, pasta, nome, quadros):
    corpo_ = corpo_glb(glb_); ps = next(pronto(n, q, f()) for n, q, f in CLIPES if n == nome); M, _ = confere(nome, ps); im = []; jaula = 'Grade' in nome
    for q in quadros:
        d = Cena(); d.add('Chao', np.float32([(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)]), np.array([(0, 1, 2), (0, 2, 3)]), srgb('34363b'), 'plastico'); fy = 9
        for V, N, C, F, W, m in corpo_: v, n = posar(V, N, W, M[q]); d.add('f', v, F, C, m if m in MATS else 'pele', n); fy = min(fy, v[(W[:, IX['cabeca']] > .5), 1].min(initial=9))
        if jaula: [d.add('b', *box_mesh((x, GRADE-.012, .83), (.012, .012, .83)), srgb('4a525c'), 'metal') for x in np.arange(-.6, .61, .13)]
        d.h = []; r = []
        for e, at in (((1.3, -3.4, 1.35), (0, -.1, 1.0)), ((-3.6, -.5, 1.3), (0, -.1, 1.0))): r.append(np.ascontiguousarray(tone(render(d, 300, 380, 5, e, at, 34, [(2, -3, 3, .3, 26, 26, 26), (-2.5, -1.5, 3, .3, 16, 18, 24)], sky=(.05, .05, .06, .1, .1, .12), depth=3), 1.4)))
        cv2.putText(r[0], '%s %d' % (nome, q), (8, 20), 0, .55, (255, 220, 60), 1); im.append(np.vstack(r)); print(q, 'rosto y %.3f' % fy)
    cv2.imwrite('%s/%s.png' % (pasta, nome), np.hstack(im)[..., ::-1])
if __name__ == '__main__':
    a = sys.argv
    if a[1] == 'confere':
        L = [menu_clip(n) for n in ('MenuEspreita', 'MenuMao', 'MenuVira', 'MenuRecua')]; Ms = [np.stack([matrizes(B, P, r) for P, r in p]) for p in L]
        for i, j in ((0, 0), (0, 1), (1, 2), (2, 3), (3, 0)): e = np.abs(Ms[i][-1]-Ms[j][0]).max(); print('emenda', i, j, '%.5f' % e); assert e < 1e-3
        pt = np.stack([[(M[IX['dedo%dD2' % j]]@np.r_[np.float64(B['dedo%dD2' % j][2]), 1])[:3] for j in range(5)] for M in Ms[2]]); print('dedos pousados z %.3f..%.3f, deslizam %.1f mm' % (pt[..., 2].min(), pt[..., 2].max(), 1000*np.ptp(pt, 0).max())); assert np.ptp(pt, 0).max() < .02
        el = np.stack([[(M[IX['elo%d' % ELO_N]]@np.r_[np.float64(B['elo%d' % ELO_N][2]), 1])[2]] for m in Ms for M in m]); print('ponta da corrente z %.3f..%.3f' % (el.min(), el.max())); assert el.min() > -.005
        for m in Ms: g = max(np.degrees(np.arccos(np.clip((np.einsum('kij,kij->k', m[1:, IX[n], :3, :3], m[:-1, IX[n], :3, :3])-1)/2, -1, 1))).max() for n in ('peE', 'peD', 'quadril', 'peito', 'bracoD')); print('maior giro por quadro (pe, tronco, braco) %.1f graus' % g); assert g < 12
    elif a[1] == 'previa': previa(a[2], a[3], a[4], [int(q) for q in a[5].split(',')])
    else: acrescenta(a[1], a[2])
