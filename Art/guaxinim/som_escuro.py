"""O que se ouve quando a luz acaba (sintese, sem amostras de terceiros).  python3 som_escuro.py pasta"""
import sys, wave, zlib
import numpy as np
import som_loja as S
from som_loja import SR, T_, U, som, filtro, poe, sala, modos, casca, golpe, sopro, crepita, adere, lento, voz, curva, folego, ruido, longe, pi2
S.SONS.clear()
@som('EscuroPasso', 3, cauda=True, pico=.70)         # pe descalco e molhado: carne, estalo d'agua, descola. E para.
def _(i):
    x = np.zeros(int((3.4, 2.6, 3.8)[i-1]*SR)); em = .05
    for k in range((3, 2, 3)[i-1]):
        g = U(.8, 1)*(1 if k < 2 else .8); f = U(62, 80); poe(x, em, golpe(f*1.7, f, .045), .75*g); poe(x, em, sopro(.10, 180, 1300, .003, .022), .8*g); poe(x, em+U(.004, .012), sopro(.05, 1400, 5200, .001, .010), .28*g)
        poe(x, em+U(.05, .09), crepita(.16, np.linspace(420, 60, int(round(.16*SR))), 900, 6500, .0016), .16*g); poe(x, em+U(.22, .30), sopro(.07, 500, 3200, .03, .012), .13*g)      # a sola descola do piso
        em += U(.78, 1.12)
    return sala(x, .32, .75, 3600)
@som('EscuroUnha', 2, cauda=True, pico=.60)          # quatro unhas sem pressa numa prateleira de metal
def _(i):
    d = (2.6, 3.4)[i-1]; n = int(d*SR); x = np.zeros(int((d+.8)*SR)); a = curva(n, [0, .08, .35, .5, .62, .95, 1], [0, .8, .6, .25, .8, 1, 0])
    for k in range(4): taxa = curva(n, [0, .3, .5, .7, 1], [70, 105, 48, 90, 150])*U(.8, 1.3)*(1+.18*lento(n, 6)); poe(x, .02+k*U(.02, .06), adere(taxa, casca(U(900, 1500), 9, .47, .035, .25, .3), .25)*a, .30)
    poe(x, .02, filtro(ruido(d), 2500, 8000)*a*(.6+.4*lento(n, 14)), .05); poe(x, d-.02, casca(620, 10, .5, .16, .3), .22)       # a unha cai da quina
    return sala(x, .30, .7, 5000)
@som('EscuroLata', 2, cauda=True, pico=.70)          # cai, quica, rola cada vez mais devagar, encosta em alguma coisa
def _(i):
    d = (3.0, 4.0)[i-1]; x = np.zeros(int((d+1.2)*SR)); f = (820, 640)[i-1]; em, v, h = .03, 1., .30
    for k in range(5): poe(x, em, casca(f*U(.96, 1.05), 11, .55, .05, .35, .4), .75*v); poe(x, em, golpe(210, 130, .02), .5*v); em += h; h *= .58; v *= .55
    n = int((d-em)*SR); giro = curva(n, [0, .5, .85, 1], [7.5, 4.2, 1.7, .5]); fase = pi2*np.cumsum(giro)/SR; am = curva(n, [0, .1, .7, 1], [.5, 1, .55, .1])*(.55+.45*np.cos(fase)**2)
    r_ = adere(giro*13, casca(f*.8, 7, .6, .018, .6, .6), .35)*am; poe(x, em, r_, .16); poe(x, em, filtro(ruido(n/SR), 250, 1500)*am, .10)
    poe(x, d, casca(f, 9, .55, .035, .6), .34); poe(x, d+.004, golpe(150, 95, .03), .35)                                      # parou em algo macio demais para ser parede
    return sala(x, .34, .9, 4500)
