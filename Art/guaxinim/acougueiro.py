"""O Acougueiro: cego, cabeca embrulhada em papel de carne.  python3 acougueiro.py saida.glb qualidade"""
import sys
from guaxinim import *
import escultura as E
from esqueleto import matrizes, posar, membro
from exportar_fiscal import pele
ESC, FPS, VEL, NP, AP = 1.25, 30, 1.90, 21, .60     # escala no jogo, m/s da marcha, quadros do ciclo, fracao apoiada
OM, CO, PU = A(.355, .01, 1.55), A(.50, .05, 1.20), A(.535, -.07, .90)
def tronco(p):
    q = mir(p); d = ell(p, (0, -.075, 1.10), (.335, .315, .33)); d = smin(d, ell(p, (0, .01, 1.42), (.33, .225, .25)), .12); d = smin(d, ell(q, (.15, -.16, 1.40), (.155, .10, .11)), .06)      # barriga, peito, mamas caidas
    d = smin(d, ell(p, (0, .15, 1.50), (.24, .13, .19)), .10); d = smin(d, cone(p, (0, .03, 1.58), (0, -.045, 1.76), .15, .105), .08); d = smin(d, ell(q, (.24, .0, 1.02), (.12, .17, .10)), .06)     # corcunda, pescoco, pneu
    for z in (1.62, 1.665): d = d+.007*np.exp(-((p[..., 2]-z-.05*p[..., 1])/.007)**2)                                                                            # dobras da nuca
    return smin(d, ell(p, (0, .02, .86), (.255, .20, .16)), .08)
def braco(p):
    q = mir(p); d = sph(q, OM, .135); d = smin(d, path(q, [OM, OM*.5+CO*.5+A(.012, 0, 0), CO], [.118, .112, .078], .05), .06); d = smin(d, path(q, [CO, CO*.65+PU*.35, PU], [.08, .092, .052], .04), .04)
    m = PU+A(.004, -.02, -.075); d = smin(d, ell(q, m, (.036, .056, .058)), .03)
    for k in range(4):                              # dedos grossos fechados no cabo
        y = -.128+.030*k; a = A(.548, y, .80); d = smin(d, path(q, [a+A(0, 0, .018), a+A(.012, -.004, -.03), a+A(-.026, -.006, -.052), a+A(-.05, -.004, -.03)], [.0185, .018, .0165, .014], .006), .008)
    return smin(d, path(q, [(.51, -.12, .86), (.487, -.145, .825), (.492, -.135, .785)], [.02, .0175, .014], .006), .014)
def perna(p):
    q = mir(p); return path(q, [(.15, .01, .88), (.175, -.03, .66), (.185, -.035, .48)], [.16, .125, .10], .05)
def carne(p):
    k = .006+.07*sm(1.36, 1.50, p[..., 2]); d = smin(smin(tronco(p), braco(p), k), perna(p), .06); v = noise(p, 15); return d-.0022*noise(p, 34)-.0014*noise(p, 80)-.0035*np.exp(-(v/.05)**2)-.006*noise(p, 6)   # o braco so gruda no ombro
def bota(p):
    q = mir(p); d = path(q, [(.185, -.03, .47), (.188, .0, .28), (.19, .025, .12)], [.108, .098, .088], .03); d = smin(d, cone(q, (.19, .03, .075), (.197, -.17, .065), .082, .072), .05); d = smax(d, -(p[..., 2]-.0), .006); d = smax(d, p[..., 2]-.47, .008)
    d = d-.007*np.exp(-((p[..., 2]-.455)/.012)**2)-.006*(p[..., 2] < .035); return d+.0025*np.sin(p[..., 2]*95+noise(p, 9)*2)*sm(.14, .2, p[..., 2])*sm(.42, .34, p[..., 2])
def avental(p):
    b = smin(tronco(p), smax(cone(p, (0, -.03, 1.0), (0, -.05, .42), .335, .345), .40-p[..., 2], .02), .10); d = np.abs(b-.016-.014*np.sin(np.arctan2(p[..., 0], -p[..., 1])*13+noise(p, 4)*2.2)*sm(1.0, .55, p[..., 2]))-.0055; x = np.abs(p[..., 0])
    lar = np.where(p[..., 2] > 1.2, .165+.17*sm(1.42, 1.2, p[..., 2]), .335); d = smax(d, x-lar, .008); d = smax(d, p[..., 1]-.10, .01); d = smax(d, p[..., 2]-1.545, .008); return smax(d, .435+.02*np.sin(p[..., 0]*17)-p[..., 2], .006)
