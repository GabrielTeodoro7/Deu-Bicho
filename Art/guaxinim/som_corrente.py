"""Corrente, jaula e a garganta do Fiscal (sintese, sem amostras de terceiros).  python3 som_corrente.py pasta   (grava tambem Sons3.zip)"""
import sys, wave, zipfile, zlib
import numpy as np
import som_loja as S
from som_loja import SR, T_, U, som, filtro, poe, sala, modos, casca, golpe, sopro, crepita, adere, lento, voz, curva, folego, ruido, pi2
S.SONS.clear()
def tine(f, g=1., seco=1.): return modos(f*np.array([1, 1.47, 2.09, 2.83, 3.9])*S.r.uniform(.97, 1.03, 5), np.array([.050, .038, .026, .016, .009])*seco, [1, .8, .7, .5, .3], .12)*g      # dois elos se tocando
@som('CorrenteArrasta', laco=True, pico=.72)         # piso frio: o peso puxa em dois trancos por volta
def _(i):
    D = 4.; n = int(D*SR); t = T_(D); x = np.zeros(n); f = .30+.70*np.clip(np.sin(pi2*2*t/D-.5), 0, 1)**.7*(1+.12*np.sin(pi2*7*t/D))
    ir = casca(1350, 9, .42, .012, .15, .4); e = np.zeros(n); k = 1500; o = S.r.integers(0, n, k); np.add.at(e, o, np.minimum(S.r.pareto(2.3, k)+.2, 5)*S.r.choice([-1, 1], k)*f[o]); x += np.fft.irfft(np.fft.rfft(e)*np.fft.rfft(ir, n), n)*.5
    x += filtro(ruido(D), 900, 5200, True)*f*.16+filtro(ruido(D), 130, 600, True)*f*.22
    for _ in range(46): em = U(0, D); poe(x, em, tine(U(1100, 2300), U(.15, .6)*f[int(em*SR)]), 1, True)
    for em in (.62, 2.63): poe(x, em, golpe(170, 95, .03), .5, True); [poe(x, em+U(0, .09), tine(U(900, 1700), U(.5, 1.)), 1, True) for _ in range(6)]
    return sala(x, .15, .45, 6000, volta=True)
@som('CorrenteTilinta', 4, cauda=True, pico=.32)     # no compasso do passo dele: da para ouvir antes de ver
def _(i):
    x = np.zeros(int(.7*SR)); em = .01
    for k in range((3, 4, 2, 5)[i-1]): poe(x, em, tine(U(1250, 2400), U(.4, 1)*(1-.12*k), .9)); em += U(.022, .085)*(1+.35*k)
    poe(x, .012, sopro(.05, 1500, 6000, .003, .012), .10); return sala(x, .20, .5, 6500)
@som('CorrentePrende', cauda=True)                   # catraca, trinco, e a folga que acaba de uma vez
def _(i):
    x = np.zeros(int(1.7*SR))
    for k in range(5): poe(x, .04+k*.034*(1-.05*k), modos([1900, 3400, 5600], [.005, .003, .002], [1, .8, .5], .15), .35+.08*k)
    poe(x, .25, golpe(260, 140, .022), .9); poe(x, .25, casca(760, 10, .5, .045, .3, .4), .8); poe(x, .262, modos([2300, 4100], [.012, .006], [1, .6], .15), .5)
    for k in range(9): poe(x, .52+.42*(k/9)**.55, tine(U(1000, 2000), .25+.06*k, .8))
    poe(x, .96, golpe(120, 62, .06), 1.1); [poe(x, .96+U(0, .02), tine(U(700, 1500), U(.6, 1), 1.6)) for _ in range(7)]; m = int(.30*SR); poe(x, .97, adere(curva(m, [0, 1], [180, 90]), modos([700, 1130, 1900], [.02, .014, .008], [1, .7, .4], .3), .15)*np.linspace(1, 0, m)**2, .10)
    return sala(x, .20, .6, 5500)
