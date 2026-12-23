"""Musica, efeitos e falas de mentirinha do filme de abertura (sintese, sem amostras de terceiros, melodias proprias).
python3 som_filme.py pasta [prefixo]   (sem prefixo grava tudo, confere e faz Sons4.zip)
A melodia da familia (3-2-1-5: si la sol re) e uma so: menor e enorme na Ervilha, marcha na Montagem, violao na Van, doente na Chegada, em paz na Casa."""
import sys, wave, zipfile, zlib
import numpy as np
import som_loja as S
from som_loja import SR, T_, U, som, filtro, poe, sala, modos, casca, golpe, sopro, crepita, adere, varre, lento, voz, curva, folego, ruido, longe, corda, kalimba, linha, trinado, hz, pi2
from som_eventos import bolha                           # importar som_eventos esvazia e enche S.SONS: por isso o clear vem depois
S.SONS.clear()

# ---------- partitura ----------
def notas(txt, s, em=0., sw=.5, comp=4):                 # '71:1.5 69:.5 | 50+57:2 -:2'  (midi:tempos, + acorde, - pausa) -> (midis, inicio, duracao) em s
    b = 0.; w = lambda b: em+s*(np.floor(b)+(lambda q: q*2*sw if q < .5 else sw+(q-.5)*2*(1-sw))(b % 1))
    for c in txt.split('|'):
        ini = b
        for q in c.split():
            m, d = q.split(':'); d = float(d)
            if m != '-': yield [int(k) for k in m.split('+')], w(b), w(b+d)-w(b)
            b += d
        assert abs(b-ini-comp) < 1e-9, c
def toca(x, inst, txt, s, em=0., g=1., volta=False, sw=.5, corta=1., oit=0, **k):
    for ms, a, d in notas(txt, s, em, sw):
        for m in ms: poe(x, a+U(0, .009), inst(m+12*oit, d*corta, **k), g*U(.90, 1.06), volta)
def bate(x, inst, tempos_, s, em=0., g=1., volta=False):
    for b in tempos_: poe(x, em+b*s+U(0, .005), inst(), g*U(.85, 1.08), volta)
def fecha(x, d, some=.4):                                # tamanho exato, com saida
    n = int(round(d*SR)); y = np.zeros(n); y[:min(n, len(x))] = x[:n]; m = int(some*SR); y[-m:] *= np.cos(np.linspace(0, np.pi/2, m))**2; return y
def mestre(x, teto=4.2): k = teto*x.std(); return np.tanh(x/k)*k      # segura so os picos

# ---------- orquestra ----------
def serra(p):                                            # dente de serra sem serrilhado (polyBLEP); p em ciclos
    dt = np.gradient(p); q = p % 1; y = 2*q-1; a, b = q < dt, q > 1-dt; u = q[a]/dt[a]; v = (q[b]-1)/dt[b]; y[a] -= 2*u-u*u-1; y[b] -= v*v+2*v+1; return y
def naipe(m, d, k, solta, vib, desaf):                   # k musicos, cada um com seu vibrato e sua afinacao
    t = T_(d+solta); f = hz(m); y = np.zeros(len(t))
    for _ in range(k): y += serra(np.cumsum(f*2**(U(-desaf, desaf)/1200)*(1+vib*np.sin(pi2*U(4.7, 6.2)*t+U(0, 6))*np.clip(t/.35, 0, 1)))/SR+U(0, 1))
    return t, f, y/np.sqrt(k)
def arco(m, d, ata=.09, brilho=1., k=4, solta=.20):
    t, f, y = naipe(m, d, k, solta, .0038, 9); y = filtro(y+.03*filtro(ruido(d+solta), 1500, 7000)[:len(y)], .6*f, min(1500+2.6*f, 7500)*brilho); y += .7*filtro(y, 260, 520)+.5*filtro(y, 2100, 3300)
    return .34*y*np.clip(t/ata, 0, 1)**.8*np.clip((d+solta-t)/solta, 0, 1)**1.5*(.86+.14*np.clip(t/max(d, .1), 0, 1))
def coro(m, d, ata=.28):                                 # 'aaah' de catedral para uma ervilha
    t, f, y = naipe(m, d, 5, .35, .006, 14); y += .22*filtro(ruido(d+.35), 600, 5000)[:len(y)]; y = 1.5*filtro(y, 560, 860)+filtro(y, 1020, 1330)+.45*filtro(y, 2500, 3100)+.35*filtro(y, .8*f, 1.3*f+80)
    return .8*y*np.clip(t/ata, 0, 1)*np.clip((d+.35-t)/.35, 0, 1)**1.5
def metal(m, d, forca=.8, surdina=False, solta=.07):     # o brilho nasce com o sopro: harmonico alto so entra quando a nota enche
    t = T_(d+solta); f = hz(m); e = np.clip(t/(.03+.03*(1-forca)), 0, 1)*(.80+.20*np.exp(-t/.10))*np.clip((d+solta-t)/solta, 0, 1); p = pi2*np.cumsum(f*(1-.022*np.exp(-t/.022))*(1+.0045*np.sin(pi2*5.3*t+U(0, 6))*np.clip((t-.25)/.3, 0, 1)))/SR
    y = sum(np.sin(h*p+.4*h)*h**-.55/(1+(h*f/(700+2100*forca))**2)*e**(1+.16*h/forca) for h in range(1, int(min(26, 11000/f))+1))
    if surdina: y = .35*filtro(y, 250, 700)+2.6*filtro(y, 1250, 2300)+.8*filtro(y, 3000, 4500)     # surdina: tira o corpo, sobra o nariz
    return .30*y
def fole(m, d, solta=.05):                               # bandoneon: duas palhetas que quase concordam, e a oitava
    t = T_(d+solta); f = hz(m); y = sum(np.sin(pi2*f*z*h*t+h*k)*h**-.75*a/(1+(h*f/2600)**2) for k, (z, a) in enumerate(((1, 1), (1.0028, .8), (2.001, .45))) for h in range(1, int(min(14, 9000/f/z))+1))
    y += .8*filtro(y, 700, 1400); return .15*y*np.clip(t/.025, 0, 1)*np.clip((d+solta-t)/solta, 0, 1)*(.75+.25*np.sin(np.pi*np.clip(t/max(d, .05), 0, 1)))
def baixo(m, d, g=1.): y = corda(m, min(d+.15, 1.6), .12, .8, .28); return g*(filtro(y, None, 1500)+.12*np.pad(sopro(.03, 300, 1800, .001, .005), (0, len(y)))[:len(y)])
def pizz(m, d): y = corda(m, .55, .30, .30, .3); return filtro(y, 90, 3800)
def viola(m, d, b=.42): return corda(m, min(max(d, 1.)+.6, 2.6), b, 1.5)
def cavaco(m, d): return corda(m, max(d, .12)+.1, .9, .35, .12)
def piano(m, d):
    f = hz(m); h = np.arange(1, 13); h = h[h*f < 9000]; y = modos(f*h*np.sqrt(1+.0004*h*h), 1.5*(220/f)**.45/h**.7, np.abs(np.sin(np.pi*h*.12))*h**-.7, 1.6-.5*min(1, f/600), min(d+.25, 3)); return .8*y*np.clip((min(d+.25, 3)-T_(min(d+.25, 3)))/.2, 0, 1)
def vibra(m, d): f = hz(m); y = modos([f, f*3.98, f*9.6], [.8, .18, .04], [1, .18, .06], .9, min(d+.7, 3)); t = np.arange(len(y))/SR; return .7*y*(.8+.2*np.sin(pi2*5.5*t))*np.clip((t[-1]-t)/.3, 0, 1)
def sininho(m, d=0): f = hz(m); return modos([f, f*2.756, f*5.40], [.55, .20, .07], [1, .35, .15], .35)
def marimba(m, d=0): f = hz(m); return modos([f, f*3.95, f*9.3], [.22*(440/f)**.5, .05, .015], [1, .30, .12], .6)
def kal(m, d=0): return kalimba(m, .7)
def timpano(m, d=0): f = hz(m); return modos(f*np.array([1, 1.5, 1.98, 2.44, 2.9]), [.85, .60, .42, .30, .2], [1, .7, .45, .3, .2], 3.)+.5*np.pad(golpe(f*2.2, f, .05), (0, 10**6))[:len(T_(min(3, .85*7)))]
def caixa(): return .8*sopro(.20, 1100, 9500, .001, .045)+.5*np.pad(golpe(260, 185, .035, .2), 0)
def bumbo(): return golpe(115, 47, .13)
def prato(d=1.6): return sopro(d, 3200, 14000, .002, d*.28)+.12*sopro(d, 700, 2500, .004, .12)
def estalo(): y = sopro(.12, 1400, 3400, .0006, .010); poe(y, 0, modos([1650, 2450], [.009, .006], [1, .7], .2), .8); return y
def chocalho(): return sopro(.09, 5200, 12500, .014, .016)
def vassoura(): return sopro(.14, 1500, 9000, .008, .03)
def palma():
    y = np.zeros(int(.16*SR)); [poe(y, e, sopro(.12, 800, 4200, .0008, .014), g) for e, g in ((0, .6), (.011, .7), (.021, 1))]; return y
def rufo(x, em, d, g, volta=False):
    for q in np.arange(0, d, .048): poe(x, em+q, caixa(), g*(.25+.75*q/d)*U(.8, 1.1), volta)
def assobio(txt, s, n, g=1.):                            # linha continua: escorrega de nota em nota, ar por fora
    f, p = linha([(m[0], d/s, a, a+d) for m, a, d in notas(txt, s)], 60/s, n); t = np.arange(n)/SR; f = f*(1+.008*np.sin(pi2*5.4*t)*filtro(p, None, 2.5, True, 1)); w = pi2*np.cumsum(f)/SR
    return .30*g*filtro(p*(np.sin(w)+.06*np.sin(2*w)+.30*varre(ruido(n/SR), f, 9)+.05*filtro(ruido(n/SR), 1500, 5500, True)), 300, 6500, True, 1)
EM = lambda ac, padrao, s, c: [(c*4*s+q*s, ac[k], g) for q, k, g in padrao]
DEDILHA = ((0, 0, .9), (.5, 2, .42), (1, 3, .5), (1.5, 1, .4), (2, 2, .55), (2.5, 3, .42), (3, 1, .45), (3.5, 2, .36))
G_, DF, EM_, C_, BM, AM, D7 = (43, 50, 59, 62), (42, 50, 57, 62), (40, 52, 59, 64), (48, 55, 60, 64), (47, 54, 59, 62), (45, 52, 60, 64), (50, 57, 60, 66)
VAN = ('71:1.5 69:.5 67:1 62:1 | 69:1.5 71:.5 69:2 | 71:1.5 74:.5 76:1 74:1 | 72:.5 71:.5 67:1 69:2 | '
       '71:1.5 69:.5 67:1 62:1 | 66:1 69:1 74:2 | 76:1.5 74:.5 72:.5 71:.5 67:1 | 69:1 71:.5 69:.5 66:2')