HC = A(0, -.095, 1.885)
def papel(p):                                      # pacote amassado: vincos em varias direcoes, buraco dos olhos afundado, boca sugada
    q = p-HC; m = mir(q); d = ell(q, (0, 0, 0), (.128, .148, .168)); d = smin(d, ell(q, (0, -.05, -.085), (.095, .095, .075)), .05); d = smin(d, cone(q, (0, .03, -.13), (0, .06, -.21), .10, .125), .04)
    d = smin(d, ell(q, (0, -.147, -.015), (.024, .032, .04)), .035); d = d+.026*np.exp(-(((m[..., 0]-.05)/.03)**2+((q[..., 2]-.028)/.026)**2))*(q[..., 1] < 0)
    an = np.arctan2(q[..., 0], q[..., 1]); topo = sm(.10, .19, q[..., 2]); d = smin(d, cone(q, (0, .015, .13), (0, .03, .20), .06, .03), .05); d = smin(d, smax(np.abs(cone(q, (0, .03, .195), (0, .035, .30), .03, .115+0))-.004, .2-q[..., 2], .004)+.016*np.sin(an*11)*sm(.2, .28, q[..., 2]), .012)
    v = sum(np.minimum(np.abs(noise(q@rot(e, g)+k, f))*2.2, 1)**.7*h for k, (e, g, f, h) in enumerate([('x', 20, 10, .017), ('y', 50, 17, .012), ('z', 35, 27, .008), ('x', 70, 48, .0045)])); d = d+.016-v*(1-.5*topo)+.004*np.sin(an*17)*topo
    b = (q-A(0, -.165, -.088)); r = np.sqrt((b[..., 0]/.034)**2+(b[..., 2]/.026)**2); d = d+.018*np.exp(-r**2*1.2)*(q[..., 1] < -.05); return smax(d, -ell(q, (0, -.175, -.088), (.0125, .05, .0105)), .004)
