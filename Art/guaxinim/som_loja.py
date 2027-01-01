"""Sons da loja, sintese fisica (sem amostras de terceiros).  python3 som_loja.py pasta [prefixo]
Laços sao montados em buffer circular (eventos, filtros e sala dao a volta), por isso nao precisam de emenda."""
import numpy as np, os, sys, wave, zlib
from scipy.signal import butter, sosfilt, fftconvolve, lfilter
SR = 44100; r = None; SONS = []; pi2 = 2*np.pi
T_ = lambda s: np.arange(int(round(SR*s)))/SR
ruido = lambda s: r.normal(size=int(round(SR*s)))
U = lambda a, b: r.uniform(a, b)

def som(nome, n=0, laco=False, cauda=False, pico=.82):      # n variacoes; cauda=True guarda o silencio do fim
    def d(f): SONS.extend([(nome+(str(i) if n else ''), f, i, laco, cauda, pico) for i in (range(1, n+1) if n else [0])]); return f
    return d
def filtro(x, a, b, volta=False, o=2):                      # a=None passa-baixa, b=None passa-alta
    s = butter(o, b if a is None else a if b is None else [a, b], 'low' if a is None else 'high' if b is None else 'band', fs=SR, output='sos')
    return sosfilt(s, np.tile(x, 2))[len(x):] if volta else sosfilt(s, x)
def poe(x, em, y, g=1., volta=False):
    i = int(em*SR)
    if volta: np.add.at(x, (i+np.arange(len(y))) % len(x), y*g)
    elif i < len(x): k = min(len(y), len(x)-i); x[i:i+k] += y[:k]*g