def acordes(x, inst, acs, s, d=4., em=0., g=.3, volta=False, desde=0, **k):
    for c, a in enumerate(acs):
        for m in a or (): poe(x, em+(desde+c)*4*s+U(0, .012), inst(m, d*s, **k), g, volta)

@som('TemaErvilha', cauda=True)                          # re menor, 60 bpm. nunca resolve: cortar em qualquer ponto deixa a frase no ar
def _(i):
    x = np.zeros(int(24*SR)); D = 22.
    acordes(x, arco, [(38, 45, 53), (34, 46, 53), (43, 50, 58), (45, 52, 61), (38, 50, 57, 65)], 1., g=.30, ata=.25); acordes(x, arco, [(34, 46, 58, 65)], 1., 1.9, 20., .42)
    toca(x, arco, '65:1.5 64:.5 62:1 57:1 | 62:1.5 64:.5 65:2', 1., g=.55, oit=0, ata=.12); toca(x, arco, '53:1.5 52:.5 50:1 45:1 | 50:1.5 52:.5 53:2', 1., g=.6, ata=.12)          # celos e violas, solenes
    alto = '70:1.5 74:.5 79:1 77:1 | 76:1.5 73:.5 69:1 73:1 | 77:1.5 76:.5 74:1 81:1'
    toca(x, arco, alto, 1., 8., .62, ata=.07); toca(x, arco, alto, 1., 8., .36, oit=1, ata=.09, brilho=.8); toca(x, metal, alto, 1., 8., .34, oit=-1, forca=.55); toca(x, metal, '69:1.5 69:.5 69:1 77:1', 1., 16., .36, forca=.9)
    [poe(x, 20., arco(m, 1.9), .55) for m in (82, 94)]; [poe(x, 20., metal(m, 1.9, 1.), .34) for m in (58, 65, 70, 74)]; [poe(x, 20., metal(m, 1.9, .9), .45) for m in (34, 46)]
    acordes(x, coro, [(50, 57, 65), (55, 62, 70), (57, 64, 73), (62, 69, 77), ], 1., em=4., g=.26); acordes(x, coro, [(58, 65, 74, 82)], 1., 1.9, 20., .36)
    for em, m, g in ((0, 38, .8), (3.5, 33, .3), (4, 34, .7), (7, 38, .3), (7.33, 38, .4), (7.66, 38, .55), (8, 43, 1), (11, 43, .5), (12, 45, 1), (14, 45, .5), (15, 45, .5), (15.5, 45, .7), (16, 38, 1.3), (18, 33, .7), (20, 34, 1.4)): poe(x, em, timpano(m), .75*g)
    for q in np.arange(19, 20, .07): poe(x, q, timpano(33), .18+.35*(q-19))                                                                      # rulo
    for em in (8, 16, 20): poe(x, em, prato(3.2), .42); poe(x, em, bumbo(), .9)
    for em in (6.4, 14.4): poe(x, em, filtro(ruido(1.6), 3000, 12000)*np.linspace(0, 1, int(1.6*SR))**2.5, .16)                               # prato que cresce
    e = np.interp(np.arange(len(x))/SR, [0, 8, 16, 20, 22], [.62, .80, .95, 1., 1.15]); return fecha(sala(mestre(x*e), .38, 2.4, 4200), D, .12)
@som('TemaPlano', cauda=True)                            # do menor, 120 bpm suingado, 18 compassos e uma pancada
def _(i):
    s = .5; sw = .65; x = np.zeros(int(40*SR))
    L = '36:1 43:1 41:1 39:1 | 36:1 39:1 43:1 46:1 | '; A = '36:1 43:1 41:1 39:1 | 36:1 39:1 43:1 46:1 | 41:1 44:1 48:1 44:1 | 43:1 47:1 50:1 41:1'
    toca(x, baixo, L+A+' | 36:1 39:1 43:1 46:1 | 48:1 46:1 43:1 39:1 | 44:1 48:1 51:1 48:1 | 43:1 41:1 38:1 35:1 | 41:1 44:1 48:1 51:1 | 36:1 43:1 39:1 36:1 | 44:1 43:1 42:1 41:1 | 43:1 38:1 41:1 43:.5 35:.5 | '
         '36:1 36:.5 43:.5 36:1 39:1 | 37:1 37:.5 44:.5 37:1 40:1 | 38:1 38:.5 45:.5 38:1 41:1 | 43:.5 43:.5 43:.5 43:.5 43:.5 44:.5 46:.5 47:.5', s, 0, .75, sw=sw)
    for c in range(18):                                                                                                                       # dedos no 2 e no 4; prato de conducao a partir do 3o compasso
        bate(x, estalo, (c*4+1, c*4+3), s, g=.75)
        if c >= 2: bate(x, vassoura, [c*4+q for q in (0, 1, 1+sw, 2, 3, 3+sw)], s, g=.13)
        if c >= 10: bate(x, bumbo, (c*4, c*4+2), s, g=.35)
    mel = ('-:.5 67:.5 72:.5 75:1 74:.5 70:1 | 67:.5 66:.5 63:1.5 -:1.5 | -:.5 65:.5 68:.5 72:1 70:.5 68:1 | 67:1 59:.5 62:.5 -:2 | '
           '-:.5 67:.5 72:.5 75:1 74:.5 70:1 | 79:.5 78:.5 75:1.5 -:1.5 | 75:.5 74:.5 72:.5 68:1 65:.5 -:1 | 66:.5 67:.5 71:1 -:2')
    toca(x, metal, mel, s, 8*s, .85, sw=sw, corta=.85, surdina=True, forca=.8); toca(x, metal, ' | '.join(mel.split('|')[4:]), s, 24*s, .22, sw=sw, corta=.8, oit=-1, forca=.4)
    toca(x, vibra, '-:4 | -:2 79:.5 82:.5 86:1 | -:4 | -:2 -:.5 77:.5 74:.5 71:.5 | -:4 | -:2.5 70:.5 74:1 | -:3 80:.5 79:.5 | -:2 77+83:2', s, 8*s, .30, sw=sw)
    toca(x, metal, '53:.5 -:.5 56:.5 60:.5 -:2 | 51:.5 -:.5 55:.5 60:.5 59:.5 -:1.5 | 54:.5 -:.5 56:.5 60:.5 -:2 | 53:.5 55:.5 59:.5 62:.5 -:2', s, 40*s, .50, sw=sw, corta=.55, forca=.7)      # ponte: trombones na ponta do pe
    toca(x, pizz, '-:2 68:.5 72:.5 77:.5 80:.5 | -:2.5 75:.5 72:.5 67:.5 | -:2 66:.5 68:.5 72:.5 78:.5 | -:2 79:.5 77:.5 74:.5 71:.5', s, 40*s, .50, sw=sw)
    for k, c in enumerate((14, 15, 16)):                                                                                                      # sobe de meio em meio tom, todo mundo junto
        toca(x, metal, '67+72:.5 -:.5 -:.5 67+72:.5 75:1 74:.5 70:.5', s, c*4*s, .42+.06*k, sw=sw, corta=.7, forca=.8, **{'surdina': k == 0}) if k == 0 else [poe(x, a+U(0, .008), metal(m+k, d*.7, .85), .40+.06*k) for ms, a, d in notas('67+72:.5 -:.5 -:.5 67+72:.5 75:1 74:.5 70:.5', s, c*4*s, sw) for m in ms]
        [poe(x, c*4*s, arco(m+k, 1.9, .3), .16+.06*k) for m in (60, 63, 69)]
    toca(x, metal, '59+65+71:.5 59+65+71:.5 -:.5 59+65+71:.5 -:.5 60+66+72:.5 62+68+74:.5 65+71+77:.5', s, 68*s, .36, sw=sw, corta=.6, forca=.95); [poe(x, 34, arco(m, 1.8, .9), .28) for m in (67, 71, 74, 79)]; rufo(x, 35, .95, .35)
    [poe(x, 36, metal(m, .28, 1.), .55) for m in (48, 55, 60, 63, 69, 74)]; poe(x, 36, baixo(36, 1.4), 1.1); poe(x, 36, bumbo(), 1.); poe(x, 36, prato(1.8), .35); poe(x, 37.0, estalo(), .8)
    return fecha(sala(mestre(x), .17, .7, 5200), 38., .3)
@som('TemaMontagem', cauda=True)                         # 128 bpm: um compasso = 1,875 s, e todo compasso comeca com pancada para o corte
def _(i):
    s = 60/128; x = np.zeros(int(32*SR)); D = 30.
    mel = ('74:1.5 72:.5 70:1 65:1 | 67:.5 70:.5 75:1.5 74:.5 72:1 | 72:1.5 74:.5 77:1 72:1 | 74:3 -:1 | 70:1.5 69:.5 67:1 74:1 | 75:1 74:.5 72:.5 70:1 67:1 | 76:1.5 74:.5 72:1 70:1 | 69:1 72:1 77:1 79:1 | '
           '76:1.5 74:.5 72:1 67:1 | 69:.5 72:.5 77:1.5 76:.5 74:1 | 74:1.5 76:.5 79:1 74:1 | 76:1 79:1 84:2 | 84:1.5 83:.5 81:1 76:1 | 77:1 81:1 84:1 81:1 | 79:.5 79:.5 79:1 83:1 86:1')
    m8 = '|'.join(mel.split('|')[8:]); ac = [(46, 58, 62, 65), (39, 58, 63, 67), (41, 57, 60, 65), (46, 58, 62, 65), (43, 58, 62, 67), (39, 58, 63, 67), (36, 58, 64, 67), (41, 57, 60, 65), (36, 60, 64, 67), (41, 60, 65, 69), (43, 59, 62, 67), (36, 60, 64, 67), (45, 60, 64, 69), (41, 60, 65, 69), (43, 59, 65, 67)]
    toca(x, metal, mel, s, g=.62, corta=.88, forca=.85); toca(x, metal, mel, s, g=.30, corta=.9, oit=-1, forca=.6); toca(x, arco, m8, s, 32*s, .55, oit=1, ata=.03); toca(x, sininho, m8, s, 32*s, .14, oit=1)
    for c, a in enumerate(ac):
        t0 = c*4*s; poe(x, t0, timpano(a[0] if a[0] >= 38 else a[0]+12), .75); poe(x, t0, bumbo(), .8); poe(x, t0, prato(1.3), .30 if c % 4 else .55)
        for q in range(4): poe(x, t0+q*s, metal(a[0]-(12 if a[0] > 40 else 0)+(7 if q == 2 else 0), .55*s, .55), .50); poe(x, t0+q*s, baixo(a[0], .4), .35)
        for q in (0, .5, .75, 1, 1.5, 2, 2.5, 2.75, 3, 3.5): [poe(x, t0+q*s, arco(m, .16*s, .012, 1.1, 3, .06), .26 if q % 1 else .36) for m in a[1:]]              # cordas a galope
        for q, g in ((0, .5), (.5, .25), (.75, .3), (1, .55), (1.5, .28), (2, .5), (2.5, .25), (2.75, .3), (3, .55), (3.25, .3), (3.5, .35), (3.75, .4)): poe(x, t0+q*s, caixa(), .62*g)
        if c % 4 == 3: rufo(x, t0+3*s, s, .4)
        if c >= 8: [poe(x, t0, coro(m, 3.6*s, .06), .10) for m in a[1:]]
    for em in (12*s+3*s, ): toca(x, metal, '65:.5 65:.25 65:.25 70:1 -:2', s, em, .4, corta=.7, forca=.9)                                                       # chamada no respiro do 4o compasso
    t0 = 60*s; [poe(x, t0, metal(m, .9, 1.), .42) for m in (36, 48, 60, 64, 67, 72, 84)]; [poe(x, t0, arco(m, .9, .02), .35) for m in (60, 72, 76, 88)]; poe(x, t0, timpano(48), 1.); poe(x, t0, bumbo(), 1.1); poe(x, t0, prato(1.8), .7)
    return fecha(sala(mestre(x), .24, 1.3, 5200), D, .25)
