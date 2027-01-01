"""Transforma a fala de uma pessoa em fala de guaxinim: a frase continua inteligivel, a garganta e que encolhe.
  python3 voz_guaxinim.py entrada.(wav|mp3|m4a|ogg) personagem saida.wav     personagem: Bandit, Chonky, Sneaky ou Sparky
  python3 voz_guaxinim.py --teste                                            confere altura e formantes com um sinal sintetico
Use so voz de quem autorizou. Grave perto do microfone, sem musica e sem eco. Precisa do ffmpeg para ler a entrada.
Metodo (TD-PSOLA): recorta a fala ciclo a ciclo da garganta; espacar os ciclos muda a altura, encolher cada ciclo muda os formantes, a duracao fica igual."""
import os, subprocess, sys, tempfile, wave, zlib
import numpy as np
import som_filme as M
import som_loja as S
from som_loja import SR, filtro, lento, pi2, poe
# tom = altura; garganta = formantes; grunhido = subharmonicos; ar = sopro; rabo = gestos do chilreio no fim da frase (os mesmos de som_filme)
GENTE = dict(Bandit=dict(p=M.BANDIT, tom=1.28, garganta=1.20, grunhido=.26, ar=.05, rabo='G:9:0>-2 U:22:1>-4'), Chonky=dict(p=M.CHONKY, tom=1.50, garganta=1.14, grunhido=.12, ar=.09, rabo='W:10:1>3 U:20:2>-4'),
    Sneaky=dict(p=M.SNEAKY, tom=1.72, garganta=1.36, grunhido=.16, ar=.05, rabo='T:22:0>2 Q:8:2>8'), Sparky=dict(p=M.SPARKY, tom=2.05, garganta=1.50, grunhido=.10, ar=.08, rabo='Q:6:0>4 _:2 T:22:3>-1'))

def le(caminho):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-i', caminho, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True)
    if r.returncode: raise SystemExit('ffmpeg nao leu %s: %s' % (caminho, r.stderr.decode(errors='replace').strip()))
    x = np.frombuffer(r.stdout, '<f4').astype(float)
    if len(x) < SR*.2 or np.abs(x).max() < 1e-4: raise SystemExit('audio vazio ou curto demais: '+caminho)
    return x/np.abs(x).max()