def sala(x, umido=.25, rt=.45, brilho=5000, volta=False):   # loja: reflexoes de prateleira + cauda de ruido que escurece
    q = np.random.default_rng(77); m = int(SR*rt*1.3); t = np.arange(m)/SR; ir = np.zeros(m)
    for d in (.0067, .0113, .0171, .0237, .0311, .0432): ir[int(d*SR)] += q.choice([-1, 1])*np.exp(-d*30)*9
    c = q.normal(size=m)*np.exp(-6.9*t/rt)*np.clip(t/.012, 0, 1)
    ir += filtro(c, 180, 1400)+filtro(c, 1400, brilho)*np.exp(-5*t/rt); ir /= np.sqrt((ir**2).sum())
    if volta: k = -(-m//len(x))+1; return x+umido*fftconvolve(np.tile(x, k), ir)[(k-1)*len(x):k*len(x)]
    y = umido*fftconvolve(x, ir); y[:len(x)] += x; return y
def modos(fs, taus, amps, contato=1., dur=None):            # corpo: senoides amortecidas; contato (ms) = maciez da batida
    fs, taus, amps = (np.atleast_1d(np.asarray(v, float)) for v in (fs, taus, amps)); t = T_(dur or min(3, taus.max()*7))
    y = sum(a*np.sin(pi2*f*t)*np.exp(-t/k) for f, k, a in zip(fs, taus, np.broadcast_to(amps, fs.shape)) if f < 17000)
    h = np.hanning(max(3, int(contato*SR/1000)+2)); return np.convolve(y, h/h.sum())[:len(t)]
def casca(f0, n, espalha, tau, contato, cai=.7, sobe=.55):  # n modos inarmonicos: agudos morrem antes
    f = f0*(1+np.arange(n)*espalha*r.uniform(.75, 1.25, n))*r.uniform(.98, 1.02, n)
    return modos(f, tau*(f0/f)**sobe*r.uniform(.7, 1.3, n), r.uniform(.4, 1, n)*(f0/f)**cai, contato)
def golpe(f1, f0, tau, dur=.4): t = T_(dur); return np.sin(pi2*(f0*t+(f1-f0)*.018*(1-np.exp(-t/.018))))*np.exp(-t/tau)*np.clip(t/.0015, 0, 1)
def sopro(dur, a, b, ata, tau): t = T_(dur); return filtro(ruido(dur), a, b)*np.clip(t/ata, 0, 1)*np.exp(-np.maximum(t-ata, 0)/tau)
def crepita(dur, taxa, a, b, tau=.0012, lei=2.2):           # estalinhos de Poisson; taxa pode ser vetor (Hz)
    n = int(round(SR*dur)); e = (r.random(n) < np.asarray(taxa)/SR)*np.minimum(r.pareto(lei, n)+.2, 6)*r.choice([-1, 1], n)
    return filtro(fftconvolve(e, ruido(tau*6)*np.exp(-T_(tau*6)/tau))[:n], a, b)
def adere(taxa, corpo, irreg=.12):                          # atrito adere-solta: trem de pulsos irregular tocando um corpo
    e = np.zeros(len(taxa)); i = 0.
    while i < len(e): e[int(i)] = U(.4, 1); i += SR/max(taxa[int(i)], 4)*max(.2, 1+irreg*r.normal())
    return fftconvolve(e, corpo)[:len(e)]
def varre(x, fc, q):                                        # passa-banda SVF com centro que anda
    g = np.tan(np.pi*np.clip(np.broadcast_to(fc, x.shape), 20, 17000)/SR); k = 1/q; a1 = 1/(1+g*(g+k)); a2 = g*a1; a3 = g*a2; y = np.empty(len(x)); c1 = c2 = 0.
    for i, (v, p, s, u) in enumerate(zip(x.tolist(), a1.tolist(), a2.tolist(), a3.tolist())):
        v3 = v-c2; v1 = p*c1+s*v3; v2 = c2+s*c1+u*v3; c1 = 2*v1-c1; c2 = 2*v2-c2; y[i] = k*v1
    return y
lento = lambda n, hz: (lambda y: y/(np.abs(y).max()+1e-9))(np.interp(np.arange(n)/SR, np.arange(0, n/SR+2/hz, 1/hz), r.normal(size=len(np.arange(0, n/SR+2/hz, 1/hz)))))
def voz(f0, amp, forms, ar=.25, rouco=0., cai=.9):          # fonte glotal aditiva + sopro -> formantes que andam
    n = len(f0); f = f0*(1+.012*lento(n, 40)+.02*lento(n, 9)); p = pi2*np.cumsum(f)/SR
    g = sum(np.sin(h*p+.3*h)*h**-cai*(h*f < 15000) for h in range(1, int(min(45, 15000/f.min()))+1))
    if rouco: g *= 1-rouco*(.5+.5*np.sign(np.sin(p/2+1.5*lento(n, 60))))*(.6+.4*lento(n, 90))
    x = (g/np.std(g)*(1-ar)+filtro(r.normal(size=n), 500, 9000)*ar*(1+.5*np.sin(p)))*amp
    return sum(varre(x, c, q)*a for c, q, a in forms)
curva = lambda n, ps, vs: np.interp(np.linspace(0, 1, n), ps, vs)
def longe(x, corte=1700, rt=1.5, umido=1.1, seco=.35):      # do outro lado da loja: seco abafado, sala grande
    y = sala(x, umido/seco, rt, 2600)*seco; return filtro(y, 90, corte, o=1)

# ---------- 1 passos ----------
@som('PassoPiso', 4)
def _(i):
    x = np.zeros(int(.5*SR)); f = U(105, 150)
    poe(x, .002, golpe(f*1.5, f, U(.016, .024)), .8); poe(x, .003, sopro(.12, 220, U(900, 1500), .004, U(.014, .022)), .75)
    poe(x, U(.025, .05), sopro(.1, 300, 1700, .008, .015), U(.15, .35))                                                      # calcanhar assenta
    for _ in range(r.integers(2, 5)): poe(x, U(.0, .022), modos([U(2300, 3200), U(4100, 5600)], [.004, .0025], [1, .6], .3), U(.10, .28))   # unhas
    if i == 3: n = int(.05*SR); poe(x, .04, modos([1], [1], [0], 1, .05)[:n]+np.sin(pi2*np.cumsum(curva(n, [0, 1], [1500, 1950]))/SR)*np.hanning(n), .05)      # borracha do piso
    return sala(x, .16, .32)
@som('PassoGrade', 3)
def _(i):
    x = np.zeros(int(.9*SR)); f = (410, 355, 470)[i-1]; g = [casca(f*k, 13, .52, .11, .5, .4) for k in (1, 1.13, .91)]
    poe(x, .002, golpe(150, 95, .02), .9); poe(x, .003, g[0], .55); poe(x, .003, sopro(.08, 300, 1500, .004, .014), .5)
    em = .02
    for k in range(4+i): em += U(.012, .038); poe(x, em, g[1+k % 2], .32*.68**k)                                              # barras batendo no apoio
    return sala(x, .2, .4)

# ---------- 2 impactos ----------
def quica(x, em, faz, n, vao, resto=.62, g=1.):
    for k in range(n): poe(x, em, faz(k), g*resto**k); em += vao*resto**k*U(.85, 1.15)
@som('ImpLata', 3)
def _(i):
    F = (.35, .65, 1.)[i-1]; x = np.zeros(int(1.6*SR)); f0 = U(720, 980)
    f = f0*np.array([1, 1.52, 2.13, 2.71, 3.44, 4.02, 5.13, 6.4]); A = np.array([.7, 1, .8, .7, .5, .45, .3, .25])
    def lata(k): return modos(f*r.uniform(.995, 1.005, 8), (.018+.05*F)*(f0/f)**.6*r.uniform(.8, 1.2, 8), A*r.uniform(.4, 1, 8)*(f0/f)**(.9-.7*F), 1.1-.8*F)
    quica(x, .002, lata, (2, 3, 6)[i-1], (.07, .12, .19)[i-1], .6)
    poe(x, .002, golpe(330, 210, .014), .4); poe(x, .002, sopro(.1, 900, 3000+4500*F, .0008, .006+.008*F), .5*F+.15)
    if i == 3: poe(x, .012, crepita(.09, 260, 1200, 6000), .5)                                                               # amassa
    return sala(x, .22, .45)
@som('ImpCaixa', 3)
def _(i):
    F = (.35, .65, 1.)[i-1]; x = np.zeros(int(1.2*SR)); f = np.array([1, 1.37, 1.9, 2.6, 3.3])*(185, 140, 98)[i-1]
    poe(x, .002, modos(f, [.02, .018, .014, .010, .008], [1, .8, .55, .4, .3], 4-2.5*F), 1.6); poe(x, .002, sopro(.18, 180, 900+1900*F, .002, .014+.014*F), 1.1)
    poe(x, .006, crepita(.12+.12*F, 350*np.exp(-np.linspace(0, 4, int(round(SR*(.12+.12*F))))), 500, 3200, .0018), .35+.3*F)                                    # papelao cedendo
    for k in range(i): poe(x, .05+.07*k+U(0, .03), modos(f*1.25, [.02]*5, [.8, .6, .4, .3, .1], 3), (.35, .3, .2)[k]); poe(x, .06+.07*k, sopro(.08, 300, 1800, .006, .015), .16)
    return sala(x, .18, .38)
@som('ImpVidro', 2)
def _(i):
    x = np.zeros(int(2.4*SR)); poe(x, .002, golpe(420, 260, .014), .6); poe(x, .002, sopro(.2, 1800, 14000, .0006, .02), .9)
    poe(x, .002, casca(1150 if i == 1 else 820, 14, .37, .045, .15, .15), .5)
    for k in range(75 if i == 1 else 55):                                                                                    # cacos: caem, quicam, assentam
        em = .015+r.exponential(.16 if i == 1 else .22); f = np.exp(U(np.log(2300), np.log(9500))); tau = U(.006, .035)*(4000/f)**.4
        c = modos(f*np.array([1, U(1.4, 1.8), U(2.1, 2.9)]), tau*np.array([1, .7, .5]), [1, .6, .35], .12); g = .75*np.exp(-em*2.2)*U(.25, 1)
        for b in range(r.integers(1, 4)): poe(x, em, c, g*.5**b); em += U(.02, .07)*.6**b
    if i == 2:                                                                                                                # garrafa cheia: liquido espirra
        poe(x, .02, sopro(.7, 500, 4200, .03, .14), .5)
        for _ in range(26): n = int(U(.01, .03)*SR); poe(x, .05+r.exponential(.18), np.sin(pi2*np.cumsum(np.linspace(1, U(1.3, 1.9), n)*U(500, 1500))/SR)*np.hanning(n), U(.04, .16))
    return sala(x, .25, .5, 7000)
@som('ImpSaco', 2)
def _(i):
    x = np.zeros(int(1.1*SR)); n = int(round(.45*SR))
    if i == 1:                                                                                                                # salgadinho: plastico metalizado, ar
        poe(x, .002, golpe(170, 120, .02), .8); poe(x, .002, sopro(.15, 300, 2500, .003, .02), .7)
        poe(x, .004, crepita(.45, 1500*np.exp(-np.linspace(0, 5, n)), 2200, 9000, .0007), 1.2); poe(x, .01, crepita(.3, 200, 700, 2500, .002)*np.exp(-T_(.3)*14), .5)
    else:                                                                                                                     # arroz 5 kg: pesado, graos correndo
        poe(x, .002, golpe(105, 58, .05), 1.5); poe(x, .003, sopro(.2, 120, 700, .006, .035), .9)
        poe(x, .02, crepita(.45, 5000*curva(n, [0, .15, 1], [.4, 1, 0])**1.5, 2600, 7500, .0005, 4), .8)
    return sala(x, .15, .35)
def grade_carrinho(f0=230): return casca(f0, 30, .42, .22, .22, .05, .6)
@som('ImpCarrinho', 2)
def _(i):
    x = np.zeros(int((1.2, 2.2)[i-1]*SR)); F = (.5, 1)[i-1]; c = [grade_carrinho(k) for k in (230, 262, 311)]
    poe(x, .002, golpe(160, 80, .03+.03*F), 1.2*F); poe(x, .002, c[0], .6); poe(x, .002, sopro(.12, 700, 6000, .0008, .012), .4+.4*F)
    em = .01
    for k in range((7, 24)[i-1]): em += U(.008, .05)*(1+k*.04); poe(x, em, c[k % 3], .38*F*(.8, .9)[i-1]**k*U(.5, 1))          # arames chacoalhando
    if i == 2: poe(x, .16, golpe(130, 70, .04), .7); poe(x, .16, c[1], .5)                                                    # rodas voltam ao chao
    return sala(x, .25, .5)
def roda(dur, voltas, volta=True, vel=None):                # rodinha torta: uma volta = um rangido + uma pancadinha
    n = int(round(SR*dur)); x = np.zeros(n); vel = np.ones(n) if vel is None else vel; fase = np.cumsum(vel)/vel.sum()*voltas; c = [grade_carrinho(k)*.5 for k in (340, 410, 520)]
    roll = filtro(r.normal(size=n), 70, 420, volta)*1.1+filtro(r.normal(size=n), 900, 2600, volta)*.18; x += roll*(.55+.45*np.sin(pi2*fase)**2)*vel**.7*.5
    for v in range(voltas):
        at = lambda q: np.searchsorted(fase, min(q, voltas-1e-6))/SR; em = at(v+.1+U(0, .06)); d = min(U(.2, .3)/max(vel[min(int(em*SR), n-1)], .4), .6); m = int(d*SR); s = curva(m, [0, .25, .7, 1], [1040, 1310, 1240, 1120])*U(.97, 1.04)*(1+.012*lento(m, 60))
        p = pi2*np.cumsum(s)/SR; g = sum(np.sin(h*p+h)*a for h, a in ((1, 1), (2, .55), (3, .4), (4, .16), (5, .12)))*(.75+.25*np.sin(pi2*U(38, 52)*T_(1)[:m]))
        poe(x, em, g*np.sin(np.pi*np.linspace(0, 1, m))**.7, .17*U(.6, 1), volta); poe(x, at(v+.55), golpe(140, 90, .02), .6, volta)
        for _ in range(5): poe(x, at(v+.55+r.exponential(.13)), c[r.integers(3)], U(.08, .3), volta)
    return x
@som('RodaCarrinho', laco=True)
def _(i): return sala(roda(4.8, 8), .18, .4, volta=True)

# ---------- 3 armario ----------
porta = lambda f0=95, tau=.16: casca(f0, 18, .62, tau, 1.2, .45, .75)
def trinco(x, em, g=1.): 
    for d, f, a in ((0, 1300, .6), (.028, 900, 1), (.041, 1750, .5)): poe(x, em+d*U(.9, 1.1), casca(f, 6, .6, .014, .3, .3), a*g*.7); poe(x, em+d, golpe(260, 170, .009), a*g*.5)
@som('ArmarioAbre')
def _(i):
    x = np.zeros(int(2.2*SR)); trinco(x, .01); poe(x, .05, porta(), .3); n = int(1.1*SR)
    tx = curva(n, [0, .15, .4, .55, .8, 1], [38, 95, 150, 88, 120, 30])*(1+.15*lento(n, 12)); g = adere(tx, casca(310, 12, .55, .02, .5, .2), .1)
    poe(x, .13, g*curva(n, [0, .1, .45, .6, .8, 1], [0, .7, 1, .35, .7, 0]), .22); poe(x, 1.2, porta(110, .2), .28); poe(x, 1.27, porta(130, .1), .12)
    return sala(x, .22, .45)
@som('ArmarioFecha')
def _(i):
    x = np.zeros(int(2.*SR)); n = int(.32*SR); poe(x, .005, adere(curva(n, [0, 1], [70, 190]), casca(340, 10, .55, .018, .5, .2), .1)*curva(n, [0, .3, .9, 1], [0, .6, 1, 0]), .16)
    poe(x, .2, sopro(.13, 150, 700, .11, .01), .4); poe(x, .33, golpe(120, 62, .06), 1.5); poe(x, .33, porta(88, .24), .9); poe(x, .33, sopro(.1, 500, 4500, .001, .01), .6); trinco(x, .345, .8)
    for k in range(6): poe(x, .39+.035*k+U(0, .012), porta(140, .06), .22*.7**k)
    return sala(x, .25, .5)
def folego(dur, forms, forma=(.35, 1.), a=350, b=6500):     # um sopro: ruido -> formantes, com subida/descida
    n = int(round(dur*SR)); e = curva(n, [0, forma[0], 1], [0, 1, 0]); e = np.sin(e*np.pi/2)**(1+forma[1]); y = filtro(r.normal(size=n), a, b)*e*(1+.18*lento(n, 14))
    return sum(varre(y, curva(n, [0, 1], c) if isinstance(c, tuple) else c, q)*g for c, q, g in forms)
@som('RespiraDentro', laco=True)
def _(i):
    x = np.zeros(int(7*SR)); p = lambda em, y, g: poe(x, em, y, g, True)
    entra, sai = [((900, 1250), 3, 1), ((2300, 2700), 4, .6), (4200, 3, .25)], [((800, 560), 2.5, 1), ((1900, 1500), 3, .45), (3300, 3, .12)]
    for em, k in ((.25, 1.), (2.35, .7), (3.7, .8)):
        p(em, folego(.62*k, entra, (.6, .3)), .8*k)
        if k == 1.:                                                                                                          # prende o ar: tremidinha e engole
            n = int(.5*SR); f = curva(n, [0, .3, 1], [640, 730, 560]); p(em+.68, voz(f, np.hanning(n)*(.6+.4*np.sin(pi2*19*T_(.5))), [(900, 4, 1), (2100, 5, .3)], .45), .09); p(em+1.15, golpe(320, 180, .012), .05)
        for b in range(3): p(em+.72*k+.62*(k == 1)+b*.18, folego(.3 if b < 2 else .5, sai, (.25, .5)), (.75, .6, .5)[b]*k)       # solta em tremidas
    p(5.6, folego(.55, entra, (.6, .3)), .55); p(6.25, folego(.75, sai, (.3, .8)), .75)
    p(3.1, porta(170, .05), .015); x += filtro(r.normal(size=len(x)), 60, 200, True)*.02
    y = filtro(x, None, 3000, True, 1); ir = modos([172, 262, 341, 517], [.03, .025, .02, .015], [.6, 1, .8, .5], .2)          # caixa de metal em volta
    return y+.12*fftconvolve(np.tile(y, 2), ir)[len(y):2*len(y)]

# ---------- 4 lanterna e energia ----------
@som('LanternaClique')
def _(i):
    x = np.zeros(int(.3*SR))
    for em, f, g in ((.002, 1900, .45), (.034, 2600, 1.), (.039, 1500, .5)): poe(x, em, casca(f, 6, .55, .006, .15, .3), g); poe(x, em, golpe(480, 330, .006), g*.5)
    poe(x, .036, modos([3850, 6100], [.03, .02], [1, .5], .1), .1); return sala(x, .08, .2)                                 # mola
def rele(x, em, g=1.): poe(x, em, golpe(190, 85, .03), 1.3*g); poe(x, em, casca(420, 12, .5, .035, .4, .3), .8*g); poe(x, em+.013, casca(900, 8, .5, .02, .3, .3), .5*g); poe(x, em, sopro(.05, 800, 6000, .0006, .006), .6*g)
zum = lambda p: sum(np.sin(h*p+h*h)*a for h, a in ((1, 1), (2, .7), (3, .28), (4, .42), (5, .2), (6, .3), (8, .2), (10, .16), (13, .1), (17, .07)))
@som('LuzCai', cauda=True)
def _(i):
    x = np.zeros(int(4.6*SR)); n = int(2.6*SR); t = T_(2.6); f = 120*np.where(t < .5, 1, np.exp(-np.maximum(t-.5, 0)*.95)); p = pi2*np.cumsum(f)/SR
    y = zum(p)*.38+filtro(r.normal(size=n), 1500, 7000)*(np.sin(p) > .75)*.45; x[:n] += y*np.interp(t, [0, .015, .45, .5, .54, .6, .68, 1.2, 2.6], [0, .35, .4, 1.1, .3, 1., .75, .35, 0])
    rele(x, .5, 1.); poe(x, .5, crepita(.12, 500, 1500, 9000), .7)
    for em, g in ((.78, .5), (1.02, .33), (1.27, .2), (1.5, .12)): b = np.zeros(int(.4*SR)); rele(b, 0); poe(x, em, filtro(b, None, 5200*g+400), g)        # quadros caindo pela loja
    y = sala(x, .35, .9)[:len(x)]; return y*np.interp(np.arange(len(y))/SR, [0, 2.6, 3.4, 4.6], [1, 1, 0, 0])               # e entao silencio de verdade
@som('LuzVolta')
def _(i):
    n = int(3.6*SR); x = np.zeros(n); t = T_(3.6); rele(x, .02, .6); p = pi2*120*t; est = zum(p)*.25+filtro(r.normal(size=n), 2000, 7500)*(np.sin(p) > .8)*.3
    for tubo in range(5):
        pega = .9+.33*tubo+U(0, .25); em = .2+.12*tubo; g = U(.5, 1); amp = np.zeros(n)
        while em < pega: a, b = int(em*SR), int((em+U(.02, .09))*SR); amp[a:b] = U(.4, 1); poe(x, em, modos([U(1700, 2300), U(3300, 4100), U(5200, 6500)], [.035, .02, .012], [1, .7, .4], .2), .28*g); poe(x, em, golpe(300, 180, .008), .3*g); em += U(.07, .3)
        a = int(pega*SR); amp[a:] = .55+.45*np.exp(-T_(3.6)[:n-a]*5); poe(x, pega, modos([U(1500, 1900), U(2900, 3600)], [.09, .05], [1, .5], .2), .3*g); x += filtro(amp, None, 300)*np.roll(est, int(U(0, 400)))*g
    x *= np.interp(t, [0, 2.5, 3.6], [1, 1, 0])**1.5; return sala(x, .22, .5)[:n]
@som('Zumbido', laco=True)
def _(i):
    n = int(6*SR); t = T_(6); p = pi2*120*t; m = lambda k, f: 1+k*np.sin(pi2*round(f*6)/6*t+f)                                  # tudo em ciclos inteiros por volta
    x = zum(p)*.2*m(.12, .5)*m(.05, 7.3)+.18*np.sin(p/2)+filtro(r.normal(size=n), 2200, 8000, True)*np.clip(np.sin(p)-.6, 0, 1)*1.6*m(.4, .84)
    for em in (1.13, 1.21, 3.9, 4.75, 4.79): poe(x, em, modos([2050, 3700], [.02, .012], [1, .6], .2), U(.08, .22), True)
    return sala(x, .15, .4, volta=True)

# ---------- 5 medo distante ----------
@som('Longe', 8)
def _(i):
    if i == 1:                                                                                                                # carrinho anda sozinho e para
        n = int(5.2*SR); v = curva(n, [0, .12, .5, .85, 1], [.05, .8, 1, .6, .04]); x = roda(5.2, 7, False, v)*curva(n, [0, .06, .92, 1], [0, 1, .8, 0]); x = np.append(x, np.zeros(SR//2)); poe(x, 5.15, grade_carrinho(), .3); return longe(x, 2100)
    if i == 2:                                                                                                                # lata rolando ate bater
        d = 4.2; n = int(d*SR); v = curva(n, [0, .08, .6, 1], [.2, 1, .7, .3]); x = np.zeros(n+SR); ph = np.cumsum(v)/SR*5.2; f = np.array([640, 985, 1420, 1890, 2510, 3300])
        c = modos(f, [.05, .045, .035, .03, .02, .015], [1, .8, .6, .5, .3, .2], .8); e = (r.random(n) < 90*v/SR)*r.pareto(3, n); y = fftconvolve(e, c)[:n]*(.35+.65*np.abs(np.sin(np.pi*ph))**3)
        x[:n] += y*.25+filtro(r.normal(size=n), 200, 900)*v*.1*(.5+.5*np.sin(pi2*ph)); poe(x, .0, c, 1.3); poe(x, .11, c, .7)
        for k in range(1, int(ph[-1])): poe(x, np.searchsorted(ph, k)/SR, c, .35)                                             # a emenda da lata a cada volta
        poe(x, d, c, 1.4); poe(x, d, golpe(200, 120, .03), 1.); poe(x, d+.13, c, .4); return longe(x, 2600)
    if i == 3:                                                                                                                # porta de freezer: borracha solta, vidro, batida
        x = np.zeros(int(3.6*SR)); n = int(.25*SR); poe(x, .02, crepita(.25, curva(n, [0, 1], [900, 100]), 250, 1500, .003), .6); poe(x, .12, golpe(150, 75, .04), .7); n = int(1.1*SR)
        poe(x, .3, adere(curva(n, [0, .5, 1], [45, 75, 35]), casca(420, 8, .6, .02, .6), .15)*np.hanning(n), .12); poe(x, 2., sopro(.4, 90, 500, .33, .02), .5)
        poe(x, 2.35, golpe(110, 55, .08), 1.8); poe(x, 2.36, sopro(.2, 200, 1200, .003, .03), .7)
        for k in range(5): poe(x, 2.37+.03*k, casca(610, 9, .7, .05, .5), .25*.7**k)
        return longe(x, 1900)
    if i == 4:                                                                                                                # pes descalcos correm, desaceleram e param
        x = np.zeros(int(4.2*SR)); em = .02
        for k, v in enumerate((.27, .28, .30, .33, .40, .52, .30, 0)): g = (1, .85)[k % 2]*(.9 if k < 6 else .5); poe(x, em, golpe(170, 88, .025), g); poe(x, em, sopro(.1, 500, 3200, .0015, .013), g); poe(x, em+.03, sopro(.07, 900, 4200, .006, .01), .3*g); em += v
        return longe(x, 2600, 1.2)
    if i == 5:                                                                                                                # peso arrastado no forro
        d = 4.6; n = int(d*SR); x = np.zeros(n+SR//2); a = np.zeros(n)
        for em, k in ((.0, 1.3), (1.65, .8), (2.75, 1.7)): s, m = int(em*SR), int(k*SR); a[s:s+m] = curva(m, [0, .12, .8, 1], [0, 1, .8, 0]); poe(x, em+k, golpe(75, 42, .09), 1.6)
        tx = 22+16*np.abs(lento(n, 3)); laje = casca(62, 14, .5, .07, 5, .8, .6); x[:n] += (adere(tx, laje, .35)*.8+filtro(r.normal(size=n), 60, 380)*.55*(1+.6*lento(n, 11)))*a
        for _ in range(5): poe(x, U(.2, 4), casca(300, 6, .5, .04, 2), .15)                                                   # placas do forro tremem
        return longe(x, 700, 1.3)
    if i == 6:                                                                                                                # risada de crianca no alto-falante: so vogal e ar, nenhuma palavra
        x = np.zeros(int(4.4*SR)); em = .25
        for k, (f, d, v) in enumerate(((430, .15, .20), (500, .14, .19), (520, .13, .18), (495, .13, .18), (460, .12, .18), (430, .12, .20), (400, .13, .75), (470, .13, .19), (440, .13, .20), (405, .14, .24), (365, .30, 0))):
            n = int(d*SR); F = f*curva(n, [0, .25, 1], [.94, 1.08, .86]); a = np.sin(np.pi*np.linspace(0, 1, n))**.7*(.75+.25*np.sin(k*2.1))
            poe(x, em-.045, folego(.09, [(1500, 1.5, 1), (3600, 2, .6)]), .35); poe(x, em, voz(F, a, [(curva(n, [0, 1], [1050, 930]), 6, 1), (curva(n, [0, 1], [1750, 1950]), 8, .7), (3700, 7, .3)], .16, .1, 1.1), 1.); em += v
        poe(x, 1.95, folego(.35, [((1300, 1900), 3, 1), (3500, 3, .5)], (.6, .3)), .5)                                       # puxa o ar no meio
        t = T_(4.4); x *= 1+.10*np.sin(pi2*.9*t); w = 1+.004*np.sin(pi2*.7*t)+.0015*np.sin(pi2*6.1*t); x = np.interp(np.cumsum(w), np.arange(len(x)), x)
        x = filtro(np.tanh(x/np.abs(x).max()*3.2), 480, 2900)+filtro(ruido(4.4), 700, 2800)*.012+.02*filtro(np.sign(np.sin(pi2*60*t)), 300, 2500); x *= np.interp(t, [0, .04, 3.7, 3.75, 4.4], [0, 1, 1, 0, 0])
        poe(x, .0, golpe(700, 400, .008), .4); poe(x, 3.73, golpe(600, 350, .01), .5); return longe(x, 3000, 1.6, 1., .5)
    if i == 7:                                                                                                                # duas batidas numa coluna de metal
        x = np.zeros(int(3.6*SR)); c = casca(128, 20, .47, .5, 1.8, .55, .7)
        for em, g in ((.01, 1), (.62, .7), (1.95, .35)): poe(x, em, c, g); poe(x, em, golpe(130, 70, .05), g)
        return longe(x, 2200, 1.9)
    x = np.zeros(int(3.4*SR))                                                                                                # 8: perto do ouvido, seco (tocar BEM baixo)
    poe(x, .1, modos([1700, 2900], [.004, .003], [1, .6], .3), .12); poe(x, .16, folego(.95, [((700, 1150), 2.5, .8), ((1900, 2500), 3, .8), (5200, 2, .5)], (.7, .4)), .7)
    poe(x, 1.4, folego(1.75, [((950, 620), 2, 1), ((1600, 1250), 3, .7), (4300, 2, .25)], (.18, .9), 180), 1.); poe(x, 1.4, folego(1.3, [(210, 1.5, 1)], (.15, .8), 90, 600), .5)
    for em in (1.33, 1.37, 2.95): poe(x, em, modos([U(1300, 2100), U(2600, 3400)], [.005, .003], [1, .6], .3), .1)
    return x

# ---------- 6 fiscal e manequim ----------
def osso(f=None): f = f or U(620, 1500); return modos(f*np.array([1, 1.63, 2.41, 3.6]), [.007, .005, .0035, .002], [1, .8, .6, .4], .25)+golpe(300, 190, .005, .049)*.4
def juntas(x, em, n, dur, g=1., volta=False):
    for k in range(n): poe(x, em+dur*(k+U(0, .8))/n, osso(), g*U(.35, 1), volta)
@som('FiscalGolpe')
def _(i):
    x = np.zeros(int(1.5*SR)); d = .36; n = int(d*SR); fc = curva(n, [0, .6, .88, 1], [260, 900, 2100, 1300]); a = curva(n, [0, .5, .88, 1], [0, .25, 1, .1])**1.4
    w = ruido(d); poe(x, 0, (varre(w, fc, 2.2)+.5*varre(w, fc*2.1, 4)+.7*filtro(w, 90, 300))*a, 1.1)
    h = .35; poe(x, h, golpe(165, 52, .055), 2.); poe(x, h, sopro(.2, 180, 1300, .001, .022), 1.5); poe(x, h, sopro(.04, 1800, 6500, .0005, .004), .8); poe(x, h+.004, osso(700), .6)
    poe(x, h+.03, sopro(.25, 250, 1500, .02, .05), .28); poe(x, h+.19, golpe(100, 60, .03), .35)                                 # pano e o corpo que cede
    return sala(x, .2, .4)
@som('FiscalAgarra')
def _(i):
    x = np.zeros(int(1.6*SR)); juntas(x, .01, 5, .09, .35); poe(x, .02, sopro(.14, 500, 2600, .09, .03), .35)
    poe(x, .13, golpe(210, 100, .03), 1.3); poe(x, .13, sopro(.12, 300, 2600, .001, .016), 1.); n = int(.4*SR)                   # mao fecha
    poe(x, .16, adere(curva(n, [0, 1], [55, 130]), modos([330, 720, 1150], [.012, .01, .007], [1, .7, .4], 1.), .3)*curva(n, [0, .3, 1], [0, 1, 0]), .32)   # pele/pano esticando
    d = .38; m = int(d*SR); poe(x, .36, varre(ruido(d), curva(m, [0, .4, 1], [500, 1700, 700]), 1.6)*np.sin(np.pi*np.linspace(0, 1, m)**.6)**1.5*(1+.5*lento(m, 45)), 1.)      # puxao
    poe(x, .40, crepita(.22, 700, 900, 4500, .001), .4); poe(x, .66, golpe(120, 58, .05), 1.5); poe(x, .66, sopro(.18, 180, 1100, .003, .03), .8)
    return sala(x, .18, .38)
@som('FiscalPerto', laco=True)
def _(i):
    x = np.zeros(int(8*SR)); v = True
    for em, d, g, sai in ((.2, 1.5, .8, 0), (2., 1.9, 1., 1), (4.4, 1.2, .75, 0), (5.8, 1.9, 1., 1)):
        n = int(d*SR); fo = [((420, 300), 2.5, 1), ((950, 800), 4, .7), (2300, 3, .3)] if sai else [((520, 700), 3, .9), ((1300, 1700), 4, .7), (3000, 3, .35)]
        ronco = .55+.45*np.sign(np.sin(pi2*np.cumsum((26 if sai else 33)*(1+.25*lento(n, 7)))/SR)+.2); y = folego(d, fo, (.4, .5), 150, 3200)*filtro(ronco, None, 500); poe(x, em, y, 1.5*g, v)
        for _ in range(int(d*17)):                                                                                             # bolhas de saliva: bolha sobe de tom ao estourar
            m = int(U(.006, .022)*SR); f = U(280, 950); poe(x, em+d*r.beta(2, 2), np.sin(pi2*np.cumsum(np.linspace(f, f*U(1.4, 2.4), m))/SR)*np.hanning(m), U(.05, .3)*g, v)
    for em, k, d, g in ((.05, 3, .12, .5), (1.72, 6, .22, .8), (3.95, 2, .1, .5), (4.2, 4, .16, .7), (5.62, 7, .2, .9), (7.72, 3, .15, .5)): juntas(x, em, k, d, g, v)
    return sala(x, .12, .35, volta=True)
@som('ManequimEstala', 4)
def _(i):
    x = np.zeros(int(1.2*SR)); f0 = (560, 690, 480, 820)[i-1]; c = modos(f0*np.array([1, 1.71, 2.64, 3.9, 5.2, 7.1]), np.array([.018, .014, .010, .007, .005, .003]), [1, .9, .7, .6, .4, .3], .2)
    if i in (1, 4): ps = [(.004, 1), (.05, .3)] if i == 1 else [(.004, .5), (.09, .8), (.16, .45), (.31, 1)]
    elif i == 2: ps = [(.35, 1)]
    else: ps = [(.004+.055*k*(1-.05*k), .4+.6*r.random()) for k in range(7)]
    for em, g in ps: poe(x, em, c, g); poe(x, em, sopro(.02, 1500, 9000, .0004, .002), .6*g); poe(x, em, golpe(240, 150, .012), .5*g)
    n = int((.0, .34, .25, .1)[i-1]*SR)
    if n: poe(x, .01 if i == 2 else .2, adere(curva(n, [0, 1], [(0, 28, 60, 90)[i-1], (0, 140, 25, 160)[i-1]]), c, .25)*curva(n, [0, .2, 1], [.2, .6, 1]), .3)     # plastico rangendo no encaixe
    return sala(x, .2, .4)
@som('ManequimPara', cauda=True)
def _(i):
    x = np.zeros(int(2.4*SR)); em = 1.05; f = np.array([870, 1390, 2130, 2980, 4270, 5900, 7600])
    poe(x, em, modos(f, [.05, .06, .045, .035, .022, .014, .009], [.5, 1, .8, .7, .5, .4, .25], .25), 1.); poe(x, em, modos([5200, 8800], [.002, .0015], [1, .7], .1), .5); return sala(x, .2, .7)[:len(x)]

# ---------- 7 guaxinim ----------
def trinado(dur, f, taxa, amp, ar=.2, rouco=.2):            # chilreio: silabas curtissimas encadeadas, boca pequena
    n = int(dur*SR); F = curva(n, *f); ph = np.cumsum(curva(n, [0, 1], taxa)*(1+.12*lento(n, 8)))/SR % 1; s = np.clip(np.sin(np.pi*ph**.75), 0, 1)
    return voz(F*(.86+.26*s), (.06+.94*s**1.8)*curva(n, *amp), [(1150+500*s, 4, 1), (2700+300*s, 6, .75), (4800, 5, .3)], ar, rouco, .8)
@som('GuaSusto', 3)
def _(i):
    x = np.zeros(int(1.3*SR)); d = (.26, .17, .34)[i-1]; n = int(d*SR); pk = (1250, 1500, 1080)[i-1]
    if i != 2: poe(x, 0, folego(.12, [((1500, 2300), 3, 1), (4500, 3, .5)], (.7, .2)), .5)
    F = curva(n, [0, .22, .6, 1], [.5*pk, pk, .93*pk, .55*pk]); em = .0 if i == 2 else .1
    poe(x, em, voz(F, curva(n, [0, .08, .6, 1], [0, 1, .8, 0]), [(curva(n, [0, .3, 1], [900, 1600, 1100]), 3.5, 1), (3000, 5, .7), (5200, 4, .3)], .14, .25, .8), 1.)
    if i == 2: poe(x, .2, voz(F[::-1]*.8, np.hanning(n), [(1400, 4, 1), (3100, 5, .6)], .2, .2), .6)
    e = (.30, .24, .28)[i-1]; poe(x, em+d+.02, trinado(e, ([0, 1], [(820, 700, 950)[i-1], 520]), ((24, 19), (28, 23), (21, 17))[i-1], ([0, .1, 1], [.4, 1, 0]), .28, .35), .55); return sala(x, .14, .35)
@som('GuaDor', 2)
def _(i):
    x = np.zeros(int(1.4*SR)); d = (.42, .6)[i-1]; n = int(d*SR); f = ([0, .1, .35, 1], [700, 1180, 900, 430]) if i == 1 else ([0, .12, .3, .5, 1], [520, 980, 760, 850, 330])
    poe(x, 0, voz(curva(n, *f), curva(n, [0, .05, .5, 1], [0, 1, .7, 0]), [(curva(n, [0, .3, 1], [1000, 1500, 750]), 3.5, 1), (curva(n, [0, 1], [2900, 2300]), 5, .7), (4700, 4, .25)], .16, .6, .75), 1.)
    if i == 1: poe(x, d+.03, folego(.3, [((1100, 700), 3, 1), (2500, 3, .4)], (.2, .6)), .5)
    else: m = int(.28*SR); poe(x, d+.08, voz(curva(m, [0, .3, 1], [480, 560, 360]), np.hanning(m), [(800, 5, 1), (2200, 6, .4)], .3, .3), .45)       # choramingo
    return sala(x, .14, .35)
@som('GuaEsforco', 2)
def _(i):
    x = np.zeros(int(1.4*SR)); d = (.45, .75)[i-1]; n = int(d*SR); f = ([0, .7, 1], [290, 400, 340]) if i == 1 else ([0, .4, .85, 1], [240, 330, 420, 300])
    a = curva(n, [0, .12, .8, 1], [0, .8, 1, 0])*(1+.25*np.sin(pi2*np.cumsum(curva(n, [0, 1], [17, 27]))/SR)*curva(n, [0, 1], [0, 1])); poe(x, 0, voz(curva(n, *f), a, [(430, 4, 1), (1250, 6, .5), (2500, 6, .3)], .2, .55, .9), 1.)       # boca fechada, tremendo de forca
    poe(x, d+.01, folego((.28, .45)[i-1], [((1400, 800), 2.5, 1), (3000, 3, .4)], (.12, .8)), .9); return sala(x, .12, .35)
@som('GuaFeliz', 2)
def _(i):
    x = np.zeros(int(1.5*SR))
    if i == 1: poe(x, 0, trinado(.55, ([0, .5, 1], [620, 760, 980]), (17, 24), ([0, .15, .8, 1], [0, .8, 1, 0]), .1, .08), 1.); n = int(.16*SR); poe(x, .6, voz(curva(n, [0, 1], [900, 1350]), np.hanning(n), [(1500, 4, 1), (3000, 5, .5)], .08), .8)
    else:
        for k, (em, f) in enumerate(((0, 780), (.21, 900), (.40, 1060))): n = int(.13*SR); poe(x, em, voz(curva(n, [0, .5, 1], [f, f*1.22, f*1.05]), np.hanning(n), [(1450, 4, 1), (2900, 5, .5)], .08), .75)
        poe(x, .60, trinado(.5, ([0, .3, 1], [900, 1000, 640]), (26, 18), ([0, .2, 1], [.2, 1, 0]), .1, .08), .9)
    return sala(x, .14, .35)

# ---------- 8 musica ----------
hz = lambda m: 440*2**((m-69)/12)
def corda(m, dur, brilho=.5, tau=1.8, pos=.18):             # Karplus-Strong com atraso fracionario, palhetada fora do centro
    f = hz(m); P = SR/f-.5; N = int(P); fr = P-N; n = int(dur*SR); e = np.zeros(n); b = filtro(r.uniform(-1, 1, N+200), None, 900+7000*brilho, o=1)[200:]; e[:N] = b-np.roll(b, int(N*pos)); e[:N] -= e[:N].mean()
    g = 10**(-3/(f*tau*3)); a = np.zeros(N+3); a[0] = 1; a[N:N+3] -= g*np.convolve([.5, .5], [1-fr, fr]); y = lfilter([1], a, e); y *= np.clip((dur-T_(dur)[:n])/.06, 0, 1); return y/np.abs(y).max()
def kalimba(m, g=1.): f = hz(m); return modos([f, f*2.0, f*5.42, f*8.9], [.62*(330/f)**.4, .12, .05, .02], [1, .10, .22*g, .08*g], 1.4)+np.pad(sopro(.03, 300, 1800, .001, .006)*.12, (0, max(0, len(T_(min(3, .62*(330/f)**.4*7)))-len(T_(.03)))))
def linha(notas, bpm, n, liga=.018):                        # monofonica: frequencia, porta e inicio de cada nota (tempos)
    f = np.zeros(n); g = np.zeros(n); em = 0.; ult = None
    for m, d, i0, i1 in notas:
        i, j = int(i0*SR), min(int(i1*SR), n); q = T_(1+(i1-i0))[:j-i]
        if m: f[i:j] = hz(m); g[i:j] = np.clip(q/.05, 0, 1)*np.clip((q[-1]-q)/.07, 0, 1)
    k = np.flatnonzero(f); f = np.interp(np.arange(n), k, f[k]); return filtro(np.tile(f, 2), None, 9, o=1)[n:], g
def tempos(comp, bpm, balanco=.5):                          # [(midi, dur)] por compasso -> (midi, dur, ini, fim) em segundos
    s = 60/bpm; w = lambda b: (np.floor(b)+(lambda q: q*2*balanco if q < .5 else balanco+(q-.5)*2*(1-balanco))(b % 1))*s; o = []
    for c, ns in enumerate(comp):
        b = c*4.; assert abs(sum(d for _, d in ns)-4) < 1e-9, c
        for m, d in ns: o.append((m, d, w(b), w(b+d))); b += d
    return o
@som('TemaToca', laco=True)
def _(i):                                                   # re maior, 72 bpm, 12 compassos = 40 s
    bpm = 72; s = 60/bpm; n = int(40*SR); x = np.zeros(n); viol = np.zeros(n)
    ac = [(50, 57, 62, 66), (49, 57, 61, 66), (43, 55, 59, 62), (42, 57, 62, 66), (47, 54, 62, 66), (43, 55, 59, 67), (50, 57, 62, 66), (45, 52, 61, 64), (43, 55, 58, 64), (42, 57, 62, 66), (40, 55, 59, 62), (45, 55, 61, 64)]
    for c, a in enumerate(ac):
        for q, k, g in ((0, 0, .9), (.5, 2, .45), (1, 3, .5), (1.5, 1, .4), (2, 2, .55), (2.5, 3, .42), (3, 1, .45), (3.5, 2, .35)): poe(viol, (c*4+q)*s+U(0, .012), corda(a[k], 2.6, .32+.1*r.random(), 1.6), g*U(.85, 1.05), True)
    ir = modos([104, 202, 238, 410], [.016, .02, .02, .012], [.5, .7, .6, .4], .15); x += .30*(viol+.018*fftconvolve(np.tile(viol, 2), ir)[n:2*n])                # caixa do violao
    mel = [[(69, 1.5), (74, .5), (78, 1), (76, 1)], [(73, 2), (69, 1), (71, 1)], [(71, 1.5), (74, .5), (79, 1), (78, 1)], [(78, 1), (74, 1), (69, 2)],
           [(74, 1), (78, 1), (83, 1.5), (81, .5)], [(79, 1.5), (78, .5), (74, 2)], [(78, 1), (76, .5), (74, .5), (69, 2)], [(73, 1), (76, 1), (76, 1), (None, 1)],
           [(74, 1.5), (70, .5), (67, 1), (70, 1)], [(69, 1), (74, 1), (78, 2)], [(79, 1), (78, .5), (76, .5), (71, 2)], [(73, 1), (71, .5), (73, .5), (76, 1), (None, 1)]]
    ns = tempos(mel, bpm)
    for m, d, a, b in ns:
        c = int(a/s/4+1e-6)
        if m and (c < 4 or c >= 8): poe(x, a+U(0, .01), kalimba(m), .42 if c < 4 else .36, True)
    for c in range(4, 8): [poe(x, (c*4+q)*s, kalimba(ac[c][k]+12, .6), .15, True) for q, k in ((1, 3), (2.5, 2))]
    f, g = linha([k for k in ns if 4*4*s-.01 <= k[2] < 12*4*s], bpm, n); t = T_(40); f = f*(1+.006*np.sin(pi2*5.2*t)); p = pi2*np.cumsum(f)/SR; vol = np.interp(t, [0, 26.6, 26.8, 40], [1, 1, .5, .5])
    x += .17*filtro(g*vol*(np.sin(p)+.07*np.sin(2*p)+.16*varre(r.normal(size=n), f, 9)*2+.05*filtro(r.normal(size=n), 1500, 5000)), 300, 5000, True, 1)
    return sala(x, .3, .9, 4500, True)
@som('TemaDom', laco=True)
def _(i):                                                   # sol menor, 96 bpm suingado, 12 compassos = 30 s
    bpm = 96; s = 60/bpm; n = int(30*SR); x = np.zeros(n); sw = .64
    baixo = [(43, 38, 43, 46), (43, 41, 39, 38), (36, 43, 39, 36), (38, 42, 45, 42), (43, 38, 43, 46), (39, 43, 46, 41), (38, 45, 42, 38), (43, 38, 43, 42), (36, 39, 43, 39), (43, 46, 38, 44), (45, 43, 39, 37), (38, 45, 36, 42)]
    for c, a in enumerate(baixo):
        for q, m in enumerate(a):
            if q % 2 == 0 or c % 4 in (1, 2, 3): y = corda(m, .95, .10, .55, .3); poe(x, (c*4+q)*s+U(-.004, .012)+.005, filtro(y, None, 1300)+.25*np.pad(sopro(.04, 200, 1600, .001, .006), (0, len(y)-len(T_(.04)))), .55*(1, .8)[q % 2], True)
        if c in (3, 7, 11): poe(x, (c*4+3+sw)*s, corda(baixo[(c+1) % 12][0]-1, .4, .1, .4, .3), .35, True)                                      # empurrao cromatico
    for b in range(48):                                                                                                      # escovinha: circulo + toque no 2 e 4 + colcheia suingada
        d = s*.95; m = int(d*SR); poe(x, b*s, varre(ruido(d), curva(m, [0, .5, 1], [2600, 4200, 2900]), .8)*np.sin(np.pi*np.linspace(0, 1, m))**.8, .10, True)
        if b % 2: y = sopro(.16, 1300, 8000, .003, .028); poe(x, b*s, y, .34, True); poe(x, b*s, golpe(230, 185, .025), .16, True); poe(x, (b+sw)*s, sopro(.08, 2500, 9000, .003, .015), .16, True)
        if b % 16 == 15: [poe(x, (b+k/3)*s, sopro(.07, 1500, 8000, .002, .014), .22, True) for k in (1, 2)]
    N = None; mel = [[(N, .5), (74, .5), (73, .5), (74, .5), (70, 1.5), (67, .5)], [(69, .5), (66, .5), (67, 1), (N, 1), (62, 1)], [(63, .5), (67, .5), (72, 1.5), (70, .5), (69, .5), (67, .5)], [(66, 1), (69, 1), (N, 2)],
        [(N, .5), (74, .5), (73, .5), (74, .5), (77, 1.5), (75, .5)], [(73, .5), (70, .5), (67, 1), (N, .5), (61, .5), (63, 1)], [(62, .5), (66, .5), (69, .5), (72, .5), (70, 1), (66, 1)], [(67, 1), (N, 3)],
        [(75, 1.5), (74, .5), (72, 1), (67, 1)], [(74, 1.5), (72, .5), (70, 1), (62, 1)], [(61, .5), (63, .5), (67, .5), (69, .5), (70, .5), (69, .5), (67, 1)], [(66, 1), (60, .5), (62, 1.5), (N, 1)]]
    f, g = linha(tempos(mel, bpm, sw), bpm, n); t = T_(30); vib = filtro(g, None, 2.2, True, 1); f = f*(1+.006*vib*np.sin(pi2*5.4*t)); p = pi2*np.cumsum(f)/SR; g = g*(.75+.25*vib)
    cl = sum(np.sin(h*p)*a*g**(1+h*.12) for h, a in ((1, 1), (2, .05), (3, .55), (4, .06), (5, .28), (6, .06), (7, .16), (9, .10), (11, .05), (13, .03)))   # tubo fechado: impares; agudos abrem com o sopro
    x += .20*filtro(cl+.10*g*filtro(r.normal(size=n), 900, 4000), 130, 3800, True, 1); return sala(x, .22, .6, 4200, True)
@som('Tensao', 3, laco=True, pico=.75)
def _(i):                                                   # mesmas 30 batidas (90 bpm) e centro em re; cada camada tem sua faixa: <150, 150-900, >1000 Hz
    n = int(20*SR); t = T_(20); Q = lambda f: round(f*20)/20; S = lambda f, a=0: np.sin(pi2*Q(f)*t+a); x = np.zeros(n)
    if i == 1:
        for f, a in ((36.7, .5), (36.95, .35), (55, .7), (73.4, .6), (77.8, .35), (110, .5), (146.8, .25)): x += a*S(f, f)*(1+.35*S(.1+.05*(f % 3), f))
        x += filtro(r.normal(size=n), 40, 130, True)*.6*(1+.6*S(.15)); return filtro(np.tanh(x*.5), None, 190, True)
    if i == 2:
        for b in range(30):
            if b % 2 == 0: poe(x, b*2/3, golpe(230, 165, .05), .9, True); poe(x, b*2/3, sopro(.1, 200, 700, .004, .02), .5, True); poe(x, b*2/3+.22, golpe(210, 155, .04), .5, True)
        for m, a in ((50, .6), (51, .5), (57, .4), (58, .25), (62, .25)):
            F = hz(m); d = .5+.5*S(.1+.05*(m % 4), m)
            for h in range(1, 7): x += .42*a/h**.7*np.sin(pi2*Q(F*h)*t+h+m+.12*h*S(5+.1*(m % 5), m))*d*(.72+.28*np.abs(S(3, m)))        # arcos em cluster, tremolo no pulso
        return sala(filtro(x+filtro(r.normal(size=n), 300, 800, True)*.05*(1+S(.75)), 150, 900, True), .3, 1.1, volta=True)
    for k, f in enumerate((1174.7, 1244.5, 1318.5, 1760, 1864.7, 2489, 2637)):
        c = 1+.022*np.sin(pi2*(.05*(1+k % 3))*t+k); p = pi2*np.cumsum(f*c)/SR; p *= round(p[-1]/pi2)*pi2/p[-1]; x += .3/(1+k*.25)*(np.sin(p)+.3*np.sin(2*p))*(.35+.65*np.abs(S(6, k*.5))**.6)*(.55+.45*S(.1+.05*k, k*1.7))     # harmonicos de cordas raspando
    for b in range(120):
        if b % 8 not in (3, 7): poe(x, b/6, modos([U(2800, 3300), 5200], [.007, .004], [1, .6], .2), (.55 if b % 4 == 0 else .25)*U(.7, 1), True)
    for em in (4.6, 11.3, 17.9): m = int(1.5*SR); poe(x, em, adere(curva(m, [0, 1], [90, 260]), casca(1300, 8, .4, .03, .2, .2), .06)*np.hanning(m), .2, True)   # metal raspado
    return sala(filtro(x, 1000, None, True), .35, 1.2, 7000, True)

# ---------- 9 carrilhao errado ----------
@som('ChamadaErrada')
def _(i):                                                   # as 3 notas da Chamada de tras para a frente, fora de tom; a ultima nao morre: despenca
    d = 5.4; n = int(d*SR); t = T_(d); x = np.zeros(n)
    for em, f, k, cai in ((.12, 587.3*.972, 2.6, 0), (.74, 523.3*1.021, 2.2, 0), (1.55, 659.3*.944, .55, 1)):
        q = T_(d-em); w = 1+.007*np.sin(pi2*.9*q+em)+.003*np.sin(pi2*6.7*q); w = w*(np.interp(q, [0, .9, 2.6, 4], [1, 1, .52, .36]) if cai else 1)
        for h, a, z in ((1, 1, 1), (1.031, .5*(1+cai), 1), (2.01, .35, 1.5), (2.76, .25, 2.4), (5.4, .12, 5)): poe(x, em, np.sin(pi2*np.cumsum(f*h*w)/SR)*np.exp(-q*k*z)*np.clip(q/.003, 0, 1), a)
    corte = np.interp(t, [0, 4.35, 4.4, d], [1, 1, 0, 0]); falha = 1-.85*((t > 2.62) & (t < 2.69) | (t > 3.3) & (t < 3.34) | (t > 3.42) & (t < 3.5))
    x = np.tanh(x*2.4)*filtro(falha, None, 120); x = filtro(x, 420, 3000)+(filtro(ruido(d), 800, 3000)*.05+.05*filtro(np.sign(np.sin(pi2*60*t)), 300, 2500))*np.clip(t/.05, 0, 1); x *= corte
    poe(x, .0, golpe(700, 420, .008), .35); poe(x, 4.38, golpe(500, 260, .012), .7); poe(x, 3.75, folego(.6, [(900, 3, 1), (2100, 4, .6)], (.7, .4)), .45)                            # alguem respira no microfone antes de desligar
    return sala(x, .45, 1.1, 3200)

# ---------- saida e conferencia ----------
def salva(pasta, nome, x, laco, cauda, pico):
    x = np.asarray(x, float); x = filtro(x, 22, None, laco, 1); x = x-x.mean() if laco else x
    if not laco:
        if not cauda: x = x[:np.flatnonzero(np.abs(x) > np.abs(x).max()*.002)[-1]+1]
        a, b = int(.0015*SR), min(int(.03*SR), len(x)//4); x[:a] *= np.linspace(0, 1, a); x[-b:] *= np.cos(np.linspace(0, np.pi/2, b))**2
    x = x/np.abs(x).max()*pico; assert np.isfinite(x).all() and .708 <= np.abs(x).max() <= .892, nome
    with wave.open(os.path.join(pasta, nome+'.wav'), 'wb') as w: w.setparams((1, 2, SR, 0, 'NONE', '')); w.writeframes(np.round(x*32767).astype('<i2').tobytes())
    return x
def mede(nome, x, laco):
    db = lambda v: 20*np.log10(v+1e-12); X = np.abs(np.fft.rfft(x))**2; cen = (X*np.fft.rfftfreq(len(x), 1/SR)).sum()/X.sum(); s = ''
    if laco:                                                # emenda: salto e fluxo espectral na volta, comparados com o resto do arquivo
        y = np.roll(x, len(x)//2); m = 2048; k = len(y)//2; w = np.hanning(m); E = lambda i: np.log(np.abs(np.fft.rfft(y[i:i+m]*w))[2:400]+1e-3); fl = lambda i: np.abs(E(i)-E(i-m)).mean()
        fx = [fl(i) for i in range(m, len(y)-m, m)]; s = '  emenda: salto/p99,9 %.2f  corr %.2f  fluxo no percentil %d' % (abs(x[0]-x[-1])/np.quantile(np.abs(np.diff(x)), .999), np.corrcoef(E(k-m), E(k))[0, 1], 100*np.mean(np.array(fx) < fl(k)))
    print('%-15s %6.2fs  pico %5.1f  rms %6.1f dBFS  centroide %5.0f Hz  dc %+.4f%s' % (nome, len(x)/SR, db(np.abs(x).max()), db(np.sqrt((x**2).mean())), cen, x.mean(), s), flush=True)
if __name__ == '__main__':
    for nome, f, i, laco, cauda, pico in SONS:
        if nome.startswith(sys.argv[2] if len(sys.argv) > 2 else ''): r = np.random.default_rng(zlib.crc32(nome.encode())); mede(nome, salva(sys.argv[1], nome, f(i), laco, cauda, pico), laco)