@som('TemaVan', laco=True)                               # sol maior, 96 bpm, 12 compassos = 30 s
def _(i):
    s = .625; n = int(30*SR); x = np.zeros(n); v = np.zeros(n); ac = [G_, DF, EM_, C_, G_, BM, C_, D7, EM_, C_, AM, D7]
    for c, a in enumerate(ac):
        for em, m, g in EM(a, DEDILHA, s, c): poe(v, em+U(0, .012), viola(m, 1.6), g*U(.85, 1.05), True)
        toca(x, baixo, '%d:1.5 %d:.5 %d:1 %d:1' % (a[0], a[0], a[0]+7 if a[0] < 45 else a[0]-5, a[0]), s, c*4*s, .42, True)
        bate(x, chocalho, [c*4+q for q in np.arange(0, 4, .5)], s, g=.10, volta=True); bate(x, bumbo, (c*4, c*4+2.5), s, g=.30, volta=True); bate(x, vassoura, (c*4+1, c*4+3), s, g=.17, volta=True)
        if c >= 4: [poe(x, c*4*s, arco(m+12, 4*s, .5, .6), .085, True) for m in a[1:]]
    x += .62*v+.9*assobio(VAN+' | -:4 | -:4 | -:4 | -:4', s, n)
    fim = '67:.5 71:.5 76:1.5 78:.5 79:1 | 76:1.5 74:.5 67:1 76:1 | 74:1 72:.5 71:.5 72:2 | 71:.5 69:.5 66:1 69:1 -:1'                                       # quando o assobio cala, o violino e a kalimba respondem
    toca(x, arco, fim, s, 32*s, .36, True, ata=.06, k=3); toca(x, kal, fim, s, 32*s, .36, True); toca(x, kal, '-:2 83:.5 81:.5 79:1 | -:4 | -:4 | -:2 74:.5 76:.5 78:1', s, 0, .2, True)
    return sala(mestre(x), .22, .8, 4800, True)
@som('TemaChegada', cauda=True)                          # a mesma melodia: a fita perde forca, desafina, e embaixo ja tinha outra coisa
def _(i):
    s = .625; n = int(24*SR); x = np.zeros(n); D = 20.
    for c, a in enumerate((G_, DF, EM_, C_, G_, BM, C_)):
        for em, m, g in EM(a, DEDILHA, s, c): poe(x, em+U(0, .015*(1+c)), viola(m, 1.6), .6*g*U(.8, 1.05))
    x += .8*assobio(' | '.join((VAN.split('|')+['-:4'])[:9]), s, n); t = T_(D); w = lento(len(t), 3)
    vel = np.interp(t, [0, 3.5, 9, 14, 20], [1, 1, .84, .55, .30])*(1+np.interp(t, [0, 4, 14], [.001, .004, .035])*w); y = np.interp(np.cumsum(vel)/SR, np.arange(n)/SR, x)
    a = np.interp(t, [0, 5, 13], [1, .6, 0]); y = (a*y+(1-a)*filtro(y, 90, 700))*np.interp(t, [0, 7, 12, 17], [1, .85, .35, 0]); y /= y[:SR*4].std()
    z = sum(g*np.sin(pi2*f*t*(1-.0009*t)+f)*(1+.3*np.sin(pi2*(.07+.02*k)*t+k)) for k, (f, g) in enumerate(((36.7, .9), (36.95, .7), (55., .8), (73.4, .7), (77.8, .45), (110.4, .35), (155.6, .20)))); z += .9*filtro(ruido(D), 60, 260)
    z = np.tanh(z*.6)*np.interp(t, [0, 5, 12, 17, 20], [0, .02, .8, 1.1, 0]); poe(z, 16.2, longe(casca(410, 9, .5, .3, .6, .5), 1500), .5)
    return fecha(sala(y*.55+z, .35, 1.8, 3200), D, 1.2)
@som('TemaCasa', cauda=True)                             # a mesma casa de antes, com comida: 80 bpm, 8 compassos, e desta vez a frase termina
def _(i):
    s = .75; x = np.zeros(int(27*SR)); ac = [G_, DF, EM_, C_, G_, C_, D7, G_]
    mel = '71:1.5 69:.5 67:1 62:1 | 69:1.5 71:.5 69:2 | 71:1.5 74:.5 76:1 74:1 | 72:.5 71:.5 67:1 69:2 | 71:1.5 74:.5 79:1 78:1 | 76:1.5 74:.5 72:1 67:1 | 69:1 71:.5 69:.5 66:1 69:1 | 67:4'
    toca(x, piano, mel, s, .02, .50); toca(x, kal, mel, s, .02, .20, oit=1); toca(x, arco, '|'.join(mel.split('|')[4:]), s, 16*s, .30, ata=.16, brilho=.7)
    for c, a in enumerate(ac):
        for em, m, g in EM(a, DEDILHA if c < 7 else ((0, 0, .9), (.25, 1, .5), (.5, 2, .5), (.75, 3, .5)), s, c): poe(x, em+U(0, .014), viola(m, 2., .26), .34*g)
        [poe(x, c*4*s, arco(m+(12 if c < 7 and m < 55 else 0), 4*s*.98, .7, .5), (.05 if c < 2 else .085)) for m in a[1:]]; poe(x, c*4*s, baixo(a[0], 1.4), .28)
    poe(x, 7*4*s+.75, sininho(91), .07); return fecha(sala(mestre(x), .32, 1.4, 4200), 24., .9)
@som('TemaDomFinal', cauda=True)                         # sol menor (o tom de TemaDom), tango lento de quem manda
def _(i):
    s = .5; x = np.zeros(int(19*SR)); ac = [(43, 58, 62, 67), (43, 58, 61, 67), (36, 60, 63, 67), (38, 60, 66, 69), (39, 58, 63, 67), (36, 60, 63, 68), (38, 60, 63, 66)]
    mel = '-:.5 67:.5 70:.5 74:.5 73:1.5 70:.5 | 74:1 -:.5 69:.5 70:1 67:1 | -:.5 72:.5 75:.5 79:.5 78:1.5 75:.5 | 74:1.5 72:.5 66:1 69:1 | 70:.5 75:.5 79:1.5 78:.5 77:1 | 75:.5 74:.5 72:1 68:1 72:1 | 66:.5 69:.5 72:.5 75:.5 74:1 73:.5 72:.5'
    toca(x, fole, mel, s, .0, .75, corta=.92); toca(x, arco, '|'.join(mel.split('|')[4:]), s, 16*s, .34, oit=1, ata=.05, k=2)
    for c, a in enumerate(ac):
        for q, g in ((0, 1), (1.5, .7), (2, .85), (3, .75)) if c % 2 == 0 else ((0, 1), (1, .7), (2, .85), (3, .7)):                              # 3-3-2 contra o marcado em quatro
            poe(x, (c*4+q)*s, baixo(a[0]+(12 if a[0] < 38 else 0), .5), .62*g); poe(x, (c*4+q)*s, piano(a[0], .3), .55*g); [poe(x, (c*4+q)*s, arco(m, .10, .010, .9, 3, .07), .24*g) for m in a[1:]]; [poe(x, (c*4+q)*s, piano(m, .12), .20*g) for m in a[1:]]
        poe(x, (c*4+3.5)*s, adere(curva(int(.12*SR), [0, 1], [160, 320]), modos([900, 1700], [.01, .006], [1, .6], .3), .1)*np.hanning(int(.12*SR)), .16)     # raspada atras do cavalete
    for em, a, g in ((14, (38, 50, 60, 66, 69, 74), 1.), (14.5, (31, 43, 55, 58, 62, 67), 1.15)): [poe(x, em, piano(m, .4), .42*g) for m in a]; [poe(x, em, arco(m, .16, .008, 1, 3, .1), .34*g) for m in a[1:]]; [poe(x, em, fole(m, .16), .30*g) for m in a[2:]]; poe(x, em, golpe(110, 50, .09), .7*g)
    poe(x, 14.9, arco(61, .9, .5, .45, 2, .15), .05); return fecha(sala(mestre(x), .20, .9, 4200), 16., .5)                                           # um do sustenido que ninguem pediu
@som('TemaFuga', laco=True)                              # mi menor, 160 bpm, 16 compassos = 24 s
def _(i):
    s = .375; x = np.zeros(int(24*SR)); e, c_, b7, am, d_, g_, f_ = (40, 59, 64, 67), (36, 60, 64, 67), (35, 59, 63, 69), (33, 60, 64, 69), (38, 57, 62, 66), (43, 59, 62, 67), (41, 60, 65, 69)
    ac = [e, e, c_, b7, e, e, am, b7, c_, d_, g_, b7, am, e, f_, b7]
    mel = ('76:.5 79:.5 78:.5 76:.5 83:1 82:.5 83:.5 | 79:.5 78:.5 76:.5 71:.5 76:1 -:1 | 72:.5 76:.5 79:.5 76:.5 84:1 83:.5 79:.5 | 78:.5 75:.5 71:.5 69:.5 75:1 78:1 | 76:.5 79:.5 78:.5 76:.5 83:1 82:.5 83:.5 | 79:.5 83:.5 88:.5 87:.5 86:.5 83:.5 79:.5 76:.5 | 81:.5 80:.5 81:.5 84:.5 83:.5 81:.5 76:1 | 78:.5 79:.5 81:.5 78:.5 75:1 -:1 | '
           '79:1 76:.5 79:.5 84:1 79:1 | 78:1 74:.5 78:.5 86:1 81:1 | 83:.5 81:.5 79:.5 78:.5 79:.5 83:.5 86:1 | 87:1 83:.5 81:.5 78:1 75:1 | 76:.5 72:.5 69:.5 72:.5 76:.5 81:.5 84:1 | 83:.5 82:.5 83:.5 79:.5 76:.5 79:.5 83:1 | 84:.5 81:.5 77:.5 81:.5 84:.5 82:.5 81:.5 77:.5 | 71:.5 74:.5 75:.5 78:.5 81:.5 84:.5 87:1')
    toca(x, fole, mel, s, 0, .72, True, corta=.75); toca(x, arco, mel, s, 0, .34, True, corta=.6, ata=.015, k=3, solta=.07); toca(x, metal, ' | '.join(mel.split('|')[8:12]), s, 32*s, .36, True, corta=.7, oit=-1, forca=.9)
    for c, a in enumerate(ac):
        t0 = c*4*s; r5 = a[0]+7
        for q in range(4): poe(x, t0+q*s, baixo((a[0], r5)[q % 2]+(12 if a[0] < 36 else 0), .3), .75, True); [poe(x, t0+(q+.5)*s, arco(m, .07, .008, 1.1, 3, .05), .30, True) for m in a[1:]]; poe(x, t0+q*s, bumbo(), .45, True)      # um-pa, um-pa
        bate(x, caixa, [c*4+q for q in (.5, 1.5, 2.5, 3.5)], s, g=.42, volta=True); bate(x, caixa, [c*4+q for q in (1.75, 3.25, 3.75)], s, g=.18, volta=True); bate(x, chocalho, [c*4+q for q in np.arange(0, 4, .25)], s, g=.10, volta=True)
        if c % 4 == 3: [poe(x, t0+q*s, metal(m, .11, 1.), .34, True) for q in (2, 2.75, 3.5) for m in (59, 63, 69, 75)]; rufo(x, t0+3*s, s, .3, True)
        if c % 4 == 0: poe(x, t0, prato(1.2), .40, True)
        if c in (1, 7): m = int(.35*SR); p = pi2*np.cumsum(curva(m, [0, 1], [500, 1900]))/SR; poe(x, t0+3*s, np.sin(p)*np.hanning(m), .20, True)          # apito de embolo no buraco da melodia
    return sala(mestre(x), .16, .6, 5200, True)