def talhe(*a): V, F = sculpt(*a); return V, F, normals(V, F)
def modelo(q_, rng=None):
    E.Q = q_; rng = rng or np.random.default_rng(4); c = Cena()
    V, F, N = talhe(carne, (-.66, -.44, .36), (.66, .34, 1.86), .0052); m = mir(V); cv = cavidade(V, F, normals(V, F)); k = mix(srgb('a99687'), srgb('8a6a60'), sm(-.6, 1, noise(V, 7)+.5*noise(V, 22))); k = mix(k, srgb('55465a'), np.exp(-(noise(V, 15)/.05)**2)*.6); k = mix(k, srgb('5a2a26'), sm(.0002, .003, cv)*.8); k = mix(k, srgb('6d6a4c'), sm(.5, 1.2, noise(V, 4))*.45); k = mix(k, srgb('5b1512'), sm(.78, .95, .75*noise(V, 85)+.45*np.exp(-((V[:, 2]-1.35)/.3)**2)*(V[:, 1] < 0))*.85)
    sangue = sm(1.12, .86, V[:, 2])*(m[:, 0] > .40); k = mix(k, srgb('4a0a0a'), np.clip(sangue*1.1+.4*noise(V, 24)*(sangue > .1), 0, .94)); k = mix(k, srgb('2b2a30')*1.1, (V[:, 2] < .92)*(m[:, 0] < .40)*1.); c.add('Corpo', V, F, k, 'pele', N)
    V, F, N = talhe(avental, (-.42, -.48, .40), (.42, .16, 1.60), .0042); n = noise(V, 5)+.5*noise(V, 13); k = mix(srgb('cfc6b4'), srgb('8d7f69'), sm(-.6, 1.2, noise(V, 8))); alvo = np.exp(-((V[:, 2]-1.0)/.30)**2-(V[:, 0]/.26)**2); fino = .55*noise(V, 22)+.4*noise(V, 48)+.25*noise(V, 95); s = sm(.46, .86, .66*alvo+.20*n+.30*fino+.22*noise(V*A(1, 1, .3), 40)); es = sm(.62, .74, .8*np.abs(noise(V*A(1, 1, .05), 44))+.32*alvo+.12*sm(1.05, .6, V[:, 2]))*(V[:, 2] < 1.05); go = sm(.60, .66, .75*noise(V, 62)+.35*alvo); k = mix(k, srgb('6b5a3e'), sm(.1, .9, noise(V, 3))*.5); k = mix(k, srgb('4b1210'), np.clip(s*.85+es*.8+go, 0, .93)); k = mix(k, srgb('1d0504'), sm(.5, .9, .7*alvo+.35*fino)*s*.8); c.add('Avental', V, F, k, 'tecido', N)
    V, F, N = talhe(bota, (-.32, -.30, -.01), (.32, .17, .50), .0042); k = mix(srgb('d8d4c6'), srgb('8f8a78'), sm(-.5, 1.1, noise(V, 10))); k = mix(k, srgb('4d0c0c'), sm(.34, .02, V[:, 2]+.10*noise(V, 13))*.9); k = mix(k, srgb('3a3a3a'), (V[:, 2] < .035)*1.); c.add('Botas', V, F, k, 'plastico', N)
    V, F, N = talhe(papel, HC-A(.17, .22, .24), HC+A(.17, .19, .33), .0026); q = V-HC; k = mix(srgb('a08765'), srgb('77603f'), sm(-.7, 1, noise(V, 12)+.4*noise(V, 60))); cv = cavidade(V, F, normals(V, F)); k = mix(k, srgb('4c361f'), sm(.0002, .0022, cv)*.8); k = mix(k, srgb('d9b98a'), sm(-.0002, -.002, cv)*.45)
    b = np.exp(-((q[:, 0]/.055)**2+((q[:, 2]+.10)/.06)**2))*(q[:, 1] < 0); esc = sm(-.02, -.16, q[:, 2])*(q[:, 1] < -.02)*np.clip(.6+noise(V*A(1, 1, .3), 30), 0, 1); ol = np.exp(-(((np.abs(q[:, 0])-.05)/.032)**2+((q[:, 2]-.022)/.032)**2))*(q[:, 1] < 0); k = mix(k, srgb('4d0b0a'), np.clip(b*1.3*(1+.5*noise(V, 34))+esc*.8*(1+.8*noise(V, 24))+ol*.8, 0, .95)); k = mix(k, 0*V+.004, (ell(q, (0, -.16, -.088), (.016, .06, .014)) < 0)*1.); c.add('Papel', V, F, k, 'papel', N)
    f = lambda d_: ray_(papel, d_)                  # barbante colado no papel
    vo = lambda ax: [f(un(rot(ax[0], ax[1])@A(np.sin(t), -np.cos(t), 0)))+0 for t in np.linspace(0, 2*np.pi, 60)]; cord = srgb('c9b48a'); L = [tube(vo(('x', 4)), .0042, 6), tube(vo(('x', -36)), .0042, 6), tube([f(un(A(0, -np.cos(t), np.sin(t)))) for t in np.linspace(-1.1, 1.35, 40)], .0042, 6)]
    no = f(un(A(0, -1, .07)))+A(0, -.006, 0); L += [tube([no, no+A(s*.03, -.014, .018), no+A(s*.052, -.01, .002), no+A(s*.03, -.006, -.01), no], .0036, 6) for s in (-1, 1)]+[tube([no, no+A(s*.014, -.012, -.03), no+A(s*.02, -.004, -.075)], .0034, 6) for s in (-1, 1)]; c.add('Barbante', *join(L), cord, 'tecido')
    s = -1; o = A(s*.517, -.085, .80)                # cutelo na direita (x<0): cabo ao longo de Y, lamina para baixo e para frente
    c.add('Cabo', *sculpt(lambda p: smin(box(p, o, (.014, .085, .019), .01), box(p, o+A(0, .085, 0), (.016, .012, .025), .008), .01), o-A(.05, .14, .06), o+A(.05, .14, .06), .0022), srgb('3a2416'), 'couro')
    def lamina(p): r = p-(o+A(0, -.265, -.045)); e = .0045*np.clip((r[..., 2]+.125)/.06, .12, 1); d = np.maximum(np.maximum(np.abs(r[..., 1])-.175, np.abs(r[..., 2])-.125+.02*np.abs(r[..., 1])/.175), np.abs(r[..., 0])-e); return smax(d, -np.hypot(r[..., 1]+.135, r[..., 2]-.085)+.016, .001)
    V, F, N = talhe(lamina, o+A(-.02, -.46, -.20), o+A(.02, -.07, .10), .0021); r = V-(o+A(0, -.265, -.045)); k = mix(srgb('8b8f94'), srgb('5a4a40'), sm(.2, 1.1, noise(V, 16))); k = mix(k, srgb('c9ced3'), sm(-.085, -.115, r[:, 2])*.7); k = mix(k, srgb('4a0808'), sm(.0, .9, noise(V, 11)+1.1*sm(.03, -.10, r[:, 2])-.35)*.92); c.add('Lamina', V, F, k, 'metal', N)
    s = 1; o = A(s*.517, -.085, .80); g = [o+A(0, .03, .0), o+A(0, .03, -.09), o+A(0, .03, -.17), o+A(0, -.005, -.235), o+A(0, -.075, -.25), o+A(0, -.125, -.205), o+A(0, -.13, -.15)]; c.add('Gancho', *tube(g, [.009, .009, .009, .0088, .0082, .006, .0012], 12), srgb('8d8f92'), 'metal'); c.add('CaboGancho', *sculpt(lambda p: cone(p, o+A(0, -.06, 0), o+A(0, .075, 0), .017, .017), o-A(.04, .1, .04), o+A(.04, .12, .04), .0025), srgb('4a2c18'), 'couro')
    return c
