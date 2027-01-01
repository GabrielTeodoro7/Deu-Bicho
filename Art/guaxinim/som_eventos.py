"""Sons dos acontecimentos da noite (sintese, sem amostras de terceiros).  python3 som_eventos.py pasta   (grava tambem Sons2.zip)"""
import sys, zipfile, zlib
import numpy as np
import som_loja as S
from som_loja import SR, T_, U, som, filtro, poe, sala, modos, casca, golpe, sopro, crepita, adere, lento, voz, curva, folego, ruido, longe, pi2
S.SONS.clear()
hz = lambda m: 440*2**((m-69)/12)
def bolha(f, d, sobe=1.2): t = T_(d); return np.sin(pi2*(f*t+f*sobe*t*t/d/2))*np.exp(-t/(d*.28))*np.clip(t/.0012, 0, 1)
@som('AguaSobe', laco=True)                          # agua entrando por baixo das gondolas e o ralo que nao da conta
def _(i):
    D = 12.; n = int(D*SR); t = T_(D); lfo = lambda k, p: np.sin(pi2*k*t/D+p); y = np.zeros(n)
    x = filtro(ruido(D), 90, 480, True)*.55*(.8+.2*lfo(3, 0))+filtro(ruido(D), 480, 1900, True)*.30*(.75+.25*lfo(2, 1))+filtro(ruido(D), 1900, 7000, True)*.12*(.7+.3*lfo(5, 2))
    for _ in range(620): f = np.exp(U(np.log(260), np.log(2600))); poe(y, U(0, D), bolha(f, 18/f+.01, U(.3, 1.4)), U(.03, .16)*(500/f)**.3, True)
    for em in (2.2, 6.1, 9.7):                       # o ralo engasga: bolhas grandes que aceleram
        q = em
        for k in range(15): f = U(85, 170)*(1+.05*k); poe(y, q % D, bolha(f, U(.07, .12), 1.1), U(.35, .6), True); q += U(.05, .13)*(1.15-.04*k)
    return sala(x*.5+y, .22, .7, 5000, volta=True)
@som('Trovao', 3, cauda=True)                        # estalo (so no primeiro, que caiu perto) e o ronco que rola pelas nuvens
def _(i):
    d = (6., 7., 5.5)[i-1]; n = int(d*SR); x = np.zeros(n)
    if i == 1: [poe(x, .02+e, sopro(U(.05, .12), 250, 9000, .0006, U(.012, .03)), .45*g) for e, g in ((0, .8), (.05, .5), (.09, .9), (.16, .45), (.24, .3))]
    for k in range(9): em = .05+(k/9)**1.2*d*.62; m = U(.7, 1.5); poe(x, em, filtro(ruido(m), 24, U(110, 260)/(1+.12*k))*np.hanning(int(round(SR*m)))**.7, U(.7, 1.6)*(1-k/11)*(1.8 if i != 1 and k == 1 else 1))
    x += filtro(ruido(d), 30, 420)[:n]*curva(n, [0, .04, .3, 1], [0, .22, .12, 0])*(.7+.3*lento(n, 5)); return sala(x, .55, 2.2, 1800)
@som('ChuvaTelhado', laco=True)                      # chuva grossa em telha de zinco, ouvida de dentro
def _(i):
    D = 15.; n = int(D*SR); t = T_(D); g = 1+.22*np.sin(pi2*2*t/D)+.12*np.sin(pi2*5*t/D+1); m = 4096
    e = np.zeros(n); k = 9000; np.add.at(e, S.r.integers(0, n, k), np.minimum(S.r.pareto(2.4, k)+.2, 6)*S.r.choice([-1, 1], k)); ir = modos([340, 720, 1180, 1900, 2900, 4100], [.020, .014, .010, .006, .004, .003], [.9, 1, .8, .6, .4, .25], .25)
    x = np.fft.irfft(np.fft.rfft(e*g)*np.fft.rfft(ir, n), n); x = x/x.std()*.5+filtro(ruido(D), 300, 2600, True)*.28*g+filtro(ruido(D), 60, 220, True)*.35
    for _ in range(26): poe(x, U(0, D), casca(U(260, 420), 7, .6, .05, .6, .5), U(.5, 1.3), True)                          # pingo gordo da calha
    return sala(filtro(x, 70, 5200, True), .25, 1.1, 3200, volta=True)