@som('JingleHappy', cauda=True)                          # feliz demais; a fita boia e a ultima nota passa do ponto
def _(i):
    s = .4; x = np.zeros(int(11*SR)); mel = '72:.5 76:.5 79:1 76:.5 79:.5 84:1 | 81:.5 79:.5 77:1 81:1 -:1 | 79:.5 77:.5 74:1 77:.5 79:.5 83:1 | 84:.5 84:.5 83:.5 81:.5 79:1 -:1'
    toca(x, marimba, mel, s, .1, .8); toca(x, sininho, mel, s, .1, .22, oit=1); toca(x, fole, mel, s, .1, .30, corta=.7)
    for c, a in enumerate(((48, 64, 67, 72), (41, 65, 69, 72), (43, 65, 67, 71), (48, 64, 67, 72))):
        for q in range(4): poe(x, .1+(c*4+q)*s, baixo(a[0] if q % 2 == 0 else a[0]+(7 if a[0] < 45 else -5), .3), .6); [poe(x, .1+(c*4+q+.5)*s+.008*k, cavaco(m, .12), .26) for k, m in enumerate(a[1:])]
        bate(x, palma, (c*4+1, c*4+3), s, .1, .45); bate(x, chocalho, [c*4+q for q in np.arange(0, 4, .5)], s, .1, .14); bate(x, bumbo, (c*4, c*4+2), s, .1, .4)
    toca(x, metal, '-:2 -:1 72:.25 74:.25 76:.5 | -:3 72:.5 74:.5 | -:3 79:1 | -:2 -:.5 76:.5 77:.5 78:.5', s, .1, .25, corta=.7, forca=.7)
    for q, ms in ((16, (55, 71, 79)), (16.75, (55, 71, 79)), (17.5, (48, 64, 72, 84))):                                                             # Hap-py-Mart!
        for m in ms: z = .7 if q < 17 else 1.2; poe(x, .1+q*s, fole(m, z*s if q < 17 else z), .5); poe(x, .1+q*s, marimba(m), .7); poe(x, .1+q*s, arco(m, z*s if q < 17 else z, .02), .22)
        poe(x, .1+q*s, palma(), .5)
    m = int(1.3*SR); q = np.arange(m)/SR; poe(x, .1+17.5*s, sum(np.sin(pi2*np.cumsum(hz(84)*h*2**(np.interp(q, [0, .35, 1.3], [0, 0, 70])/1200))/SR)/h for h in (1, 2, 3))*np.exp(-q/.7)*np.clip(q/.004, 0, 1), .30)      # sorriso que nao para de abrir
    t = np.arange(len(x))/SR; x = np.interp(t+.0011*np.sin(pi2*1.3*t)+.00035*np.sin(pi2*7*t), t, x); return fecha(sala(filtro(mestre(x), 160, 6500), .14, .4), 9., .3)

# ---------- efeitos: cozinha e mesa ----------
@som('Ronco')                                            # barriga vazia: sobe, pensa melhor, desce borbulhando
def _(i):
    d = 2.45; n = int(d*SR); x = np.zeros(n); f = curva(n, [0, .15, .38, .55, .75, 1], [44, 62, 96, 58, 74, 38])*(1+.10*lento(n, 9)); a = curva(n, [0, .08, .3, .48, .56, .75, 1], [0, .7, 1, .35, .8, .7, 0])*(.72+.28*lento(n, 14))
    x += voz(f, a, [(curva(n, [0, .4, .6, 1], [150, 330, 190, 140]), 3, 1), (curva(n, [0, .4, 1], [380, 700, 330]), 4, .5), (1050, 5, .12)], .22, .85, .8)
    for _ in range(38): em = U(.1, 2.2); q = np.exp(U(np.log(130), np.log(520))); poe(x, em, bolha(q, 14/q+.02, U(.4, 1.3)), U(.2, .8)*(200/q)**.3)
    return sala(filtro(x, 45, 1700), .06, .3)
def geladeira(d, volta=False):                           # compressor velho: 60 Hz e a lata que acompanha
    t = T_(d); q = lambda f: round(f*d)/d; x = sum(a*np.sin(pi2*q(f)*t+f) for f, a in ((60, 1), (120, .9), (180, .35), (240, .4), (360, .22), (480, .12), (29.5, .5)))*(1+.10*np.sin(pi2*q(.5)*t))
    return x*.3+filtro(ruido(d), 90, 900, volta)*.16+.05*filtro(ruido(d), 1800, 5200, volta)*(1+.5*np.sin(pi2*q(1.)*t))
@som('GeladeiraAbre', cauda=True)                        # borracha desgruda, dobradica, vidros da porta, e a luz sagrada
def _(i):
    x = np.zeros(int(1.9*SR)); poe(x, .03, sopro(.16, 250, 3200, .012, .035), .9); poe(x, .05, golpe(130, 82, .05), .9); poe(x, .03, crepita(.14, 500, 600, 3500, .0015), .35)
    m = int(.75*SR); poe(x, .20, adere(curva(m, [0, .4, 1], [55, 130, 70]), modos([620, 1180, 2100], [.02, .012, .008], [1, .7, .4], .4), .10)*np.hanning(m), .20)
    for k in range(6): poe(x, .30+.09*k+U(0, .03), modos(U(1900, 3100)*np.array([1, 1.7, 2.6]), [.05, .03, .02], [1, .6, .3], .2), .16*.8**k)
    g = geladeira(1.6)*np.clip(T_(1.6)/.4, 0, 1); poe(x, .25, g, .35); poe(x, .12, modos([2600, 5200], [.004, .002], [1, .6], .15), .3); return fecha(sala(x, .10, .35), 1.8, .5)
@som('GeladeiraFecha', cauda=True)
def _(i):
    x = np.zeros(int(1.2*SR)); poe(x, .02, sopro(.22, 200, 1400, .14, .03), .35); poe(x, .19, golpe(125, 58, .075), 1.3); poe(x, .19, casca(140, 10, .55, .06, 2.2, .7), .7); poe(x, .20, sopro(.12, 250, 2200, .003, .03), .6)
    for k in range(9): poe(x, .20+.032*k*U(.7, 1.4), modos(U(1700, 3300)*np.array([1, 1.62, 2.7]), [.05, .03, .02], [1, .6, .3], .2), .26*.76**k)
    return fecha(sala(x, .12, .35), 1.1, .2)
@som('GeladeiraZumbido', laco=True, pico=.40)
def _(i):
    x = geladeira(6., True)
    for em in (1.3, 1.42, 4.1): poe(x, em, casca(310, 6, .5, .03, .8), .16, True)
    return sala(x, .10, .4, volta=True)
@som('ErvilhaQuica', cauda=True)                         # dura e minuscula: quica no ladrilho e some rolando
def _(i):
    x = np.zeros(int(2.2*SR)); em, h, g = .02, .26, 1.; toc = lambda: modos(U(.96, 1.04)*np.array([1850, 3100, 4900]), [.010, .006, .003], [1, .6, .3], .35)
    for k in range(9): poe(x, em, toc(), .9*g); poe(x, em, golpe(520, 330, .007, .08), .5*g); em += h; h *= .70; g *= .74
    n = int(round((2.0-em)*SR)); t = np.arange(n)/SR; v = np.linspace(1, .25, n); p = np.cumsum(26*v)/SR; r_ = filtro(ruido(n/SR), 700, 4200)*(.35+.65*np.abs(np.sin(np.pi*p))**6)*v*np.interp(t, [0, .08, t[-1]*.6, t[-1]], [0, 1, .5, 0]); poe(x, em, r_, .30)
    return fecha(sala(x, .12, .35, 6000), 2.0, .15)
@som('Moeda', cauda=True)                                # gira de pe na madeira: quanto mais deita, mais depressa bate
def _(i):
    x = np.zeros(int(1.9*SR)); em = .02; f = np.array([4100, 6350, 8900, 11800]); ting = lambda g: modos(f*U(.996, 1.004), np.array([.10, .07, .04, .025]), [1, .8, .5, .3], .1)*g
    poe(x, em, ting(1.)); poe(x, em, golpe(420, 250, .02, .1), .7); poe(x, .14, ting(.7)); em = .24
    while em < 1.42: u = (em-.24)/1.18; poe(x, em, ting(.16+.16*u)); poe(x, em, golpe(330+240*u, 210+160*u, .010, .06), .40*(1-.5*u)); em += (.085*(1-u)**.6+.011)*U(.94, 1.06)
    poe(x, em, modos(f*.8, [.02, .012, .008, .005], [1, .7, .4, .2], .3), .7); poe(x, em, golpe(360, 210, .02, .1), .8); return fecha(sala(x, .09, .3, 8000), 1.6, .06)
@som('CalcBip', pico=.55)
def _(i): t = T_(.09); x = np.zeros(int(.2*SR)); poe(x, .012, filtro(np.sign(np.sin(pi2*2060*t)), 900, 7000)*np.clip(np.minimum(t, t[-1]-t)/.003, 0, 1), .5); poe(x, 0, modos([1500, 3100], [.004, .003], [1, .6], .4), .6); return sala(x, .05, .2)
@som('CalcMorre')                                        # ate ela desistiu
def _(i):
    d = 1.15; n = int(d*SR); f = curva(n, [0, .12, .13, .24, .25, .9, 1], [2060, 2060, 1640, 1640, 1500, 190, 120])*(1+.02*lento(n, 25)); a = np.interp(T_(d), [0, .003, .125, .13, .15, .27, .28, .31, .9, 1.1, d], [0, 1, 1, 0, 1, 1, 0, 1, .8, 0, 0])
    x = filtro(np.sign(np.sin(pi2*np.cumsum(f)/SR)), 150, 5500)*a; x *= 1-.6*(np.sin(pi2*np.cumsum(curva(n, [0, .4, 1], [1, 18, 42]))/SR) > .55); poe(x, 1.08, modos([1900, 3600], [.004, .002], [1, .5], .3), .5); return sala(x, .06, .2)