@som('EscuroRespira', 2, cauda=True, pico=.42)       # colado na orelha, quase sem sala: puxa o ar, molhado, e segura
def _(i):
    d = (2.3, 3.0)[i-1]; x = np.zeros(int((d+1.6)*SR)); n = int(d*SR)
    poe(x, .05, folego(d, [((420, 780), 3, 1), ((1150, 1700), 4, .8), ((2500, 3300), 5, .45)], (.75, .18), 200, 9000), .9); poe(x, .05, crepita(d, np.interp(np.arange(int(round(d*SR)))/SR, [0, d*.4, d], [12, 60, 150]), 700, 4200, .002)*curva(int(round(d*SR)), [0, .3, .9, 1], [.1, .5, 1, 0]), .20)
    poe(x, .05, voz(curva(n, [0, .6, 1], [52, 60, 74]), curva(n, [0, .4, .9, 1], [0, .3, .8, 0]), [(320, 3, 1), (900, 5, .3)], .5, .85), .10)
    poe(x, d+.12, modos([900, 2100], [.006, .003], [1, .5], .6), .10); poe(x, d+.55, crepita(.3, 30, 800, 3500, .002), .12)      # engole. nao solta.
    return sala(x, .05, .25, 6000)
@som('EscuroBatida', 2, cauda=True, pico=.70)        # de dentro da geladeira. alguem que nao tem pressa de sair
def _(i):
    x = np.zeros(int(3.6*SR))
    for em, g in (((.05, .85), (.62, 1.), (1.75, .7)), ((.05, .7), (1.05, .75), (1.38, 1.)))[i-1]:
        poe(x, em, golpe(130, 58, .07), g); poe(x, em, casca(118*U(.97, 1.03), 13, .63, .13, 1.6, .75), .55*g); poe(x, em, sopro(.06, 120, 900, .002, .014), .5*g); poe(x, em+.03, crepita(.22, 90, 1500, 6000, .0009), .06*g)   # borracha e prateleira tremem
    return sala(filtro(x, 45, 2600), .38, 1.0, 2800)
@som('EscuroRiso', 2, cauda=True, pico=.50)          # ouviu guaxinim e tentou fazer igual; a garganta e errada
def _(i):
    x = np.zeros(int(2.6*SR)); em = .08; N = (9, 7)[i-1]
    for k in range(N):
        d = U(.055, .08); m = int(d*SR); f = (430 if i == 1 else 350)*(1+.10*np.sin(k*1.9))*(1-.035*k)
        poe(x, em, voz(f*curva(m, [0, .35, 1], [.80, 1.18, .72]), np.sin(np.pi*np.linspace(0, 1, m))**.7, [(760, 4, 1), (1900, 6, .7), (3100, 7, .35)], .28, .75, .8), .55*(1-.05*k)); poe(x, em, crepita(d, 140, 900, 4000, .0015), .14)
        em += d+(U(.035, .055) if k != N-3 else .34)                                                                          # erra o ritmo no fim
    m = int(.42*SR); poe(x, em+.05, voz(curva(m, [0, .3, 1], [118, 96, 70]), curva(m, [0, .2, 1], [0, 1, 0]), [(420, 3, 1), (1100, 5, .4)], .35, .85), .40)      # a voz de verdade
    return sala(x, .20, .55, 4200)
@som('EscuroPorta', 2, cauda=True, pico=.62)         # porta da camara fria, la no fundo
def _(i):
    d = (1.9, 2.7)[i-1]; x = np.zeros(int((d+2.6)*SR)); n = int(d*SR); taxa = curva(n, [0, .25, .45, .6, .85, 1], [24, 62, 38, 85, 130, 60] if i == 1 else [16, 30, 70, 44, 58, 24])*(1+.12*lento(n, 5))
    poe(x, .05, adere(taxa, modos(np.array([310, 655, 1010, 1540, 2230]), [.05, .04, .03, .02, .012], [1, .9, .7, .5, .3], .6), .10)*curva(n, [0, .1, .5, .9, 1], [0, .7, .45, 1, .1]), .32)
    t = d+(.25 if i == 1 else .6); poe(x, t, golpe(95, 41, .16), 1.3); poe(x, t, casca(74, 10, .6, .20, 2.2, .8), .55); poe(x, t+.09, modos([480, 1130, 1900], [.05, .03, .02], [1, .6, .4], .5), .28)   # baque e trinco
    return longe(x, 1500, 1.9)
