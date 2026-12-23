"""Clipes que faltavam ao Fiscal: luz na cara, arrastar pela corrente e a visita na jaula.
python3 fiscal_clipes.py Fiscal.glb saida.glb           acrescenta ao GLB (malha, pele e clipes antigos ficam byte a byte)
python3 fiscal_clipes.py previa Fiscal.glb pasta Clipe quadro,quadro,..."""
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
    P = corpo(rot('x', 30+r), (0, .355, -.20), rot('x', 20-r)@rot('y', tor*.5), rot('x', 6)@rot('y', tor*.5), (.02, .07), (.50, .07)); rosto(P, -8+rx, ry, 0, boca, .06, .0, 26)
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
    R = P_(12, .40, -6, -10, GRADE+.50, 1.50, .36, -4, -10, -14); H = P_(32, .37, 24, 10, GRADE+.06, 1.42, .30, 14, -16, 6); V = P_(30, .385, 21, 8, GRADE+.07, 1.36, .31, 20, -22, 16)
    return barra(pisa(fisica([(0, G), (6.5, R), (8.5, R), (12, H), (14, H), (18, V), (22, V), (32, G), (35, G)], 33, 30), dict(E=[(0, .02), (1, .02)], D=[(0, .50), (1, .50)])))
def imovel(f, n=96):                                 # nada se mexe. quase nada.
    a = 2*np.pi*f/n; k = 0 if not 58 <= f <= 66 else (.6, 1, 1, .3, -.25, .1, .7, .15, 0)[f-58]; P = de_pe(1.1*np.sin(2*a), (10+2*k, 14+11*k, -6*k), -33); return P, O
CLIPES = [('ProtegerOlhos', 30, proteger), ('Incomodo', 30, incomodo), ('Rebocar', 24, lambda: [rebocar(f % 48) for f in range(49)]), ('Grade', 24, lambda: pisa([grade(f % 72) for f in range(73)], dict(E=[(0, .02), (1, .02)], D=[(0, .50), (1, .50)]))), ('BaterGrade', 30, bater), ('Imovel', 24, lambda: pisa([imovel(f % 96) for f in range(97)], dict(E=[(0, -.10), (1, -.10)], D=[(0, .17), (1, .17)])))]
def confere(nome, ps):                               # sem tranco entre quadros, laco fechado, pes no chao, bracos que alcancam
    M = np.stack([matrizes(B, p, r) for p, r in ps]); passo_ = (0,)
    for n in B: R = M[:, IX[n], :3, :3]; g = np.degrees(np.arccos(np.clip((np.einsum('kij,kij->k', R[1:], R[:-1])-1)/2, -1, 1))); passo_ = max(passo_, (g.max()*(0 if n.startswith('dedo') else 1), n, int(g.argmax())))
    pe = [min((M[k, IX['pe'+l]]@np.r_[A(*B['pe'+l][2]), 1])[2] for l in 'ED') for k in range(len(ps))]; m = [(M[:, IX['mao'+l]]@np.r_[A(*B['mao'+l][2]), 1])[:, :3] for l in 'ED']; laco = max(np.abs(M[0]-M[-1]).max(), 0)
    print('%-14s %d quadros  giro max/quadro %s  pe mais baixo %.3f..%.3f  palma E y %.2f..%.2f  palma D x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f  volta %.4f  falta %.3f' % (nome, len(ps), '%.0f %s@%d' % passo_, min(pe), max(pe), m[0][:, 1].min(), m[0][:, 1].max(), *(q for k in range(3) for q in (m[1][:, k].min(), m[1][:, k].max())), laco, braco3.falta)); return M, m
def acrescenta(entra, sai):
    j, b0 = ler(entra); b = bytearray(b0); nm = [j['nodes'][k]['name'] for k in j['skins'][0]['joints']]; assert nm == list(B), 'esqueleto diferente'; Y = np.float32([(1, 0, 0), (0, 0, 1), (0, -1, 0)])
    for n, k in zip(nm, j['skins'][0]['joints']): pai = B[n][0]; assert np.abs(np.float32(j['nodes'][k]['translation'])-Y@np.float32(np.subtract(B[n][1], B[pai][1] if pai else (0, 0, 0)))).max() < 1e-4, 'repouso diferente: '+n
    L = [(n, fps, f(), 'LINEAR') for n, fps, f in CLIPES]; [confere(n, ps) for n, _, ps, _ in L]; tmp = sai+'.tmp'; c = Cena(); c.add('v', np.eye(3, dtype=np.float32), np.array([(0, 1, 2)]), 0, 'pele'); X_.pele(tmp, 'x', c, [np.eye(3, len(nm))], B, L); k, e = ler(tmp); Path(tmp).unlink()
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
    corpo_ = corpo_glb(glb_); ps = next(f for n, _, f in CLIPES if n == nome)(); M, _ = confere(nome, ps); im = []; jaula = 'Grade' in nome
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
    if a[1] == 'previa': previa(a[2], a[3], a[4], [int(q) for q in a[5].split(',')])
    else: acrescenta(a[1], a[2])
