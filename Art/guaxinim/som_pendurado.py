"""Sons do Pendurado (sintese, sem amostras de terceiros).  python3 som_pendurado.py pasta"""
import sys, zlib
import numpy as np
import som_loja as S
from som_loja import SR, T_, U, som, poe, sala, modos, golpe, sopro, adere, lento, voz, curva, folego
S.SONS.clear()
@som('PenduradoTeto', 4)                             # mao espalmada no forro: chapa que cede e estala
def _(i):
    x = np.zeros(int(1.1*SR)); f = (92, 118, 78, 104)[i-1]; c = modos(f*np.array([1, 2.3, 3.7, 5.9, 8.8, 13]), [.16, .12, .08, .05, .03, .02], [1, .8, .5, .4, .25, .2], 1.2)
    poe(x, .01, c, .8); poe(x, .012, sopro(.05, 900, 5000, .001, .008), .22)
    n = int(.42*SR); poe(x, .16, adere(curva(n, [0, .4, 1], [38, 90, 30]), modos(np.array([610, 940, 1530])*f/92, [.02, .015, .01], [1, .6, .4], .3), .4)*curva(n, [0, .3, 1], [.1, 1, 0]), .22)
    for k in range(3): poe(x, U(.02, .5), sopro(.03, 2500, 9000, .001, .006), .06)          # po caindo
    return sala(x, .42, .8, 3200)
@som('PenduradoDesce')                               # corda, junta e um folego comprido puxado para dentro: 3,5 s de aviso
def _(i):
    x = np.zeros(int(3.6*SR)); o = modos([430, 700, 1130, 1880], [.03, .02, .014, .008], [1, .7, .5, .3], .4)
    for em, d, g in ((.35, .40, .9), (1.30, .42, 1.), (2.45, .62, 1.1)): n = int(d*SR); poe(x, em, adere(curva(n, [0, .5, 1], [26, 74, 34]), o, .3)*curva(n, [0, .25, 1], [.1, 1, 0]), .34*g); poe(x, em+d, golpe(170, 95, .03), .30*g); poe(x, em+d*.6, modos([1250, 2100], [.006, .004], [1, .5], .2), .35*g)
    n = int(3.3*SR); poe(x, .1, folego(3.3, [((520, 940), 5, 1), ((1500, 2300), 7, .8), (3600, 6, .5)], (.86, .35), 300, 8000)*(1-.45*(np.sin(2*np.pi*curva(n, [0, 1], [13, 31])*T_(3.3)[:n]) > .1)), .30)
    return sala(x, .30, .7, 5200)
@som('PenduradoPega')                                # tres decimos de ar, as maos, e o guincho de quem espera ha trinta anos
def _(i):
    x = np.zeros(int(1.9*SR)); poe(x, .0, sopro(.32, 300, 3500, .22, .05), .7); poe(x, .27, golpe(210, 62, .07), 1.); poe(x, .27, sopro(.06, 700, 6000, .001, .012), .7)
    d = 1.05; n = int(d*SR); f = curva(n, [0, .08, .22, .7, 1], [310, 980, 1310, 1120, 420])*(1+.05*lento(n, 24)); a = curva(n, [0, .06, .7, 1], [0, 1, .8, 0]); poe(x, .30, voz(f, a, [(1050, 3, 1), (2400, 4, .9), (3900, 5, .5)], .38, .75, .55), .55); poe(x, .30, voz(f*.49, a, [(700, 3, 1), (1500, 4, .6)], .4, .9, .6), .35)
    return sala(x, .30, .8, 7000)
@som('PenduradoFoge')                                # quatro maos correndo no forro
def _(i):
    x = np.zeros(int(1.7*SR)); em = .02; k = 0
    while em < 1.35: f = 88*U(.85, 1.25); poe(x, em, modos(f*np.array([1, 2.3, 3.7, 6.1, 9.]), [.08, .06, .04, .03, .02], [1, .8, .5, .4, .3], 1.), .75*(1-em/1.9)); em += .062*U(.7, 1.35)*(1+.35*(k % 4 == 3)); k += 1
    return sala(x, .45, .9, 3000)
if __name__ == '__main__':
    for nome, f, i, laco, cauda, pico in S.SONS: S.r = np.random.default_rng(zlib.crc32(nome.encode())); S.mede(nome, S.salva(sys.argv[1], nome, f(i), laco, cauda, pico), laco)