@som('GradeBate', 2, cauda=True)                     # as duas maos na jaula; a grade inteira canta
def _(i):
    x = np.zeros(int(3.6*SR)); f = (236, 208)[i-1]
    for em, g in ((.02, 1.), (.045 if i == 1 else .075, .8)): poe(x, em, golpe(105, 52, .07), 1.2*g); poe(x, em, sopro(.05, 200, 3500, .001, .012), .5*g); poe(x, em, casca(f*U(.98, 1.02), 14, .62, .16, .7, .6), .7*g)
    for k in range(9): F = f*U(1.6, 4.6); poe(x, .03, modos([F, F*1.004, F*2.756, F*5.4], [U(.5, 1.1), U(.5, 1.), .30, .10], [1, .8, .45, .2], .5), .13)          # barras: modos de viga, batimento lento
    em = .16
    for k in range(9): poe(x, em, casca(820, 7, .5, .03, .25, .4), .32*.80**k); em += U(.05, .08)                                                              # porta frouxa no trinco
    return sala(x, .30, 1.2, 4500)
@som('FiscalLuz', cauda=True, pico=.75)              # doeu, e isso o irritou
def _(i):
    x = np.zeros(int(2.2*SR)); m = int(.22*SR); poe(x, .02, folego(.22, [((700, 1100), 3, 1), ((2100, 2900), 4, .8)], (.2, .3), 300, 9000), .7); d = 1.25; n = int(d*SR)
    poe(x, .24, folego(d, [((2600, 3700), 2.2, 1), ((5200, 6100), 3, .7), ((1100, 850), 4, .4)], (.08, .45), 700, 11000), .62)
    f = curva(n, [0, .12, .5, 1], [70, 104, 88, 52])*(1+.05*lento(n, 11)); a = curva(n, [0, .10, .45, .8, 1], [0, 1, .75, .35, 0]); poe(x, .22, voz(f, a, [(curva(n, [0, .3, 1], [420, 760, 480]), 3, 1), (curva(n, [0, .3, 1], [1050, 1500, 1000]), 4, .7), (2700, 5, .3)], .30, .92, .75), .85)
    poe(x, .30, crepita(.95, np.interp(np.arange(int(round(.95*SR)))/SR, [0, .5, .95], [160, 90, 20]), 700, 5200, .0018), .30); poe(x, 1.62, modos([820, 1900], [.008, .004], [1, .6], .5), .22)       # bate os dentes
    return sala(x, .12, .4, 6500)
@som('FiscalFareja', cauda=True, pico=.50)           # nariz comido contra a barra: tres curtas, uma longa, e solta quente
def _(i):
    x = np.zeros(int(3.3*SR)); em = .05
    for d, g in ((.15, .7), (.13, .8), (.17, .9), (.62, 1.)): poe(x, em, folego(d, [((900, 1500), 3, 1), ((2300, 3300), 4, .8), (5200, 4, .35)], (.45 if d < .3 else .7, .15), 400, 10000), g); poe(x, em, crepita(d, 45, 900, 4000, .0018), .14*g); em += d+(.07 if d < .3 else .30)
    poe(x, em, folego(.95, [((620, 480), 3, 1), ((1500, 1150), 4, .5)], (.12, .6), 150, 5000), .55); m = int(.8*SR); poe(x, em, voz(curva(m, [0, 1], [62, 46]), curva(m, [0, .2, 1], [0, .8, 0]), [(380, 3, 1), (950, 5, .3)], .4, .9), .16); poe(x, .9, casca(900, 6, .5, .03, .4), .05)
    return sala(x, .08, .3, 6500)
if __name__ == '__main__':
    p = sys.argv[1]
    for nome, f, i, laco, cauda, pico in S.SONS:
        S.r = np.random.default_rng(zlib.crc32(nome.encode())); x = S.salva(p, nome, f(i), laco, cauda, .8)*pico/.8      # salva() exige pico cheio; os baixos saem baixos de proposito
        with wave.open('%s/%s.wav' % (p, nome), 'wb') as w: w.setparams((1, 2, SR, 0, 'NONE', '')); w.writeframes(np.round(x*32767).astype('<i2').tobytes())
        S.mede(nome, x, laco)
    with zipfile.ZipFile(p+'/Sons3.zip', 'w', zipfile.ZIP_DEFLATED) as z: [z.write('%s/%s.wav' % (p, s[0]), s[0]+'.wav') for s in S.SONS]