@som('TvLiga', cauda=True)                               # botao, bobina, estatica do vidro, e o chiado ate a imagem vir
def _(i):
    x = np.zeros(int(1.8*SR)); poe(x, .02, casca(900, 7, .5, .012, .4), .9); poe(x, .02, golpe(260, 140, .02, .1), .7); t = T_(.7); poe(x, .06, (np.sin(pi2*60*t)+.7*np.sin(pi2*120*t)+.4*np.sin(pi2*180*t+1))*np.exp(-t/.16)*np.clip(t/.01, 0, 1), .8)
    poe(x, .07, crepita(1.2, np.interp(T_(1.2), [0, .15, 1.2], [1400, 500, 60]), 2200, 11000, .0006), .55); poe(x, .40, filtro(ruido(1.3), 500, 9000)*np.interp(T_(1.3), [0, .12, .5, 1.3], [0, 1, .5, .25]), .22); q = T_(1.6); poe(x, .1, np.sin(pi2*15600*q)*np.clip(q/.3, 0, 1), .03)
    return fecha(sala(x, .08, .3, 9000), 1.6, .25)
def papel(x, em, d, g=1., a=900, b=9000): n = int(round(d*SR)); poe(x, em, crepita(d, 900*np.hanning(n)+40, a, b, .0009), g); poe(x, em, filtro(ruido(d), a, b*.8)*np.hanning(n)*(.6+.4*np.abs(lento(n, 30))), .20*g)
@som('PapelAbre')
def _(i):
    x = np.zeros(int(1.3*SR)); papel(x, .02, .28, .8); papel(x, .26, .30, 1.); papel(x, .52, .36, .8, 500, 7000); poe(x, .78, golpe(150, 95, .03), .5); poe(x, .78, sopro(.12, 300, 4000, .002, .02), .6); papel(x, .86, .28, .35); return sala(x, .10, .3, 7000)
@som('PapelVira')
def _(i): x = np.zeros(int(.8*SR)); papel(x, .02, .24, .7); poe(x, .12, sopro(.26, 350, 2600, .10, .06), .5); papel(x, .30, .12, 1., 1400); poe(x, .38, golpe(170, 110, .02, .1), .45); poe(x, .38, sopro(.08, 500, 5000, .001, .013), .5); return sala(x, .10, .3, 7000)
@som('MochilaZip')                                       # dente por dente, com um tranco no meio
def _(i):
    x = np.zeros(int(.95*SR)); q = 0.; em = .03; dente = lambda: modos(U(.93, 1.07)*np.array([2300, 3900, 6100]), [.004, .003, .002], [1, .8, .5], .15)
    while em < .72: g = 1 if not .34 < em < .40 else .15; poe(x, em, dente(), U(.4, .8)*g); em += 1/np.interp(em, [0, .2, .34, .40, .72], [120, 230, 90, 120, 340])*U(.85, 1.15)
    m = int(.72*SR); poe(x, .03, filtro(ruido(.72), 1200, 6500)[:m]*np.interp(np.arange(m)/SR, [0, .15, .31, .35, .45, .69, .72], [.3, .8, .4, .1, .8, 1, 0]), .20); poe(x, .74, casca(1500, 6, .5, .012, .2), .7); return sala(x, .08, .25, 7500)

# ---------- efeitos: tralha ----------
def frigideira(k=1.): return modos(k*np.array([315, 322, 760, 1240, 1910, 2700, 3650, 4900]), [.65, .60, .42, .30, .20, .13, .09, .05], [.7, .5, 1, .8, .7, .5, .35, .2], .35)
@som('FrigideiraCai', cauda=True)                        # cai, quica e danca na borda ate deitar
def _(i):
    x = np.zeros(int(2.6*SR)); [poe(x, em, frigideira(U(.995, 1.005)), g) for em, g in ((.02, 1.), (.30, .55), (.47, .35))]; poe(x, .02, golpe(230, 110, .04), .9); poe(x, .02, sopro(.05, 700, 9000, .0008, .010), .7)
    em, v = .60, .115
    while v > .018: poe(x, em, frigideira(U(.99, 1.01)), .055+.9*v*U(.8, 1.1)); poe(x, em, golpe(190, 130, .012, .08), 1.2*v); em += v; v *= .875
    return fecha(sala(x, .16, .6, 7000), 2.0, .35)
@som('TralhaCai', cauda=True)                            # uma coisa, duas, todas, e a que faltava
def _(i):
    x = np.zeros(int(2.7*SR)); em = [.03, .24, .36, .44, .50, .55, .59, .64, .70, .75, .80, .88, .94, 1.02, 1.10, 1.22, 1.33]
    for k, e in enumerate(em):
        g = U(.45, .9)*(1.15 if .4 < e < 1 else .7); q = k % 5
        y = frigideira(U(.7, 1.3))*.6 if q == 0 else casca(U(170, 260), 9, .5, .05, 1.8)*1. if q == 1 else casca(U(700, 1300), 9, .45, .04, .3) if q == 2 else modos(U(140, 210)*np.array([1, 1.4, 2.1]), [.03, .02, .015], [1, .6, .4], 3)*1.3 if q == 3 else casca(U(380, 520), 12, .5, .09, .5)
        poe(x, e, y, g); poe(x, e, golpe(U(130, 220), U(60, 100), U(.02, .05)), .6*g); poe(x, e, sopro(.08, 300, 5000, .001, .015), .35*g)
    poe(x, .5, crepita(.9, 160, 900, 7000, .002), .5); e, h = 1.66, .13
    for k in range(6): poe(x, e, modos([1420, 2330, 3710], [.05, .035, .02], [1, .7, .4], .25), .5*.68**k); e += h; h *= .68                        # uma tampinha
    return fecha(sala(x, .18, .55, 6000), 2.2, .12)
@som('LanternaBate', cauda=True)                         # dois tapas no plastico, a pilha chacoalha, o contato pega
def _(i):
    x = np.zeros(int(.9*SR))
    for em, g in ((.02, .8), (.25, 1.)): poe(x, em, modos([480, 1020, 1900, 3100], [.018, .012, .008, .005], [1, .8, .6, .4], .8), g); poe(x, em, golpe(210, 130, .02, .12), .6*g); poe(x, em, sopro(.04, 500, 4000, .001, .008), .4*g); [poe(x, em+.02+U(0, .05), modos([U(1500, 2300), 3600], [.012, .008], [1, .5], .3), .25*g) for _ in range(3)]
    poe(x, .42, modos([2600, 5200, 8100], [.004, .003, .002], [1, .7, .5], .15), .6); poe(x, .42, crepita(.09, 400, 1500, 9000, .0006), .25); return fecha(sala(x, .09, .25, 7000), .7, .1)

# ---------- efeitos: a van ----------
ESCAPE = lambda: modos([62, 118, 205, 390, 640, 1100], [.030, .022, .014, .009, .006, .003], [1, .9, .7, .45, .3, .15], .9)
LATA = lambda: casca(330, 9, .5, .016, .5, .5)
def motor(f, volta=False):                               # f = explosoes por segundo; quatro cilindros que nao se parecem, e a lataria em cima
    n = len(f); p = np.cumsum(f)/SR
    if volta: p *= round(p[-1]/4)*4/p[-1]
    k = np.flatnonzero(np.diff(np.floor(np.r_[0., p])) > 0); e = np.zeros(n+(0 if volta else SR)); g = np.array([1, .72, 1.12, .60])[np.arange(len(k)) % 4]*S.r.uniform(.88, 1.1, len(k)); e[np.minimum(k, n-1)] = g; l = np.zeros_like(e); l[np.minimum(k, n-1)] = g*S.r.uniform(0, 1, len(k))**3
    N = len(e); y = np.fft.irfft(np.fft.rfft(e)*np.fft.rfft(ESCAPE(), N)+.30*np.fft.rfft(l)*np.fft.rfft(LATA(), N), N)[:n]; return y+.10*filtro(ruido(n/SR)[:n], 80, 700, volta)*(.6+.4*np.sin(pi2*p/2))+.03*filtro(ruido(n/SR)[:n], 1500, 5000, volta)
@som('VanMotor', laco=True)
def _(i): D = 6.; t = T_(D); return sala(motor(54*(1+.025*np.sin(pi2*t/D*2)+.012*np.sin(pi2*t/D*5+1)), True), .10, .3, 3500, True)
def partida(x, em, d, r0, r1, g=1.):                     # motor de arranque: gemido que afunda a cada compressao
    n = int(d*SR); f = curva(n, [0, 1], [r0, r1])*(1+.06*lento(n, 5)); p = np.cumsum(f)/SR; c = np.cos(pi2*p); w = pi2*np.cumsum(f*34*(1+.13*c))/SR; a = (.55+.45*np.clip(c, -.3, 1))*np.clip(np.minimum(np.arange(n), n-np.arange(n))/SR/.02, 0, 1)
    poe(x, em, filtro(np.sin(w)+.6*np.sin(2.02*w)+.35*np.sin(3.1*w)+.35*serra(w/pi2*.5), 140, 3600)*a, .42*g); k = np.flatnonzero(np.diff(np.floor(p)) > 0)
    for q in k: poe(x, em+q/SR, golpe(120, 62, .035, .2), .8*g); poe(x, em+q/SR, LATA(), .35*g)
    poe(x, em, modos([1300, 2600], [.008, .005], [1, .6], .4), .7*g); poe(x, em+d, casca(240, 8, .5, .03, 1.2), .5*g)
@som('VanLiga', cauda=True)                              # quase desiste, tosse, pega
def _(i):
    x = np.zeros(int(3.2*SR)); partida(x, .02, 1.22, 10, 5.2)
    [poe(x, em, motor(np.full(int(.09*SR), 30.)), g) for em, g in ((.86, .6), (1.08, .9))]
    m = int(1.5*SR); poe(x, 1.22, motor(curva(m, [0, .10, .30, .55, 1], [14, 30, 82, 56, 44])*(1+.03*lento(m, 8)))*curva(m, [0, .05, .3, 1], [.5, 1, 1.2, .85]), 1.); poe(x, 1.24, sopro(.4, 120, 2200, .01, .09), .7)
    return fecha(sala(x, .12, .35, 4500), 2.6, .25)
@som('VanNaoPega', cauda=True)
def _(i):
    x = np.zeros(int(2.4*SR)); partida(x, .02, 1.28, 8.5, 2.4); poe(x, 1.36, sopro(.30, 200, 1800, .02, .07), .35); poe(x, 1.38, modos([820, 1650], [.02, .012], [1, .5], .5), .4); return fecha(sala(x, .12, .35, 4500), 1.8, .2)