@som('EscuroSussurro', 3, cauda=True, pico=.38)      # silabas sem palavra, no ritmo de quem chama um amigo
def _(i):
    x = np.zeros(int(2.9*SR)); em = .05; V = {'a': (780, 1300, 2600), 'e': (520, 1850, 2600), 'i': (330, 2250, 3000), 'o': (500, 950, 2500), 'u': (360, 800, 2300)}
    for s in (('v', 'e', ' ', 'k', 'a', 's', 'i', '_', 's', 'o', ' ', 'v', 'e'), ('e', 'i', '_', 'k', 'e', 's', ' ', 'a', 'k', 'i', 's'), ('s', 'a', 'i', '_', 'n', 'u', ' ', 's', 'a', 'i', ' ', 'k', 'o'))[i-1]:
        if s == ' ': em += .06
        elif s == '_': em += U(.26, .42)
        elif s == 's': poe(x, em, folego(.15, [(5400, 1.6, 1), (7600, 2, .7)], (.4, .3), 2800, 11000), .20); em += .10
        elif s == 'k': em += .05; poe(x, em, sopro(.05, 1300, 4200, .001, .010), .28); em += .03
        elif s in 'vn': poe(x, em, folego(.09, [(300, 3, 1), (1400, 3, .5)], (.5, .4), 150, 5000), .25); em += .06
        else:
            d = U(.15, .24); a = V[s]; b = V['aeiou'[int(U(0, 5))]]; fo = [((p, p+.35*(q-p)), Q, g) for p, q, Q, g in zip(a, b, (5, 7, 8), (1, .8, .45))]; poe(x, em, folego(d, fo, (.35, .4), 200, 8500), .62); m = int(d*SR)
            poe(x, em, voz(curva(m, [0, 1], [U(88, 100), U(66, 76)]), np.sin(np.pi*np.linspace(0, 1, m)), [(a[0], 4, 1), (a[1], 6, .5)], .5, .9), .05); em += d*.8                              # um fio de voz grave por baixo entrega que nao e ninguem
    y = .75*x; k = int(.031*SR); y[k:] += .45*x[:-k]; return sala(y, .16, .6, 5200)                                            # duas bocas quase juntas
@som('CamaEscuro', laco=True, pico=.34)              # 20 s: escuridao com motor de geladeira morrendo ao longe
def _(i):
    D = 20.; n = int(D*SR); t = T_(D); c = lambda f: np.round(f*D)/D; lfo = lambda k, p: np.sin(pi2*k*t/D+p)                 # tudo fecha ciclos inteiros em 20 s
    x = .38*np.sin(pi2*c(36.6)*t+.7*lfo(3, 0))*(.6+.4*lfo(2, 1)); x += .30*np.sin(pi2*c(49.2)*t)+.28*np.sin(pi2*c(49.55)*t+1)+.10*np.sin(pi2*c(98.4)*t)*(.6+.4*lfo(5, 2))+.05*np.sin(pi2*c(147.9)*t)*(.5+.5*lfo(3, 4))
    x += filtro(ruido(D), 28, 130, True)*.9*(.7+.3*lfo(3, 2)); x += filtro(ruido(D), 160, 700, True)*.45*(.6+.4*lfo(2, 5)); x += filtro(ruido(D), 1200, 4200, True)*.06*(.55+.45*lfo(1, 3))
    y = np.zeros(n)
    for em in (1.7, 6.9, 8.05, 13.6, 18.3): f = U(900, 1500); m = T_(.12); poe(y, em, np.sin(pi2*(f*m+f*1.6*m*m))*np.exp(-m/.022)*np.clip(m/.001, 0, 1), U(.10, .2), True)      # pinga, sem ritmo
    for em in (4.4, 11.2, 16.1): poe(y, em, casca(U(180, 260), 8, .6, .09, 2., .8), U(.05, .09), True)                          # o metal da loja esfriando
    return x+sala(y, 1.2, 1.8, 2600, volta=True)
if __name__ == '__main__':
    for nome, f, i, laco, cauda, pico in S.SONS:
        S.r = np.random.default_rng(zlib.crc32(nome.encode())); x = S.salva(sys.argv[1], nome, f(i), laco, cauda, .8)*pico/.8      # salva() exige pico cheio; aqui o sussurro sai baixo de proposito
        with wave.open('%s/%s.wav' % (sys.argv[1], nome), 'wb') as w: w.setparams((1, 2, SR, 0, 'NONE', '')); w.writeframes(np.round(x*32767).astype('<i2').tobytes())
        S.mede(nome, x, laco)