def rms(x, ms): m = int(SR*ms/1000); return np.sqrt(np.convolve(x*x, np.hanning(m)/np.hanning(m).sum(), 'same')+1e-12)
def altura(x, passo=441, m=1764, lo=65., hi=480.):        # f0 por quadro (0 = sem voz): autocorrelacao normalizada + caminho de menor custo, que evita pulo de oitava
    y = np.pad(filtro(x, 60, 1100), (m//2, m)); w = np.hanning(m); R = np.fft.irfft(np.abs(np.fft.rfft(w, 2*m))**2)[:m]; a, b = int(SR/hi), int(SR/lo); cand = []; piso = .03*np.sqrt((x*x).mean())
    for i in range(0, len(x), passo):
        q = y[i:i+m]*w; c = np.fft.irfft(np.abs(np.fft.rfft(q, 2*m))**2)[:m]; v = [(0., .42)]                                              # sem voz custa como correlacao .58
        if np.sqrt((q*q).mean()) > piso:
            c = c/(c[0]*R/R[0]+1e-12); k = a+np.flatnonzero((c[a:b] > c[a-1:b-1]) & (c[a:b] >= c[a+1:b+1])); k = k[np.argsort(-c[k])[:5]]; v += [(SR/j, 1-min(c[j], 1)+.03*np.log2(hi/(SR/j))) for j in k]       # empate: fica a mais aguda
        cand.append(v)
    custo = [c for _, c in cand[0]]; volta = []
    for u, v in zip(cand, cand[1:]):
        z = [[custo[i]+((.0 if f == g else .20) if not f or not g else min(1.2, 1.6*abs(np.log2(f/g)))) for i, (f, _) in enumerate(u)] for g, _ in v]; k = [int(np.argmin(l)) for l in z]; volta.append(k); custo = [l[j]+c for l, j, (_, c) in zip(z, k, v)]
    j = int(np.argmin(custo)); f = [cand[-1][j][0]]
    for u, k in zip(cand[-2::-1], volta[::-1]): j = k[j]; f.append(u[j][0])
    return np.array(f[::-1])
def marcas(x, f0, passo=441):                            # um ponto por ciclo, preso ao pico da onda; sem voz, a cada 5 ms
    y = filtro(x[::-1], None, 900)[::-1]; y = filtro(y, None, 900); f = np.repeat(f0, passo)[:len(x)]; f = np.pad(f, (0, len(x)-len(f)), 'edge'); i = 0.; o = []
    while i < len(x):
        k = int(i); T = SR/f[k] if f[k] else SR*.005
        if f[k]: r = int(T*(.5 if not o or not o[-1][2] else .16)); a = max(k-r, 0); k = a+int(np.argmax(y[a:k+r+1])); k = max(k, o[-1][0]+int(.5*T)) if o else k
        if k >= len(x): break
        o.append((k, T, f[k] > 0)); i = k+T
    return o
def psola(x, tom, garganta, grunhido, f0, melodia=1., pressa=1.):   # melodia > 1 exagera a entonacao da pessoa; pressa > 1 fala mais rapido
    ms = marcas(x, f0); pos = np.array([m[0] for m in ms])/pressa; meio = np.median(f0[f0 > 0]) if (f0 > 0).any() else 150.; fim = int(len(x)/pressa); y = np.zeros(fim+SR); g = np.pad(filtro(x, None, 16500/garganta), SR//10); em = float(pos[0]); k = 0
    while em < fim:
        j = np.searchsorted(pos, em); j = j-1 if j == len(pos) or j and em-pos[j-1] < pos[j]-em else j; c, T, voz = ms[j]; h = int(T/garganta); u = np.arange(-h, h+1); i = c+SR//10+u*garganta          # o ciclo encolhe: a garganta tambem
        q = np.interp(i, np.arange(len(g)), g)*(.5+.5*np.cos(np.pi*u/(h+1))); a = 1-grunhido*(k % 2)-.5*grunhido*(k % 3 == 0) if voz else 1.                                                             # ciclos alternados mais fracos = f0/2 e f0/3: rosnado preso a voz
        d = int(em)+u; ok = d >= 0; y[d[ok]] += q[ok]*a; em += T/(tom*np.clip(SR/T/meio, .5, 2)**(melodia-1))*(1+(.006*S.r.normal() if voz else .25*S.r.uniform(-1, 1))) if voz else T/garganta*(1+.25*S.r.uniform(-1, 1)); k += 1
    y = y[:fim]; e = np.interp(np.arange(fim)*pressa, np.arange(len(x)), rms(x, 25)); return y*np.minimum(e/(rms(y, 25)+1e-6), 8)
def frases(x):                                           # trechos de fala separados por 0,28 s de silencio
    e = rms(x, 30); k = np.flatnonzero(e > .07*np.quantile(e, .98)); c = np.flatnonzero(np.diff(k) > .28*SR); return list(zip(k[np.r_[0, c+1]], k[np.r_[c, len(k)-1]]))
def acorda(x):                                           # microfone abafado: iguala o volume das frases e devolve o brilho que faltou, fabricado do proprio medio
    e = rms(x, 400); x = x*np.clip(.12/(e+.004), 0, 9); m = filtro(x, 1400, 4200); b = filtro(np.tanh(m/(rms(m, 30)+1e-4)*1.6)*rms(m, 30), 3800, 12000); y = filtro(x, 90, None)+.9*filtro(x, 1800, 6000)+1.1*b; return y/np.abs(y).max()
def guaxinim(x, quem, efeitos=True, **troca):
    g = {**GENTE[quem], **troca}; S.r = np.random.default_rng(zlib.crc32(quem.encode())); x = filtro(x, 70, None); f0 = altura(x); y = psola(x, g['tom'], g['garganta'], g['grunhido'] if efeitos else 0., f0, g.get('melodia', 1.) if efeitos else 1., g.get('pressa', 1.) if efeitos else 1.)
    if not efeitos: return y
    n = len(y); y *= 1-.10*(.5+.5*np.sin(pi2*np.cumsum(g['p']['trino']*(1+.15*lento(n, 6)))/SR)); e = rms(y, 20); y += g['ar']*2.2*filtro(S.r.normal(size=n), 1800, 9000)*e                                     # tremor de bicho e ar, os dois discretos
    e = rms(y, 40); ref = np.quantile(e, .9); y *= np.clip((e/ref+1e-9)**-.35, .5, 1.9)*np.clip(e/ref/.03, 0, 1); y = np.r_[y, np.zeros(int(.5*SR))]; fs = frases(x); alvo = np.sqrt((y[:n][e > .3*ref]**2).mean())       # compressao 1,5:1 e porta para o chiado do quarto
    for k, (a, b) in enumerate(fs if g['rabo'] else []):   # rabo '' = so a fala; chilreio em toda frase cansa
        q = int(b*g.get('pressa', 1.))//441; v = f0[max(0, q-60):q+1]; v = v[v > 0]; base = np.median(v)*g['tom']*1.35 if len(v) else g['p']['f0']; t = M.bicho({**g['p'], 'f0': base}, g['rabo']); prox = fs[k+1][0] if k+1 < len(fs) else len(y); t = t[:max(0, prox-b)]          # nunca por cima da palavra seguinte
        if len(t) > SR*.12: t = t*np.clip((len(t)-np.arange(len(t)))/(.03*SR), 0, 1); poe(y, b/SR, t, .55*alvo/np.sqrt((t*t).mean()))
    y = np.tanh(y/np.abs(y).max()*1.3); return y/np.abs(y).max()*.82
def grava(caminho, x):
    assert np.isfinite(x).all() and np.abs(x).max() < 1
    with wave.open(caminho, 'wb') as w: w.setparams((1, 2, SR, 0, 'NONE', '')); w.writeframes(np.round(x*32767).astype('<i2').tobytes())

def teste():
    def cicla(f, fs): k = np.flatnonzero(np.diff(np.floor(np.cumsum(f)/SR)) > 0); e = np.zeros(len(f)); e[k] = 1; y = filtro(e, None, 700, o=1); return sum(M.varre(y, c, q)*a for c, q, a in fs)
    S.r = np.random.default_rng(1); n = int(1.6*SR); u = np.linspace(0, 1, n); jan = np.clip(np.minimum(u, 1-u)/.04, 0, 1); som1 = cicla(100+75*np.sin(np.pi*u)**2, [(700, 9, 1), (1250, 11, .8), (2600, 13, .6)])*jan; som2 = cicla(150-55*u, [(420, 7, 1), (1900, 12, .8), (2700, 13, .6)])*jan
    chi = filtro(S.r.normal(size=int(.12*SR)), 3500, 9000)*np.hanning(int(.12*SR)); x = np.r_[np.zeros(4000), som1/np.abs(som1).max(), chi*.1, np.zeros(int(.5*SR)), som2/np.abs(som2).max(), np.zeros(4000)]; x += .0005*S.r.normal(size=len(x)); x /= np.abs(x).max()*1.02
    med = lambda y: altura(filtro(y, 60, None), hi=900.); eixo = np.exp(np.linspace(np.log(250), np.log(6500), 1500)); passo = np.log(eixo[1]/eixo[0])
    def boca(y): C = np.zeros(2049); [np.add(C, np.abs(np.fft.rfft(y[i:i+4096]*np.hanning(4096)))**2, out=C) for i in range(0, len(y)-4096, 1024)]; e = np.log(np.interp(eixo, np.arange(2049)*SR/4096, C)+1e-9); k = np.hanning(141); e = np.convolve(e, k/k.sum(), 'same'); e -= np.convolve(e, np.ones(701)/701, 'same'); return e
    def desvio(a, b): z = range(0, 260); c = [np.corrcoef(a[80:1420-k], b[80+k:1420])[0, 1] for k in z]; return np.exp(int(np.argmax(c))*passo)
    with tempfile.TemporaryDirectory() as d:
        grava(d+'/a.wav', x*.9); subprocess.run(['ffmpeg', '-v', 'error', '-i', d+'/a.wav', '-q:a', '2', d+'/a.mp3'], check=True); assert abs(len(le(d+'/a.mp3'))-len(x)) < .1*SR; e = le(d+'/a.wav')
        fe = med(e); real = 100+75*np.sin(np.pi*u)**2; assert abs(np.median(fe[fe > 0])/np.median(np.r_[real, 150-55*u])-1) < .04
        for q, g in GENTE.items():
            y = guaxinim(e, q, False); fy = med(y); ok = (fe > 0) & (fy > 0); t = np.median(fy[ok]/fe[ok]); b = desvio(boca(e), boca(y)); z = guaxinim(e, q); grava(d+'/s.wav', z); extra = np.sqrt((z[len(e)-3000:]**2).mean())
            print('%-7s altura x%.3f (pedido %.2f)  formantes x%.3f (pedido %.2f)  quadros com voz %d%%  pico %.2f' % (q, t, g['tom'], b, g['garganta'], 100*ok.sum()/(fe > 0).sum(), np.abs(z).max()))
            assert abs(t/g['tom']-1) < .03 and abs(b/g['garganta']-1) < .08 and ok.sum() > .9*(fe > 0).sum() and np.abs(z).max() <= .8201 and extra > .02, q
    print('teste passou (sinal sintetico; ninguem ouviu)')
if __name__ == '__main__':
    if sys.argv[1:] == ['--teste']: teste()
    elif len(sys.argv) == 4 and sys.argv[2] in GENTE and os.path.abspath(sys.argv[1]) != os.path.abspath(sys.argv[3]): grava(sys.argv[3], guaxinim(le(sys.argv[1]), sys.argv[2]))
    else: print(__doc__); sys.exit(2)
