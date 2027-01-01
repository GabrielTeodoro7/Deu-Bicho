"""Sons da Promotora e o arroto de quem aceitou a amostra (sintese, sem amostras de terceiros).  python3 som_promotora.py pasta [prefixo]
Usa as ferramentas de som_loja.py."""
import sys, zlib
import numpy as np
import som_loja as S
from som_loja import SR, T_, U, som, filtro, poe, sala, modos, golpe, sopro, crepita, lento, voz, curva, folego, ruido, pi2
S.SONS.clear()                                              # so os sons deste arquivo
hz = lambda m: 440*2**((m-69)/12)
def corta(x, s): n = int(round(s*SR)); return np.pad(x, (0, max(0, n-len(x))))[:n]
def nota(x, em, d, m0, m1, amp=1., boca=0.):                # cantarolar de boca fechada: nasal, com um fio de ar
    n = int(d*SR); t = T_(d)[:n]; f = curva(n, [0, .18, .7, 1], [hz(m0-.6), hz(m0), hz(m0), hz(m1)])*(1+.013*np.sin(pi2*5.6*t)*np.clip(t/.15, 0, 1))
    poe(x, em, voz(f, np.sin(np.pi*np.linspace(0, 1, n))**.45, [(270+350*boca, 4, 1), (1050+300*boca, 6, .25+.4*boca), (2500, 7, .12)], .12, .12, 1.3), amp)
def risada(x, em, f0, n, passo, cai, amp=.8):               # "hi hi hi" de quem ja riu disso o dia todo
    for k in range(n):
        d = passo*.62; m = int(d*SR); F = f0*cai**k*curva(m, [0, .3, 1], [.92, 1.10, .84]); g = amp*(.9**k)*U(.85, 1.1)
        poe(x, em-.03, folego(.07, [(2300, 2, 1), (4200, 2, .7)]), .28*g); poe(x, em, voz(F, np.sin(np.pi*np.linspace(0, 1, m))**.6, [(360, 5, 1), (2350, 7, .7), (3100, 7, .5)], .22, .15, 1.), g); em += passo*U(.94, 1.07)
    return em

@som('PromotoraGrito')
def _(i):
    x = np.zeros(int(2.4*SR)); s = lambda em, d, fo, g, a=250, b=8000, forma=(.4, .1): poe(x, em, folego(d, fo, forma, a, b), g)
    s(.0, .13, [((680, 760), 4, 1), ((1250, 1150), 5, .7), (2700, 5, .3)], .30)                                              # a-
    poe(x, .10, voz(curva(int(.08*SR), [0, 1], [205, 190]), np.hanning(int(.08*SR)), [(260, 4, 1), (1000, 6, .2)], .4), .07)  # -m-
    s(.16, .13, [((480, 520), 4, 1), ((860, 950), 5, .7), (2500, 5, .2)], .34); s(.27, .13, [((6200, 6800), 1.6, 1), (8800, 2, .7)], .22, 3500, 12000, (.5, .0))        # -os-
    poe(x, .425, sopro(.05, 2200, 8000, .0008, .007), .30); poe(x, .455, modos([1500, 2600], [.004, .003], [1, .5], .4), .05)  # -tr-
    s(.44, .40, [((700, 900), 4, 1), ((1180, 1450), 4, .9), ((2600, 3000), 4, .6)], .55, 250, 9000, (.95, .3))               # -aaaaa, enchendo
    e = .62; d = 1.60; n = int(d*SR); t = T_(d)[:n]; sobe = curva(n, [0, .10, .20, .30, .62, .85, 1], [240, 620, 1480, 1720, 1890, 1540, 760]); treme = 1+.045*lento(n, 27)+.03*np.sin(pi2*11*t)*np.clip(t/.4, 0, 1)
    racha = 1-.40*((t > .52) & (t < .575) | (t > .93) & (t < .965) | (t > 1.16) & (t < 1.23))                                    # a voz quebra uma oitava abaixo
    a = curva(n, [0, .10, .18, .72, .90, 1], [.05, .35, 1, 1, .7, 0]); fo = [(curva(n, [0, .25, 1], [850, 1500, 1150]), 2.5, 1), (curva(n, [0, .25, 1], [1500, 2900, 2500]), 3.5, 1), (4100, 4, .7)]
    g = voz(sobe*treme*racha, a, fo, .16, .55, .55); g2 = voz(sobe*1.059*(1+.03*lento(n, 13)), a, fo, .10, .75, .6); baixo = voz(sobe*.25, a, [(700, 2, 1), (1600, 3, .6)], .2, .8, .5)
    rasga = filtro(ruido(d)[:n], 1800, 9000)*a*(.35+.65*np.abs(np.sin(pi2*np.cumsum(sobe*.125)/SR)))                               # garganta raspando em subharmonico
    y = g/np.std(g)+.6*g2/np.std(g2)+.45*baixo/np.std(baixo)+.38*rasga/np.std(rasga); y = np.tanh(y*1.7)+.35*np.tanh(filtro(y, 2200, 7000)*4); poe(x, e, y*a**.35, .85)
    x = sala(x*curva(len(x), [0, .25, .31, 1], [2.6, 3.4, 1, 1]), .22, .7, 6500); return corta(np.tanh(x*1.5), 2.2)

