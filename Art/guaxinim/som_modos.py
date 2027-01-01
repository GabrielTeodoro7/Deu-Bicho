"""Sons dos quatro modos (sintese, sem amostras de terceiros).  python3 som_modos.py pasta"""
import sys, zlib
import numpy as np
import som_loja as S
from som_loja import SR, T_, U, som, filtro, poe, sala, modos, golpe, sopro, crepita, lento, voz, curva, folego, pi2
S.SONS.clear()
hz = lambda m: 440*2**((m-69)/12)
def canta(x, em, d, m, amp=1., boca=0., volta=False, desce=0.):   # voz grave de boca fechada, sempre um tico fora do tom
    n = int(d*SR); t = np.arange(n)/SR; m += U(-.45, .35); f = curva(n, [0, .16, .75, 1], [hz(m-1.2), hz(m), hz(m+.15), hz(m-desce)])*(1+.02*np.sin(pi2*4.3*t)*np.clip(t/.25, 0, 1))
    poe(x, em, voz(f, np.sin(np.pi*np.linspace(0, 1, n))**.4, [(300+330*boca, 4, 1), (900+350*boca, 5, .3+.4*boca), (2300, 6, .10)], .16, .30, 1.15), amp, volta)
@som('EstagiarioCantarola', laco=True, pico=.72)     # 8 s: musiquinha de quem esta feliz no primeiro dia e errou a propria melodia
def _(i):
    x = np.zeros(int(8*SR)); b = .5
    for em, d, m, boca in ((0, .8, 45, 0), (1, .45, 49, 0), (1.5, .45, 52, .2), (2, 1.3, 54, 0), (4, .8, 52, 0), (5, .45, 49, .2), (5.5, .45, 50, 0), (6, 1.5, 44, 0), (12.4, .5, 45, .6), (13, .4, 45, .9), (13.5, 1.2, 40, .4)): canta(x, em*b, d*b*1.25, m, .9, boca, True, 1.5 if d > 1 else 0)
    for em in (4.05, 4.28, 4.46, 4.72, 5.0, 5.18): canta(x, em, U(.10, .17), U(41, 47), .42, U(.3, 1), True)               # resmunga a parte que esqueceu
    poe(x, 3.55, folego(.45, [((900, 1400), 4, 1), (2600, 5, .5)], (.6, .5), 300, 7000), .30, True); poe(x, 5.75, folego(.38, [((1300, 800), 4, 1), (2400, 5, .5)], (.3, .6), 300, 6000), .24, True)
    return sala(x, .30, .6, 4200, volta=True)
@som('ContagemPrateleira')                           # contador de mao: clique seco, e ele murmurando o numero
def _(i):
    x = np.zeros(int(2*SR))
    for k, em in enumerate((.05, .42, .80, 1.30)):
        poe(x, em, modos([1750, 3300, 5200], [.006, .004, .003], [1, .8, .5], .25), .75); poe(x, em+.035, modos([1100, 2500, 4300], [.008, .004, .003], [1, .6, .4], .3), .55); poe(x, em, golpe(260, 170, .012), .35)
        if k < 3: canta(x, em+.08, U(.16, .24), U(38, 41), .42, U(.3, .9))
    canta(x, 1.36, .5, 38, .62, .5, desce=4)         # o ultimo nao bateu
    return sala(x, .14, .35, 5000)
@som('CartaoPonto')
def _(i):
    x = np.zeros(int(1.*SR)); poe(x, .02, sopro(.12, 900, 5000, .03, .04), .20)                                              # o papel entra
    poe(x, .19, golpe(190, 95, .035), .9); poe(x, .19, modos([420, 910, 1680, 2900], [.03, .02, .012, .008], [1, .8, .6, .4], .5), .8); poe(x, .215, crepita(.05, 900, 900, 6000), .25)
    poe(x, .30, modos([700, 1500, 2600], [.012, .008, .005], [1, .7, .5], .4), .45); poe(x, .36, modos([2093, 4210, 6480], [.22, .10, .05], [1, .35, .15], .3), .26)     # mola volta, sineta
    return sala(x, .16, .35)
@som('BlackFriday', cauda=True)                      # vinheta alegre de promocao, alto-falante que ja morreu uma vez
def _(i):
    d = 6.2; x = np.zeros(int(d*SR)); b = .23
    mel = [(0, 72), (1, 76), (2, 79), (3, 81), (4, 79), (6, 76), (7, 77), (8, 74), (9, 77), (10, 81), (11, 83), (12, 84), (14, 79), (15, 79), (16, 84), (18, 83), (19, 81), (20, 80)]
    for q, m in mel: n = T_(b*(1.7 if q in (4, 12, 16, 20) else .95)); poe(x, .25+q*b, sum(np.sin(pi2*hz(m)*h*n)/h**1.1 for h in (1, 2, 3, 5))*np.exp(-n/.28)*np.clip(n/.004, 0, 1), .5)
    for q, m in ((0, 48), (2, 55), (4, 48), (6, 55), (8, 50), (10, 57), (12, 48), (14, 55), (16, 53), (18, 55), (20, 44)): n = T_(b*1.6); poe(x, .25+q*b, np.sign(np.sin(pi2*hz(m)*n))*np.exp(-n/.22), .20)
    for q in range(1, 21, 2): poe(x, .25+q*b, sopro(.05, 4000, 11000, .001, .015), .30)
    t = np.arange(len(x))/SR; w = .0016*np.sin(pi2*1.7*t)*t+.0025*np.cumsum(lento(len(x), 5))/SR*8; fim = np.clip(t-(.25+20*b), 0, None); x = np.interp(t+w-.16*fim**2*2.2, t, x)     # rotacao bamba; a ultima nota despenca
    y = np.tanh(3.2*filtro(x, 420, 3300)/(np.abs(x).max()+1e-9)*1.6); y = np.round(y*18)/18; falha = np.ones(len(x))
    for em, du in ((1.42, .07), (2.33, .05), (2.42, .04), (3.61, .11), (4.6, .06)): falha[int(em*SR):int((em+du)*SR)] = .04
    falha = np.convolve(falha, np.ones(90)/90, 'same'); y = y*falha+.16*crepita(d, 60, 500, 4500)[:len(y)]+.03*np.sin(pi2*60*t)+.05*np.sin(pi2*180*t); y *= np.clip(t/.02, 0, 1)*np.clip((d-t)/.25, 0, 1)
    return sala(filtro(y, 350, 3600), .5, 1.3, 3000)
if __name__ == '__main__':
    for nome, f, i, laco, cauda, pico in S.SONS: S.r = np.random.default_rng(zlib.crc32(nome.encode())); S.mede(nome, S.salva(sys.argv[1], nome, f(i), laco, cauda, pico), laco)