def ray_(f, d): t = np.linspace(.40, .02, 900, dtype=np.float32); v = f(HC+t[:, None]*A(*d)); return HC+A(*d)*(float(t[np.argmax(v < 0)])+.002)
O = (0, 0, 0); X_ = lambda a: (rot('x', a), O)
def ossos():
    B = dict(raiz=(None, O, (0, 0, .1)), quadril=('raiz', (0, .01, .90), (0, .0, 1.02)), coluna=('quadril', (0, .02, 1.08), (0, .02, 1.28)), peito=('coluna', (0, .04, 1.34), (0, .02, 1.60)), cabeca=('peito', (0, -.03, 1.70), (0, -.09, 1.95)))
    for s, n in ((1, 'E'), (-1, 'D')): J = lambda v: (s*float(v[0]), float(v[1]), float(v[2])); B['braco'+n] = ('peito', J(OM), J(CO)); B['antebraco'+n] = ('braco'+n, J(CO), J(PU)); B['mao'+n] = ('antebraco'+n, J(PU), J((.535, -.09, .78))); B['coxa'+n] = ('quadril', J((.15, .01, .86)), J((.183, -.035, .48))); B['canela'+n] = ('coxa'+n, J((.183, -.035, .48)), J((.19, .03, .10))); B['pe'+n] = ('canela'+n, J((.19, .03, .10)), J((.197, -.16, .04)))
    return B
def pesos(c, B):
    nm = list(B); ix = {n: i for i, n in enumerate(nm)}; o = []
    for nome, V, *_ in c.p:
        W = np.zeros((len(V), len(nm)), np.float32); m = mir(V); fixo = dict(Cabo='maoD', Lamina='maoD', Gancho='maoE', CaboGancho='maoE').get(nome)
        if fixo: W[:, ix[fixo]] = 1; o.append(W); continue
        if nome in ('Papel', 'Barbante'): k = sm(1.66, 1.74, V[:, 2]); W[:, ix['cabeca']] = k; W[:, ix['peito']] = 1-k; o.append(W); continue
        usa = dict(Avental=('quadril', 'coluna', 'peito', 'coxa'), Botas=('canela', 'pe')).get(nome, ('quadril', 'coluna', 'peito', 'braco', 'antebraco', 'mao', 'coxa', 'canela'))
        eb = np.minimum(path(m, [OM, CO], [.12, .08], .02), path(m, [CO, PU, A(.535, -.09, .78)], [.09, .06, .08], .02)); br = sm(.022, -.022, eb-tronco(V)) if nome == 'Corpo' else np.zeros(len(V))
        for n in nm:
            b = n[:-1] if n[-1] in 'ED' and n not in ('raiz',) else n
            if b not in usa: continue
            s = {'E': 1, 'D': -1}[n[-1]] if b != n else 0; w = np.maximum(cone(V, B[n][1], B[n][2], 0, 0), .01)**-4.
            if s: w = w*(sm(-.03, .05, V[:, 0]*s) if b in ('coxa',) else V[:, 0]*s > 0)
            w = w*(br if b in ('braco', 'antebraco', 'mao') else 1-br)
            if b == 'coxa' and nome == 'Avental': w = w*.5*sm(.92, .6, V[:, 2])
            W[:, ix[n]] = w
        W[W.sum(1) < 1e-9, ix['peito']] = 1; t = np.sort(W, 1)[:, -4][:, None]; W[W < t] = 0; o.append(W/W.sum(1, keepdims=True))
    return o