@som('VanPorta', cauda=True)                             # precisa de forca, e a janela reclama
def _(i):
    x = np.zeros(int(1.4*SR)); m = int(.34*SR); poe(x, .02, adere(curva(m, [0, .6, 1], [70, 190, 120]), modos([540, 1080, 1750], [.02, .013, .008], [1, .7, .4], .4), .12)*np.hanning(m), .28)
    poe(x, .38, golpe(140, 60, .07), 1.3); poe(x, .38, casca(150, 13, .5, .06, 1.4, .6), .9); poe(x, .38, sopro(.10, 250, 3500, .001, .018), .7); poe(x, .405, casca(900, 7, .5, .015, .3), .5); [poe(x, .42+.035*k*U(.7, 1.3), casca(560, 6, .5, .015, .4), .25*.75**k) for k in range(8)]
    return fecha(sala(x, .16, .45, 5000), 1.1, .15)
@som('VanMala', cauda=True)
def _(i):
    x = np.zeros(int(1.7*SR)); m = int(.42*SR); poe(x, .02, adere(curva(m, [0, 1], [150, 60]), modos([760, 1400, 2300], [.02, .013, .008], [1, .7, .4], .4), .12)*np.hanning(m), .24); poe(x, .30, sopro(.18, 150, 900, .12, .03), .4)
    for em, g in ((.46, 1.), (.60, .45)): poe(x, em, golpe(110, 46, .11), 1.4*g); poe(x, em, casca(98, 16, .55, .11, 1.8, .6), g); poe(x, em, sopro(.12, 200, 3000, .001, .022), .6*g)
    poe(x, .62, casca(1100, 7, .5, .012, .3), .5); [poe(x, .64+.05*k*U(.7, 1.3), casca(480, 6, .5, .02, .4), .24*.74**k) for k in range(8)]; return fecha(sala(x, .2, .6, 4500), 1.4, .2)
@som('VanBuzina', cauda=True)                            # fom... fuim
def _(i):
    x = np.zeros(int(1.2*SR))
    for em, d, a, b in ((.02, .20, 392, 380), (.30, .55, 398, 262)):
        n = int(d*SR); f = curva(n, [0, .06, .5, 1], [a*.8, a, a*.985, b])*(1+.012*lento(n, 18)); p = np.cumsum(f)/SR; y = filtro(serra(p)+.8*serra(p*1.26+.3), 300, 3600); y = y+1.3*filtro(y, 750, 1300); poe(x, em, np.tanh(y*1.5)*curva(n, [0, .04, .6, 1], [0, 1, .8, 0])*(1-.35*curva(n, [0, .5, 1], [0, 0, 1])*(np.sin(pi2*23*np.arange(n)/SR) > 0)), .7)
    return fecha(sala(x, .14, .4, 5000), .98, .1)
@som('VanBuraco', cauda=True)
def _(i):
    x = np.zeros(int(1.6*SR))
    for em, g in ((.03, 1.), (.19, .75)): poe(x, em, golpe(95, 38, .10), 1.6*g); poe(x, em, sopro(.10, 90, 900, .003, .03), .9*g); poe(x, em+.012, casca(125, 12, .55, .07, 1.6, .6), .8*g)
    e = .06
    for k in range(20): poe(x, e, (LATA() if k % 3 else frigideira(1.25)*.35), .55*.88**k*U(.6, 1.1)); e += U(.018, .06)
    m = int(.5*SR); poe(x, .24, adere(curva(m, [0, .3, 1], [140, 260, 90]), modos([830, 1500], [.018, .01], [1, .6], .4), .1)*np.hanning(m), .16); return fecha(sala(x, .12, .35, 5000), 1.3, .2)
@som('VanRadio', laco=True, pico=.55)                    # sambinha proprio, re maior, 4 compassos, alto-falante de feira
def _(i):
    s = .375; n = int(6*SR); x = np.zeros(n)
    toca(x, metal, '-:.5 78:.5 78:.5 76:.5 78:1 74:.5 71:.5 | 75:1 -:.5 71:.5 75:.5 78:.5 81:1 | 79:.5 79:.5 78:.5 76:.5 71:1 -:.5 76:.5 | 73:.5 76:.5 79:1 78:.5 76:.5 73:.5 -:.5', s, 0, .55, True, corta=.8, forca=.5)
    for c, (b, a) in enumerate(((50, (66, 69, 74)), (47, (66, 69, 75)), (40, (67, 71, 76)), (45, (67, 73, 76)))):
        for q in (0, .75, 1.5, 2, 2.75, 3.25, 3.5): [poe(x, (c*4+q)*s+.006*k, cavaco(m, .13), .30, True) for k, m in enumerate(a)]                              # cavaquinho
        [poe(x, (c*4+q)*s, baixo(b+d, .4), .5*g, True) for q, d, g in ((0, 0, .7), (1.5, 0, .5), (2, 7, 1.), (3.5, 7, .5))]; [poe(x, (c*4+q)*s, golpe(100, 62, .12), g, True) for q, g in ((0, .35), (2, .9))]
        [poe(x, (c*4+q)*s, chocalho(), .16 if q % 1 else .28, True) for q in np.arange(0, 4, .25)]; [poe(x, (c*4+q)*s, modos([820, 1500], [.018, .01], [1, .5], .3), .35, True) for q in (0, .5, 1.25, 1.75, 2.25, 3, 3.5)]                  # pandeiro e tamborim
    y = filtro(x, 480, 2900, True); y = np.tanh(2.4*y/y.std()*.5)+.05*filtro(ruido(6.), 900, 4000, True)+.05*np.sin(pi2*120*T_(6.)); return sala(filtro(y, 420, 3300, True), .10, .2, 3000, True)

# ---------- efeitos: rua e porta ----------
def pingos(D, taxa, a, b, tau, volta=True): n = int(D*SR); e = np.zeros(n); k = int(taxa*D); np.add.at(e, S.r.integers(0, n, k), np.minimum(S.r.pareto(2.5, k)+.15, 5)*S.r.choice([-1, 1], k)); return filtro(np.fft.irfft(np.fft.rfft(e)*np.fft.rfft(ruido(tau*6)*np.exp(-T_(tau*6)/tau), n), n), a, b, volta)
@som('ChuvaLeve', laco=True, pico=.60)
def _(i):
    D = 12.; t = T_(D); x = pingos(D, 420, 1200, 9000, .0011)*.8+filtro(ruido(D), 1500, 9000, True)*.10*(1+.25*np.sin(pi2*2*t/D))+filtro(ruido(D), 250, 1100, True)*.06*(1+.3*np.sin(pi2*3*t/D+1))
    for _ in range(60): f = U(700, 2200); poe(x, U(0, D), bolha(f, 12/f+.01, U(.4, 1.2)), U(.05, .28), True)
    return sala(np.tanh(x/x.std()*.28), .15, .7, 6000, True)
@som('PneuMolhado', laco=True, pico=.60)                 # chiado da agua que a banda levanta, e as emendas do asfalto
def _(i):
    D = 6.; t = T_(D); g = 1+.16*np.sin(pi2*2*t/D)+.09*np.sin(pi2*7*t/D+1); x = filtro(ruido(D), 1100, 7500, True)*.5*g+filtro(ruido(D), 70, 380, True)*.8+pingos(D, 260, 2500, 9000, .0008)*.35
    for k in range(4): poe(x, k*1.5+.2, golpe(88, 52, .03), .9, True); poe(x, k*1.5+.34, golpe(84, 50, .03), .7, True)
    return sala(x, .08, .3, volta=True)
@som('PortaAutAbre', cauda=True)                         # ninguem chegou perto do sensor
def _(i):
    x = np.zeros(int(2.4*SR)); poe(x, .03, modos([2400, 4700], [.006, .003], [1, .5], .3), .35); poe(x, .16, golpe(120, 60, .05), .9); poe(x, .16, sopro(.20, 250, 3000, .015, .05), .7)
    d = 1.38; n = int(d*SR); v = curva(n, [0, .22, .75, 1], [.1, 1, .85, .06]); p = pi2*np.cumsum(60+150*v)/SR; poe(x, .24, (np.sin(p)+.6*np.sin(2*p)+.45*np.sin(5.03*p)+.25*np.sin(9.1*p))*(.3+.7*v)*(1+.1*lento(n, 20)), .20); poe(x, .24, filtro(ruido(d), 180, 1700)[:n]*v, .40)
    k = np.flatnonzero(np.diff(np.floor(np.cumsum(v*15)/SR)) > 0); [poe(x, .24+q/SR, casca(U(560, 640), 7, .5, .014, .5), .16*U(.6, 1.2)) for q in k]
    m = int(.5*SR); poe(x, .75, adere(curva(m, [0, .5, 1], [210, 330, 240]), modos([1250, 2050], [.02, .012], [1, .6], .3), .07)*np.hanning(m), .10); poe(x, 1.63, golpe(130, 62, .06), .9); poe(x, 1.63, casca(260, 9, .5, .05, .9), .45); return fecha(sala(x, .30, 1.1, 4200), 2., .25)
@som('PortaAutFecha', cauda=True)                        # desliza cada vez mais depressa, bate, e o predio inteiro ouve
def _(i):
    x = np.zeros(int(3.*SR)); d = .82; n = int(d*SR); v = curva(n, [0, .3, 1], [.05, .35, 1.])**1.2; p = pi2*np.cumsum(50+120*v)/SR; poe(x, .03, (np.sin(p)+.6*np.sin(2*p)+.4*np.sin(5.03*p))*v, .20); poe(x, .03, filtro(ruido(d), 120, 1900)[:n]*v, .50)
    k = np.flatnonzero(np.diff(np.floor(np.cumsum(v*24)/SR)) > 0); [poe(x, .03+q/SR, casca(600, 7, .5, .014, .5), .26*v[q]) for q in k]; e = .86
    poe(x, e, golpe(95, 34, .26, 1.4), 2.0); poe(x, e, golpe(190, 72, .07), 1.2); poe(x, e, casca(74, 18, .55, .34, 1.5, .55), 1.1); poe(x, e, sopro(.16, 150, 5000, .001, .035), .9); poe(x, e, modos([146.8, 155.6, 220, 311], [.9, .9, .6, .45], [1, .9, .5, .4], 3), .30)      # re contra mi bemol dentro do ferro
    [poe(x, e+.04+.045*q*U(.8, 1.2), casca(420, 9, .5, .03, .4), .34*.75**q) for q in range(8)]
    poe(x, 1.62, casca(300, 9, .5, .05, .6), .55); poe(x, 1.62, golpe(210, 95, .03), .8); poe(x, 1.69, modos([1700, 3100, 5200], [.012, .008, .004], [1, .7, .4], .25), .5)                                             # tranca
    return fecha(sala(x, .42, 1.9, 3600), 2.4, .45)