@som('LanternaMorre')                                # mau contato, zumbido que desafina, o filamento esfria
def _(i):
    d = 1.5; n = int(d*SR); t = T_(d); x = np.zeros(n); liga = np.ones(n)
    for a, b in ((.22, .30), (.41, .44), (.58, .74), (.86, .90), (1.02, 1.5)): liga[int(a*SR):int(b*SR)] = 0
    for em in (.22, .30, .41, .44, .58, .74, .86, .90, 1.02): poe(x, em, modos([2600, 5200, 8100], [.003, .002, .0012], [1, .7, .5], .15), U(.35, .6)); poe(x, em, crepita(.05, 500, 1500, 9000, .0006), .16)
    l = np.convolve(liga, np.ones(200)/200, 'same'); f = curva(n, [0, .15, .4, .6, .7, 1], [118, 121, 112, 98, 70, 60]); p = pi2*np.cumsum(f)/SR; x += .16*l*(np.sin(p)+.7*np.sin(3*p)+.45*np.sin(7*p)+.3*np.sin(13*p))*(.8+.2*lento(n, 30))
    poe(x, 1.03, modos([6300, 7450], [.09, .06], [1, .6], .2), .10); poe(x, 1.16, modos([3900], [.03], [1], .2), .08); return sala(x, .08, .25, 7000)
@som('CaminhaoRe', cauda=True)                       # do outro lado do portao da doca
def _(i):
    d = 6.; n = int(d*SR); f = curva(n, [0, .5, .72, .8, 1], [27, 25, 31, 21, 20])*(1+.02*lento(n, 7)); motor = adere(f*3, modos([58, 96, 145, 230, 410], [.035, .03, .02, .012, .006], [1, .9, .7, .4, .25], 2.), .10)
    x = motor*.5+filtro(ruido(d), 60, 380)[:n]*.12
    for k in range(6): m = int(.42*SR); q = np.arange(m)/SR; poe(x, .25+k*.84, (np.sin(pi2*1240*q)+.35*np.sin(pi2*3720*q)+.12*np.sin(pi2*6200*q))*np.clip(np.minimum(q, q[-1]-q)/.006, 0, 1), .62)
    poe(x, 5.0, sopro(.75, 700, 8000, .008, .20), 1.5); poe(x, 5.02, golpe(80, 50, .08), 1.0); return longe(x, 2300, 1.4, .8, .5)
@som('PortaoDesce', cauda=True)                      # lamina por lamina, e o chao
def _(i):
    x = np.zeros(int(3.*SR)); em = .04; k = 0
    while em < 1.12: poe(x, em, casca(U(210, 260), 10, .55, .05, .5, .5), U(.28, .45)*(.6+.5*em)); poe(x, em, sopro(.03, 700, 5000, .001, .008), .20); em += .085-.052*em/1.12+U(-.004, .004); k += 1
    m = int(1.1*SR); poe(x, .04, filtro(ruido(1.1), 120, 1100)[:m]*np.linspace(.3, 1, m), .30)
    poe(x, 1.16, golpe(120, 44, .12), 1.6); poe(x, 1.16, casca(88, 16, .6, .30, 1.4, .6), 1.0); poe(x, 1.16, sopro(.10, 200, 6000, .001, .03), .8); poe(x, 1.24, golpe(90, 50, .06), .5)
    for q in range(7): poe(x, 1.30+q*.06*U(.8, 1.2), casca(230, 9, .55, .05, .4), .26*.72**q)
    return sala(x, .32, 1.1, 4200)
@som('PortaBate', 2, cauda=True)                     # vaivem do deposito: bate, volta, bate menos. nao tem vento la dentro
def _(i):
    x = np.zeros(int(3.8*SR)); em, v, h = .05, 1., (.62, .74)[i-1]
    for k in range((5, 4)[i-1]):
        poe(x, em, golpe(150, 74, .05), .9*v); poe(x, em, casca(165, 11, .6, .07, 1.2, .7), .5*v); poe(x, em, sopro(.05, 200, 2600, .002, .014), .4*v)
        m = int(h*.7*SR); poe(x, em+h*.2, adere(curva(m, [0, .5, 1], [90, 230, 120])*U(.9, 1.1), modos([1150, 1780, 2600], [.02, .013, .008], [1, .7, .4], .3), .08)*np.hanning(m), .055*v+.02); em += h; h *= .86; v *= .60
    return sala(x, .30, .8, 3800)