def pes(P, B, e=(0, .10), d=(0, .10), be=0, bd=0): membro(P, B, 'quadril', ('coxaE', 'canelaE', 'peE'), (e[0]+.03, e[1]), be); membro(P, B, 'quadril', ('coxaD', 'canelaD', 'peD'), (d[0]+.03, d[1]), bd)
def base(B, r=0, s=0): P = dict(quadril=(rot('y', 1.5*s), (.02*s, 0, -.02+.004*r)), coluna=X_(3+1.2*r), peito=X_(4-1.5*r), cabeca=X_(4+r), bracoE=(rot('x', 4)@rot('y', -7), O), bracoD=(rot('x', 4)@rot('y', 7), O), antebracoE=X_(-14), antebracoD=X_(-14)); return P
def andar(B, f):
    """cego e manco: a perna direita vem arrastada, o gancho varre a frente como bengala, a cabeca vai de ouvido e estala fora do ritmo"""
    t = f/NP; w = 2*np.pi*t; c, s = np.cos(w), np.sin(w); L = VEL/ESC*NP/FPS*AP/2; P = base(B); cai = .5+.5*np.cos(w-3.9); puxa = np.exp(-((t-.80)*7)**2)             # cai sobre a perna ruim, depois puxa o peso de volta
    P['quadril'] = (rot('x', 9+5*puxa)@rot('y', 4-12*cai)@rot('z', -9*c), (-.02-.05*cai, 0, -.115-.045*cai+.03*puxa)); P['coluna'] = (rot('x', 13+5*puxa)@rot('y', 9*cai)@rot('z', 6*c), O); P['peito'] = (rot('x', 11)@rot('y', 7*cai)@rot('z', 9*c), O)
    est = 26*np.exp(-((t-.33)*22)**2)-17*np.exp(-((t-.41)*22)**2); P['cabeca'] = (rot('z', 30+est)@rot('y', -24-est*.6)@rot('x', -16+3*np.sin(3*w)), O)
    k = t/AP
    if k < 1: ye, ze, be = L*(2*k-1), 0, np.interp(k, [0, .12, .7, 1], [-10, 0, 0, 26])
    else: k = (t-AP)/(1-AP); e = k*k*(3-2*k); ye, ze, be = L*(1-2*e), .13*np.sin(np.pi*k), np.interp(k, [0, .45, 1], [26, 12, -10])
    q = (t+.5) % 1; k = q/AP
    if k < 1: yd, bd = L*(2*k-1), np.interp(k, [0, .3, 1], [6, 0, 30])
    else: k = (q-AP)/(1-AP); e = k**2.2/(k**2.2+(1-k)**1.3+1e-9); yd, bd = L*(1-2*e), np.interp(k, [0, .3, .9, 1], [30, 40, 34, 6])                              # nunca sai do chao: vem raspando o bico da bota
    pes(P, B, (ye, .10+ze+max(0, .13*np.sin(np.radians(be)))), (yd, .10+.135*np.sin(np.radians(bd))), be, bd)
    v = np.sin(w*.5*2+.6); P['bracoE'] = (rot('z', 26*v)@rot('x', -66+5*np.cos(2*w))@rot('y', -8), O); P['antebracoE'] = X_(-20+9*np.cos(w)); P['maoE'] = (rot('z', 16*np.sin(w-.5)), O); P['bracoD'] = (rot('x', 13-7*c)@rot('y', 15-5*cai), O); P['antebracoD'] = X_(-5); P['maoD'] = X_(12+5*s); return P, O