@som('CidadeLonge', laco=True, pico=.45)                 # avenida a dez quadras e um cachorro que tambem nao dorme
def _(i):
    D = 16.; n = int(D*SR); t = T_(D); x = filtro(ruido(D), 50, 260, True)*(1+.3*np.sin(pi2*t/D)+.15*np.sin(pi2*3*t/D+2))+.22*filtro(ruido(D), 260, 1100, True)*(1+.3*np.sin(pi2*2*t/D+1)); x /= x.std(); x *= .22
    for em, d, f in ((1.5, 4.5, 700), (8.8, 5.2, 520)): m = int(round(d*SR)); poe(x, em, filtro(ruido(d), 120, f)*np.hanning(m)**1.5, .9, True)
    for em, g in ((3.1, 1.), (3.48, .9), (4.35, .7), (10.7, .8), (11.05, 1.), (11.42, .85), (12.5, .5)): m = int(.17*SR); y = voz(curva(m, [0, .25, 1], [330, 520, 260])*U(.95, 1.05), curva(m, [0, .08, .5, 1], [0, 1, .6, 0]), [(780, 3, 1), (1500, 4, .6), (2600, 5, .2)], .25, .5, .8); poe(x, em, longe(y, 1500, 1.2), .36*g, True)
    return sala(filtro(x, 45, 2200, True), .25, 1.2, 2200, True)

# ---------- efeitos: pontuacao ----------
@som('Corte')                                            # a mao no disco: a orquestra inteira engasga em um quarto de segundo
def _(i):
    x = np.zeros(int(1.2*SR)); [poe(x, 0, arco(m, .9, .005), .5) for m in (50, 62, 69, 77)]; [poe(x, 0, metal(m, .9, .9), .3) for m in (58, 65, 74)]
    d = .27; t = T_(d); y = np.interp(np.cumsum((1-t/d)**1.3)/SR+.12, np.arange(len(x))/SR, x)*np.clip(t/.002, 0, 1); z = np.zeros(int(.55*SR)); poe(z, 0, y/np.abs(y).max(), .8)
    m = int(.11*SR); w = filtro(ruido(.11), 500, 6500)[:m]*np.hanning(m); poe(z, .19, varre(w, curva(m, [0, .6, 1], [900, 3600, 1200]), 2.), 1.6); poe(z, .295, golpe(210, 75, .035, .2), .9); poe(z, .295, modos([900, 2100], [.006, .003], [1, .5], .4), .35); return sala(z, .04, .15)
@som('Tensao4', cauda=True)                              # 5 s subindo e 1 s de nada: o nada faz parte do arquivo
def _(i):
    d = 5.; n = int(d*SR); t = T_(d); u = t/d; x = np.zeros(n)
    for k, (m, sobe) in enumerate(((38, 12), (45, 13), (50, 14), (51, 17), (57, 19), (62, 23), (69, 25))): x += serra(np.cumsum(hz(m+sobe*u**1.6)*(1+.006*np.sin(pi2*(4+3*u+.3*k)*t+k)))/SR+k*.13)*.3*(.6+.4*np.sin(pi2*np.cumsum(5+13*u+k*.2)/SR))
    x = filtro(x, 60, 1200)*(1-u)+filtro(x, 200, 7000)*u; x = x*(.08+.92*u**1.7)+filtro(ruido(d), 1500, 11000)*.35*u**3.5; q = .1
    while q < 4.93: poe(x, q, golpe(96, 44, .07), .35+.9*q/d); q += np.interp(q, [0, 5], [.72, .12])
    y = sala(x, .28, 1., 6000)[:n]; y[-int(.006*SR):] *= np.linspace(1, 0, int(.006*SR)); return np.r_[y, np.zeros(SR)]
@som('Titulo', cauda=True)                               # DEU BICHO!: pancada, metais em semitom, e uma unha descendo
def _(i):
    x = np.zeros(int(3.6*SR)); m = int(.16*SR); poe(x, 0, filtro(ruido(.16), 900, 9000)[:m]*np.linspace(0, 1, m)**3, .5); e = .16
    poe(x, e, golpe(120, 32, .45, 2.4), 1.9); poe(x, e, timpano(38), 1.1); poe(x, e, casca(62, 20, .5, .55, 1.2, .5), .9); poe(x, e, sopro(.2, 200, 8000, .001, .04), .9); poe(x, e, prato(2.6), .45)
    [poe(x, e, metal(k, .75, 1.), .42) for k in (26, 38, 50, 57, 62, 63)]; [poe(x, e, arco(k, 1.5, .01, 1.2, 4, .7), .26) for k in (50, 62, 69, 75, 86)]; k = int(.75*SR); poe(x, .85, adere(curva(k, [0, 1], [420, 120]), casca(1500, 8, .4, .03, .2, .2), .06)*np.hanning(k), .22)
    return fecha(sala(mestre(x), .40, 1.9, 4500), 3., .8)