@som('Psiu', cauda=True)                             # chama voce, e o resto da frase nao e pra voce
def _(i):
    x = np.zeros(int(2.*SR)); poe(x, .04, sopro(.03, 500, 4000, .001, .006), .5); poe(x, .055, folego(.34, [((5200, 6400), 1.6, 1), (8200, 2, .7)], (.12, .55), 3000, 12000), .8); poe(x, .40, modos([1700, 3000], [.004, .003], [1, .5], .3), .22)
    em = .82
    for d, f, a in ((.13, 74, 620), (.10, 80, 430), (.17, 68, 720), (.09, 71, 380), (.30, 60, 560)): m = int(d*SR); poe(x, em, voz(curva(m, [0, .3, 1], [f*.94, f, f*.8]), np.sin(np.pi*np.linspace(0, 1, m))**.6, [(np.linspace(a, a*.8, m), 4, 1), (1150, 5, .45), (2400, 6, .12)], .30, .92), .55); em += d*.95+U(.01, .05)
    return sala(x, .10, .35, 6500)
@som('JingleOferta', laco=True)                      # caixinha de musica de 9,90 grudada na prateleira
def _(i):
    D = 6.; x = np.zeros(int(D*SR)); b = D/16
    def lam(m, g): f = hz(m)*2**(U(-22, 22)/1200); return modos([f, f*1.006, f*2.76, f*5.4], [.55, .45, .10, .04], [1, .5, .30, .12], .3)*g
    for q, m in ((0, 79), (1, 76), (2, 72), (3, 76), (4, 81), (5.5, 79), (6, 77), (7, 74), (8, 76), (9, 79), (10, 84), (11, 83), (12, 79), (13.5, 77), (14, 74), (15, 71)): poe(x, q*b+U(0, .012), lam(m, .5), 1, True); poe(x, q*b, sopro(.012, 2500, 9000, .0005, .003), .07, True)
    for q, m in ((0, 60), (2, 64), (4, 65), (6, 62), (8, 60), (10, 57), (12, 55), (14, 59)): poe(x, q*b, lam(m, .30), 1, True)
    n = len(x); y = np.interp((np.arange(n)+SR*.0022*np.sin(pi2*2*np.arange(n)/n)) % n, np.arange(n+1), np.r_[x, x[0]])          # corda que nao puxa igual
    return sala(filtro(y, 500, 6500, True), .10, .3, volta=True)
@som('ImpostorEstalo', cauda=True)                   # o pescoco se arruma embaixo da voz de guaxinim
def _(i):
    x = np.zeros(int(2.*SR)); em = .10
    for k in range(7): d = U(.05, .09); m = int(d*SR); poe(x, em, voz(curva(m, [0, .4, 1], [390, 560-45*k, 300]), np.sin(np.pi*np.linspace(0, 1, m))**.7, [(820, 4, 1), (2100, 6, .7), (3300, 7, .3)], .25, .7, .8), .42); em += d+(.05 if k != 3 else .24)
    m = int(.34*SR); poe(x, em, voz(curva(m, [0, .5, 1], [320, 150, 82]), np.hanning(m), [(560, 4, 1), (1300, 5, .5)], .3, .9), .40)
    for em, g in ((.46, .5), (.50, .7), (.78, .9), (.81, .6), (.835, .8), (1.22, 1.), (1.25, .7), (1.30, .4), (1.52, .8)): poe(x, em, modos(U(.85, 1.2)*np.array([620, 1350, 2500, 4200]), [.010, .006, .004, .002], [1, .9, .7, .4], .25), g); poe(x, em, golpe(240, 130, .009), .5*g)
    return sala(x, .13, .4, 5500)
@som('ContratoCarimbo')
def _(i):
    x = np.zeros(int(1.2*SR)); m = int(round(.30*SR)); poe(x, .02, crepita(.30, curva(m, [0, .5, 1], [80, 420, 60]), 1200, 9000, .0009), .22); poe(x, .02, filtro(ruido(.30), 1800, 8000)*np.hanning(m), .06)
    poe(x, .50, golpe(170, 62, .055), 1.2); poe(x, .50, modos([135, 290, 460, 820], [.05, .035, .02, .01], [1, .7, .5, .3], 1.5), .8); poe(x, .50, sopro(.05, 300, 3500, .001, .010), .5); poe(x, .70, sopro(.09, 900, 5000, .03, .02), .12)      # a tinta descola
    return sala(x, .16, .45, 4500)
if __name__ == '__main__':
    p = sys.argv[1]
    for nome, f, i, laco, cauda, pico in S.SONS: S.r = np.random.default_rng(zlib.crc32(nome.encode())); S.mede(nome, S.salva(p, nome, f(i), laco, cauda, pico), laco)
    with zipfile.ZipFile(p+'/Sons2.zip', 'w', zipfile.ZIP_DEFLATED) as z: [z.write('%s/%s.wav' % (p, s[0]), s[0]+'.wav') for s in S.SONS]