def trabalhar(B, f, n=54):                          # corta no ritmo do assobio, a cabeca danca
    w = 2*np.pi*f/n; P = base(B, np.sin(2*w), np.sin(w)); g = f % 27; k = np.interp(g, [0, 11, 14, 18, 27], [0, 1, -.35, -.2, 0]); P['coluna'] = X_(12-5*k); P['peito'] = (rot('x', 9-7*k)@rot('z', 9*k), O); P['cabeca'] = (rot('x', 13)@rot('y', 9*np.sin(w)), O); P['bracoD'] = (rot('x', -52-62*k)@rot('y', 4), O); P['antebracoD'] = X_(-46-26*k); P['maoD'] = X_(-16*k); P['bracoE'] = (rot('x', -50)@rot('y', 6), O); P['antebracoE'] = X_(-42); pes(P, B); return P, O
def escutar(B, f, n=60):                            # tudo para; so a cabeca procura, aos estalos
    P = base(B, .5*np.sin(2*np.pi*f/n)); o = np.interp(f, [0, 2, 20, 22, 40, 42, 57, n], [0, 34, 34, -30, -30, 16, 16, 0]); P['coluna'] = X_(2); P['peito'] = (rot('x', 1)@rot('z', o*.25), O); P['cabeca'] = (rot('z', o*.7)@rot('y', o*.8)@rot('x', -7), O); P['bracoD'] = (rot('x', -58)@rot('y', 10), O); P['antebracoD'] = X_(-62); P['bracoE'] = (rot('x', -26)@rot('y', -14), O); P['antebracoE'] = X_(-52); pes(P, B); return P, O
def tatear(B, f, n=64):                             # varre o ar com o gancho, fungando
    w = 2*np.pi*f/n; s = np.sin(w); P = base(B, np.sin(4*w), s); P['quadril'] = (rot('x', 7), (.03*s, 0, -.07)); P['coluna'] = (rot('x', 17)@rot('z', 12*s), O); P['peito'] = (rot('x', 13)@rot('z', 20*s), O); P['cabeca'] = (rot('x', -20+3.5*np.sin(8*w))@rot('z', 22*np.sin(w-.7))@rot('y', 12*s), O); P['bracoE'] = (rot('z', 30*s)@rot('x', -72)@rot('y', -10), O); P['antebracoE'] = X_(-22+10*np.cos(w)); P['bracoD'] = (rot('x', -30)@rot('y', 12), O); P['antebracoD'] = X_(-66); pes(P, B, (-.08, .10), (.10, .10)); return P, O
def golpe(B, f, n=50):                              # .6 s erguendo, 4 quadros descendo, o cutelo fica preso no chao
    a = np.interp(f, [0, 12, 18, 21, n], [0, 1, 1.08, 0, 0]); b = np.interp(f, [0, 18, 21, 33, n], [0, 0, 1, .92, 0]); e = 1-min(1, a+b); P = base(B); P['quadril'] = (rot('x', -5*a+20*b)@rot('z', 12*a-10*b), (0, .04*a-.12*b, -.03-.15*b)); P['coluna'] = (rot('x', 3-15*a+28*b)@rot('z', 14*a-12*b), O); P['peito'] = (rot('x', 4-15*a+24*b)@rot('z', 16*a-16*b), O); P['cabeca'] = (rot('x', 4+6*a-30*b)@rot('y', 14*a), O)
    P['bracoD'] = (rot('x', 4*e-168*a-66*b)@rot('y', 7), O); P['antebracoD'] = X_(-14*e-58*a-6*b); P['maoD'] = X_(-24*a+20*b); P['bracoE'] = (rot('x', -30*a+24*b)@rot('y', -18), O); P['antebracoE'] = X_(-46); pes(P, B, (-.10*a-.24*b, .10), (.06, .10+.02*b), 0, 12*b); return P, O
def clipes(B): laco = lambda g, n: [g(B, k % n) for k in range(n+1)]; return [('Andar', FPS, laco(andar, NP), 'LINEAR'), ('Trabalhar', FPS, laco(trabalhar, 54), 'LINEAR'), ('Escutar', FPS, laco(escutar, 60), 'LINEAR'), ('Tatear', FPS, laco(tatear, 64), 'LINEAR'), ('Golpe', FPS, [golpe(B, f) for f in range(51)], 'LINEAR')]
if __name__ == '__main__': c = modelo(float(sys.argv[2])); B = ossos(); pele(sys.argv[1], 'Acougueiro', c, pesos(c, B), B, clipes(B))