# ---------- falas de mentirinha ----------
VOG = dict(a=(760, 1300, 2500), e=(470, 1880, 2600), E=(600, 1720, 2550), i=(310, 2230, 3000), o=(480, 900, 2450), O=(620, 1000, 2500), u=(340, 760, 2350), A=(560, 1180, 2450))     # A = a nasal
CON = dict(b=(.10, 900, 0, 0), d=(.10, 1800, 0, 0), g=(.10, 2100, 0, 0), p=(0, 900, 900, .5), t=(0, 1800, 4300, .6), k=(0, 2100, 2200, .6), m=(.42, 1000, 0, 0), n=(.42, 1600, 0, 0), r=(.22, 1500, 0, 0), l=(.55, 1300, 0, 0), y=(.75, 2300, 0, 0), w=(.65, 700, 0, 0), s=(.0, 1800, 6000, 1), x=(.0, 1900, 3200, 1.1), f=(.0, 1000, 5200, .5), v=(.35, 1000, 3800, .25), h=(.10, 0, 1500, .9))     # voz na oclusao, F2 de onde parte, ruido, quanto
def fala(p, txt, forma=None, fim=0.):                    # 'ba:16:2' = silaba, centesimos, semitons; consoante fecha a boca, vogais deslizam; 'rr' vibra
    sil = [q.split(':') for q in txt.split()]; T, F, A, tp, P, chia = [0.], [], [0.], [], [], []; em = .02; esc = p['esc']; F1, F2, F3 = [], [], []
    for q, d, st in sil:
        d = float(d)/100*p['ritmo']*U(.94, 1.06)
        if q == '_': A += [0, 0]; T += [em+.012, em+d-.005]; em += d; continue
        c = q.rstrip('aeEioOuA'); v = [VOG[k] for k in q[len(c):]]; cd = min(.075 if c in ('s', 'x', 'f', 'h') else .05, .42*d) if c else .012; lv, lo, rz, rg = CON[c[0]] if c else (.55, 0, 0, 0)
        T += [em+.010, em+cd*.85, em+cd+.018, em+max(cd+.03, .72*d), em+d]; A += [lv, lv, 1, .92, .62]; F.append((em, v[0], lo, c)); F1 += [(em, 280 if c and c != 'h' else v[0][0]), (em+cd+.03, v[0][0]), (em+.72*d, v[-1][0])]
        F2 += [(em, lo or v[0][1]), (em+cd+.035, v[0][1]), (em+.72*d, v[-1][1])]; F3 += [(em, v[0][2]), (em+.72*d, v[-1][2])]; tp.append(em+cd+.45*(d-cd)); P.append(float(st))
        if rz: chia.append((em if rg > .7 or c == 'v' else em+cd*.8, cd*1.25 if rg > .7 else .028, rz, rg))
        if c == 'rr': chia.append((em, d, 0, 0))
        em += d
    n = int((em+.07)*SR); t = np.arange(n)/SR; liso = lambda y, ms: np.convolve(np.pad(y, int(ms*SR/1000)//2, 'edge'), (lambda h: h/h.sum())(np.hanning(int(ms*SR/1000)//2*2+1)), 'valid')
    a = liso(np.interp(t, T+[em+.05], A+[0]), 14); f0 = p['f0']*2**((liso(np.interp(t, [0]+tp+[em], [P[0]-1]+P+[P[-1]+fim]), 60)-1.2*t/em)/12)*(1+p['trem']*np.sin(pi2*7.5*t+U(0, 6)))
    a = a*(1+.10*lento(n, 28))*(1 if forma is None else curva(n, *forma))
    for e, d, rz, _ in chia:
        if not rz: k = (t > e) & (t < e+d); a[k] *= .45+.55*np.abs(np.sin(np.pi*(t[k]-e)*p['vibra']))                                       # chilreio: a lingua bate, o bicho aparece
    f1, f2, f3 = (liso(np.interp(t, *zip(*q)), 26)*esc*z for q, z in ((F1, 1), (F2, p['labio']), (F3, 1))); f1 = np.maximum(f1, f0*1.02)              # voz fina: o primeiro formante acompanha a nota
    x = voz(f0, a, [(f1, 4.5, 1), (f2, 6.5, p['g2']), (f3, 7, p['g3']), (3750*esc, 6, p['g3']*.5)]+([(1050, 5, p['nariz']), (2750, 6, p['nariz']*.8)] if p['nariz'] else []), p['ar'], p['rouco'], p['cai'])
    x /= x.std()*3.2
    for e, d, rz, g in chia:
        if rz: m = int(round(d*SR)); poe(x, e, filtro(ruido(d), rz*.62*esc**.5, min(rz*1.6*esc**.5, 16000))*(np.hanning(m) if d > .03 else np.exp(-np.arange(m)/SR/.007)), .17*g)
    return x
def gente(**k): return {**dict(esc=1., ritmo=1., ar=.12, rouco=.0, cai=.9, labio=1., g2=.7, g3=.35, nariz=0., trem=0., vibra=24), **k}
BANDIT = gente(f0=128, esc=1.0, ritmo=1.05, ar=.13, rouco=.22, cai=.95, g2=.62, g3=.25, vibra=20)          # peito aberto, areia na garganta
CHONKY = gente(f0=198, esc=.93, ritmo=1.12, ar=.20, cai=1.25, labio=.82, g2=.5, g3=.14, trem=.012)          # bochecha cheia: labio redondo, agudo macio
SNEAKY = gente(f0=278, esc=1.20, ritmo=.84, ar=.10, rouco=.10, cai=.62, g2=.9, g3=.65, nariz=.65, vibra=30)  # pelo nariz, de lado
SPARKY = gente(f0=415, esc=1.42, ritmo=.80, ar=.16, cai=.70, g2=.9, g3=.70, trem=.028, vibra=34)            # fininho e tremendo
LOCUTOR = gente(f0=158, esc=1.03, ritmo=.92, ar=.06, cai=.7, g2=.9, g3=.6)
DOM = gente(f0=74, esc=.86, ritmo=1.35, ar=.24, rouco=.45, cai=1.0, labio=.92, g2=.5, g3=.2)
def rabo(p, d, f): return trinado(d, ([0, .3, 1], [f*.9, f*1.15, f*.7]), (p['vibra']*.8, p['vibra']), ([0, .15, 1], [0, 1, 0]), .25, .3)      # chilreio de guaxinim no fim da frase
RISO = ([0, .25, 1], [.75, 1, .45])
@som('VozBandit', 5)
def _(i):
    x = fala(BANDIT, *[('ha:14:1 pa:15:4 zi:0:0'.replace(' zi:0:0', '')+' ya:20:3 _:7:0 fi:13:2 zas:0:0'.replace(' zas:0:0', '')+' ko:16:3 ta:30:-4', None, -3), ('tEi:16:0 tu:12:1 mu:15:0 du:12:2 yu:18:3 tu:26:8', None, 3), ('va:14:6 mo:15:9 _:5:0 ba:13:7 ta:14:10 lau:36:12', ([0, .5, 1], [.8, 1, 1]), -7),
        ('mu:15:-3 na:12:-4 u:14:-2 mE:12:-4 du:15:-5 rro:26:-7', ([0, 1], [.8, .5]), -2), ('hE:15:5 hE:14:7 hE:14:5 ha:16:4 ha:17:1 hu:24:-3', RISO, -3)][i-1]); return sala(x, .05, .2, 6000)
@som('VozChonky', 5)
def _(i):
    x = fala(CHONKY, *[('o:18:0 mo:16:3 bu:15:5 la:18:4 xa:17:2 mu:32:-3', None, -3), ('mO:17:1 pAo:26:3 _:6:0 nu:14:2 tEi:36:9', None, 4), ('u:12:5 wau:34:12 _:4:0 ko:14:9 mi:17:12 da:36:10', ([0, .3, 1], [.8, 1, 1]), -8),
        ('nu:18:-1 nA:20:1 mu:18:-2 bo:16:-3 yo:34:-6', ([0, 1], [.85, .5]), -3), ('ho:16:4 ho:15:7 ho:15:6 hu:15:8 hu:15:5 ho:26:0', RISO, -4)][i-1])
    if i == 5: poe(x, len(x)/SR-.12, folego(.25, [((700, 1500), 3, 1), (2600, 4, .4)], (.6, .3), 300, 7000), .12)
    return sala(x, .05, .2, 6000)
@som('VozSneaky', 5)
def _(i):
    x = fala(SNEAKY, *[('ti:11:2 ke:10:4 ti:10:3 si:13:5 pa:11:2 le:12:3 zi:0:0'.replace(' zi:0:0', '')+' nau:32:-3', None, -4), ('i:12:3 _:5:0 si:13:5 ki:11:2 lE:12:3 nu:13:4 E:34:11', None, 2), ('a:10:8 _:3:0 fa:13:11 si:12:9 li:13:12 mi:12:9 yau:36:7', None, -8),
        ('ne:12:-2 ni:11:-1 ne:11:-3 xi:15:-2 ni:12:-4 rre:26:-5', ([0, 1], [.8, .55]), -3), ('hi:11:9 hi:10:7 hi:10:9 hi:10:6 _:6:0 ke:10:8 hE:11:5 hE:22:1', RISO, -3)][i-1])
    if i in (1, 5): poe(x, len(x)/SR-.10, rabo(SNEAKY, .22, 620), .11)
    return sala(x, .05, .2, 7500)
@som('VozSparky', 5)
def _(i):
    x = fala(SPARKY, *[('te:12:0 ki:10:2 te:10:1 di:11:3 bi:11:2 _:6:0 pi:11:4 tu:11:2 ta:28:-2', None, -3), ('i:12:2 si:12:4 _:7:0 i:12:3 si:11:4 du:11:3 pi:12:6 fi:32:11', None, 4), ('ai:16:10 ai:14:12 ai:15:9 _:4:0 ki:11:10 bi:12:13 yE:36:8', None, -9),
        ('bi:12:-2 du:11:-3 bi:10:-1 du:11:-3 te:11:-2 mi:12:-4 mi:11:-3 nu:26:-6', ([0, 1], [.85, .5]), -2), ('hi:10:5 hi:9:8 hi:9:6 hi:9:9 hi:9:7 hi:9:10 hi:10:6 hiu:26:2', RISO, 5)][i-1])
    if i in (2, 3, 5): poe(x, len(x)/SR-.10, rabo(SPARKY, .20, 900), .12)
    return sala(x, .05, .2, 8500)
@som('VozChonkyNao', cauda=True)                         # por uma ervilha
def _(i):
    n = int(2.75*SR); t = np.arange(n)/SR; u = np.linspace(0, 1, n); f = curva(n, [0, .05, .16, .42, .58, .82, 1], [175, 230, 392, 430, 385, 250, 150])*(1+np.interp(u, [0, .25, .5, 1], [0, .008, .045, .06])*np.sin(pi2*np.cumsum(np.interp(u, [0, 1], [6.2, 4.6]))/SR))
    f *= 1+.45*np.exp(-((u-.60)/.010)**2)                                                                                                     # a voz quebra
    a = curva(n, [0, .015, .05, .075, .4, .7, .92, 1], [0, .4, .45, 1, 1, .85, .45, 0]); F1 = np.maximum(curva(n, [0, .05, .12, .6, .85, 1], [270, 280, 760, 720, 500, 400]), f*1.02); F2 = curva(n, [0, .05, .12, .6, .85, 1], [1400, 1500, 1200, 1100, 820, 740])
    x = voz(f, a, [(F1, 4, 1), (F2, 6, .6), (2350, 7, .2), (950, 5, .3)], .16, .10, 1.05); x /= x.std()*3; y = np.zeros(int(3.6*SR)); poe(y, .04, x); return fecha(sala(y, .30, 1.3, 4500), 3., .3)
@som('VozTodos', cauda=True)                             # 'junto!': cada um chega na hora que conseguiu
def _(i):
    x = np.zeros(int(1.3*SR))
    for p, em, st, g in ((BANDIT, .0, 3, 1.), (CHONKY, .035, 4, .95), (SNEAKY, .015, 3, .75), (SPARKY, .05, 4, .7)): poe(x, em, fala({**p, 'ritmo': 1.}, 'xu:22:%d nu:9:%d tu:46:%d' % (st, st+2, st+5), None, -6), g)
    return fecha(sala(x, .10, .35, 7000), 1., .12)
@som('VozLocutor', 3)                                    # sorriso de orelha a orelha por um alto-falante de tv
def _(i):
    x = fala(LOCUTOR, *[('hE:12:5 pi:13:10 ma:32:7 _:9:0 a:10:3 ki:15:8 su:10:5 fa:12:4 mi:16:9 lya:22:3'.replace('lya', 'ya'), None, -2), ('pAo:24:9 _:5:0 fu:13:4 ta:20:9 _:5:0 bi:12:4 ko:15:8 tu:14:5 i:12:6 mu:14:9 tu:16:7 mais:0:0'.replace(' mais:0:0', '')+' mai:34:3', None, -2), ('ve:13:3 ya:13:6 _:4:0 ko:12:4 Ei:16:8 _:4:0 hE:12:9 pi:13:13 ma:48:8', None, -5)][i-1])
    y = filtro(sala(x, .10, .25, 5000), 320, 3300); y = np.tanh(y/y.std()*.55); return filtro(y, 300, 3500)+.012*filtro(ruido(len(y)/SR)[:len(y)], 800, 3400)
@som('VozDom', 2, cauda=True)                            # 'interessante' e a ordem: nao levanta a voz porque nunca precisou
def _(i):
    x = fala(DOM, *[('i:16:1 te:18:0 re:16:2 sA:30:1 ti:30:-4', None, -3), ('E:14:0 kO:20:2 te:16:0 _:14:0 E:15:1 si:18:0 kua:24:1 tu:32:-5', None, -3)][i-1]); poe(x, .02, filtro(ruido(len(x)/SR-.03), 60, 240), .02); y = np.zeros(len(x)+int(.5*SR)); poe(y, .03, x); return fecha(sala(y, .24, .9, 2800), len(y)/SR, .3)

# ---------- conferencia (le o WAV gravado) ----------
def tom(x):                                              # mediana da altura por autocorrelacao, so nos quadros com voz
    m = 2048; q = []
    for i in range(0, len(x)-m, 512):
        y = x[i:i+m]*np.hanning(m)
        if np.sqrt((y**2).mean()) < .25*np.sqrt((x**2).mean()): continue
        a = np.fft.irfft(np.abs(np.fft.rfft(y, 2*m))**2)[:m]; a /= a[0]*(1-np.arange(m)/m*.9); lo, hi = SR//1100, SR//55; seg = a[lo:hi]; pk = np.flatnonzero((seg[1:-1] > seg[:-2]) & (seg[1:-1] >= seg[2:]) & (seg[1:-1] > .85*seg.max()))
        if seg.max() > .35 and len(pk): q.append(SR/(lo+1+pk[0]))
    return float(np.median(q)) if q else 0.
DURA = dict(TemaErvilha=22, TemaPlano=38, TemaMontagem=30, TemaVan=30, TemaChegada=20, TemaCasa=24, TemaDomFinal=16, TemaFuga=24, JingleHappy=9, Ronco=2.5, ErvilhaQuica=2, Moeda=1.6, TralhaCai=2.2, VanLiga=2.6, VanNaoPega=1.8, VanRadio=6, PortaAutAbre=2, PortaAutFecha=2.4, Tensao4=6, Titulo=3, VozChonkyNao=3, VozTodos=1)
def confere(p, nome, laco):
    with wave.open('%s/%s.wav' % (p, nome)) as w: assert w.getparams()[:3] == (1, 2, SR), nome; x = np.frombuffer(w.readframes(w.getnframes()), '<i2')/32767
    assert .2 < np.abs(x).max() < .9, nome; assert nome not in DURA or abs(len(x)/SR-DURA[nome]) < .12, (nome, len(x)/SR)
    if laco: d = np.abs(np.diff(x)); assert abs(x[0]-x[-1]) <= np.quantile(d, .999), nome          # o degrau da volta cabe entre os degraus normais do som
    C = np.abs(np.fft.rfft(x))**2; return x, (C*np.fft.rfftfreq(len(x), 1/SR)).sum()/C.sum()
if __name__ == '__main__':
    p = sys.argv[1]; so = sys.argv[2] if len(sys.argv) > 2 else ''; medidas = {}
    for nome, f, i, laco, cauda, pico in S.SONS:
        if not nome.startswith(so): continue
        S.r = np.random.default_rng(zlib.crc32(nome.encode())); y = f(i); assert np.isfinite(y).all(), nome; x = S.salva(p, nome, y, laco, cauda, .8)*pico/.8
        with wave.open('%s/%s.wav' % (p, nome), 'wb') as w: w.setparams((1, 2, SR, 0, 'NONE', '')); w.writeframes(np.round(x*32767).astype('<i2').tobytes())
        S.mede(nome, x, laco); medidas[nome] = confere(p, nome, laco)
    if not so:
        q = {}
        for b in ('Bandit', 'Chonky', 'Sneaky', 'Sparky'):
            v = [medidas['Voz%s%d' % (b, k)] for k in range(1, 6)]; assert all(.7 <= len(x)/SR <= 1.8 for x, _ in v), (b, [len(x)/SR for x, _ in v]); q[b] = (np.median([tom(x) for x, _ in v]), np.median([c for _, c in v])); print('%s: tom %.0f Hz, centroide %.0f Hz' % (b, *q[b]))
        for k, folga in ((0, 1.2), (1, 1.1)): o = sorted(z[k] for z in q.values()); assert all(b > a*folga for a, b in zip(o, o[1:])), q
        with zipfile.ZipFile(p+'/Sons4.zip', 'w', zipfile.ZIP_DEFLATED) as z: [z.write('%s/%s.wav' % (p, s[0]), s[0]+'.wav') for s in S.SONS]
        print(len(S.SONS), 'sons, conferidos')