@som('PromotoraOferta', 3)
def _(i):
    x = np.zeros(int(2.2*SR))
    if i == 1:                                              # jingle de comercial, a ultima nota erra feio
        for em, d, m, m1, g in ((.02, .24, 67, 67, .8), (.27, .20, 71, 71, .8), (.48, .22, 74, 74.2, .9), (.74, .75, 77.55, 76.1, 1.)): nota(x, em, d, m, m1, g)
    elif i == 2: em = risada(x, .05, 520, 6, .135, .965); poe(x, em+.06, folego(.38, [((1200, 2000), 3, 1), (3600, 3, .5)], (.75, .3)), .45)                       # ri e puxa o ar pelos dentes
    else: nota(x, .02, .55, 69, 72.4, .9); nota(x, .50, .30, 72.4, 65.5, .8, .6); risada(x, .92, 690, 4, .11, 1.07, .75)     # a risada sobe em vez de cair
    n = len(x); w = 1+.006*np.sin(pi2*.8*np.arange(n)/SR); x = np.interp(np.cumsum(w)-w[0], np.arange(n), x); return sala(x, .2, .5, 5500)

@som('PromotoraSalto', 2)
def _(i):
    x = np.zeros(int(.5*SR)); f = (1, .91)[i-1]
    poe(x, .002, golpe(620*f, 310*f, .007), 1.); poe(x, .002, modos(np.array([1650, 2480, 3900])*f, [.007, .005, .003], [1, .7, .4], .25), .8); poe(x, .002, sopro(.05, 1500, 8000, .0005, .004), .5)      # capinha do salto
    em = (.052, .061)[i-1]; poe(x, em, golpe(260, 150, .012), .42); poe(x, em, sopro(.08, 400, 2600, .002, .012), .30); return sala(x, .22, .5, 6000)

@som('Arroto', 3)
def _(i):
    d = (.50, .54, .46)[i-1]; n = int(d*SR); f = ([0, .15, .6, 1], [92, 128, 104, 70]) if i == 1 else ([0, .3, .55, .7, 1], [118, 92, 84, 122, 80]) if i == 2 else ([0, .5, 1], [150, 185, 240])
    F = curva(n, *f)*(1+.16*lento(n, 26)); a = curva(n, [0, .05, .55, .88, 1], [0, 1, .85, .5, 0])*(1-.35*np.abs(lento(n, 19)))
    y = voz(F, a, [(curva(n, [0, .35, 1], (([430, 780, 420]), ([520, 700, 380]), ([600, 900, 700]))[i-1]), 4, 1), (curva(n, [0, .4, 1], [1000, 1500, 950]), 5, .7), (2900, 5, .25)], .10, .85, .55); x = np.zeros(int(.6*SR)); poe(x, .01, np.tanh(y/np.std(y)*.8))
    for _ in range(9): m = int(U(.010, .026)*SR); q = U(240, 620); poe(x, U(.02, d), np.sin(pi2*np.cumsum(np.linspace(q, q*U(1.4, 2.1), m))/SR)*np.hanning(m), U(.10, .35))                    # gas subindo
    if i == 2: poe(x, .50, golpe(420, 230, .012), .5)                                                                       # a boca fecha
    return corta(sala(x, .10, .28), .6)
if __name__ == '__main__':
    for nome, f, i, laco, cauda, pico in S.SONS:
        if nome.startswith(sys.argv[2] if len(sys.argv) > 2 else ''): S.r = np.random.default_rng(zlib.crc32(nome.encode())); S.mede(nome, S.salva(sys.argv[1], nome, f(i), laco, cauda, .891 if nome == 'PromotoraGrito' else pico), laco)
