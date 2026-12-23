"""Da gravacao do autor para as quatro vozes do jogo: corta fala por fala e veste cada uma. So voz de quem autorizou; as gravacoes ficam fora do Git.
  python3 vozes.py pasta_gravacoes pasta_saida     espera Bandit.wav, Chonky.wav, Sneaky.wav e Sparky.wav em pasta_gravacoes
Metodo: tom e garganta mudam JUNTOS (e o tamanho do bicho que muda) com o rubberband do ffmpeg; picotar a voz ou somar brilho falso tirava 8 pontos de clareza."""
import os, subprocess, sys, tempfile
import numpy as np
import voz_guaxinim as V
SR = V.SR
# Todas agudas. O que separa uma da outra e a garganta (tamanho da boca), o ritmo e o eq. rabo e o bicho, sempre depois da fala
GENTE = dict(
    Bandit=dict(tom=1.62, garganta=1.45, pressa=1.17, eq='equalizer=f=2700:t=q:w=1:g=3', rabo='U:22:1>-4', f0=280),                                                          # firme e ligeiro, a voz limpa do grupo
    Chonky=dict(tom=1.92, garganta=1.16, pressa=1.06, eq='equalizer=f=380:t=q:w=.8:g=6,equalizer=f=1500:t=q:w=.9:g=-5,equalizer=f=2900:t=q:w=1:g=4', rabo='W:10:1>3 U:20:2>-4', f0=300),   # agudo de bochecha cheia: tom alto com boca grande
    Sneaky=dict(tom=1.40, garganta=1.80, pressa=1.10, eq='highpass=f=320,equalizer=f=800:t=q:w=1:g=-9,equalizer=f=2100:t=q:w=1.2:g=10,tremolo=f=36:d=.32', rabo='T:22:0>2', f0=420),    # fino, anasalado e arranhado: boca minuscula
    Sparky=dict(tom=2.55, garganta=2.05, pressa=1.32, eq='equalizer=f=1200:t=q:w=1:g=-3,equalizer=f=4200:t=q:w=1:g=3', rabo='Q:6:0>4 _:2 Q:6:2>7', f0=600))                              # o mais agudo e o mais rapido
# emocao: melodia exagera o sobe e desce da propria fala; tom e pressa multiplicam os da pessoa; treme em semitons; forca e o volume
CLIMA = dict(n=dict(melodia=1.45), grito=dict(melodia=1.75, tom=1.10, pressa=1.04, forca=1.25), drama=dict(melodia=1.9, tom=1.03, pressa=.92, treme=.35), triste=dict(melodia=1.35, tom=.95, pressa=.88, treme=.30, forca=.8),
    medo=dict(melodia=1.5, tom=1.05, pressa=1.04, treme=.55, forca=.7), cochicho=dict(melodia=1.4, tom=.98, forca=.6), feliz=dict(melodia=1.8, tom=1.08, pressa=1.08, forca=1.05), seco=dict(melodia=1.1, tom=.96, pressa=1.06), bravo=dict(melodia=1.6, tom=1.02, pressa=1.05, forca=1.15), malandro=dict(melodia=1.8, tom=.98, pressa=.95))
CENA = dict(
    Bandit='n drama drama bravo cochicho drama seco bravo seco n bravo feliz n n n seco triste n n n feliz medo grito drama feliz triste',
    Chonky='grito drama triste feliz triste feliz n drama drama drama feliz drama feliz seco cochicho cochicho grito drama feliz',
    Sneaky='malandro malandro malandro malandro seco malandro malandro seco feliz malandro malandro seco malandro medo malandro grito bravo triste',
    Sparky='n triste drama medo feliz medo cochicho drama medo medo medo cochicho medo grito triste triste')
# inicio e fim de cada fala, em segundos, na ordem do roteiro
CORTES = dict(
    Bandit=[(1.8, 5.4), (6.7, 9.4), (11.9, 12.3), (14.0, 14.95), (16.0, 17.8), (20.8, 26.4), (27.9, 28.65), (29.7, 30.95), (32.8, 33.35), (34.8, 39.5), (41.1, 44.8), (45.9, 46.65), (48.6, 49.95), (52.2, 52.8), (54.7, 56.45), (59.3, 59.65), (61.5, 63.9), (66.2, 66.85), (67.8, 68.35), (69.5, 70.5), (72.7, 73.1), (74.3, 76.7), (78.3, 79.0), (80.3, 82.4), (84.1, 84.9), (85.8, 86.85)],
    Chonky=[(2.4, 3.95), (5.2, 7.55), (8.2, 11.7), (14.1, 16.4), (19.2, 20.6), (23.1, 24.15), (26.2, 27.6), (30.3, 32.2), (35.1, 36.0), (40.0, 40.55), (44.4, 48.65), (50.5, 53.35), (55.1, 56.3), (58.5, 59.05), (61.9, 62.5), (65.8, 68.6), (70.3, 71.7), (73.4, 76.4), (78.0, 79.1)],
    Sneaky=[(3.7, 5.95), (7.9, 8.3), (10.2, 10.95), (13.9, 15.4), (17.7, 18.15), (19.8, 24.2), (26.4, 27.05), (29.0, 30.0), (31.7, 34.6), (35.8, 38.5), (40.4, 42.05), (44.1, 44.95), (46.8, 50.25), (51.9, 53.15), (56.6, 58.05), (59.0, 59.75), (61.2, 62.35), (64.1, 65.85)],
    Sparky=[(.6, 2.2), (3.4, 5.95), (7.3, 9.65), (11.0, 14.6), (15.8, 19.7), (22.5, 24.2), (25.7, 26.25), (28.0, 30.45), (31.8, 34.4), (35.8, 36.15), (37.8, 39.3), (41.1, 42.4), (44.4, 45.5), (46.6, 49.05), (51.0, 52.6), (54.5, 56.0)])
FQ = np.array([100, 200, 315, 500, 800, 1250, 2000, 3150, 5000, 8000, 12000]); ALVO = np.array([-8, 0, 0, 0, -5, -9, -12, -14.5, -17, -20, -25.])   # espectro medio de fala clara
def ff(x, af):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', af, '-ar', str(SR), '-f', 'f32le', '-'], input=x.astype('<f4').tobytes(), capture_output=True)
    if r.returncode: raise SystemExit(r.stderr.decode()[-400:])
    return np.frombuffer(r.stdout, '<f4').astype(float)
def ltas(x):
    m = 4096; w = np.hanning(m); f = np.arange(m//2+1)*SR/m; Q = np.array([np.abs(np.fft.rfft(x[i:i+m]*w))**2 for i in range(0, len(x)-m, m//2)]); e = Q.sum(1); P = Q[e > np.quantile(e, .6)].mean(0)
    return np.array([10*np.log10(P[(f >= c/1.25) & (f < c*1.25)].mean()+1e-20) for c in FQ])
def equaliza(x):                                         # desfaz o abafado do microfone, no maximo 14 dB
    d = ALVO-ltas(x); d = np.clip(d-np.interp(700, FQ, d), -10, 14); F = np.fft.rfftfreq(len(x), 1/SR); return np.fft.irfft(np.fft.rfft(x)*10**(np.interp(np.log(np.maximum(F, 60)), np.log(FQ), d)/20), len(x))
def aperta(x, maior=.17):                                # pausa dentro da fala encolhe: no filme cada frase tem hora
    q = V.rms(x, 40) < .02*np.abs(x).max(); d = np.diff(np.r_[0, q.astype(int), 0]); fica = np.ones(len(x), bool)
    for a, b in zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)):
        if a > 0 and b < len(x) and b-a > maior*SR: fica[a+int(maior/2*SR):b-int(maior/2*SR)] = False
    return x[fica]
def veste(x, quem, clima='n', rabo=False):
    g = GENTE[quem]; c = CLIMA[clima]; tom = g['tom']*c.get('tom', 1); pr = g['pressa']*c.get('pressa', 1); k = int(.02*SR); x = aperta(x); x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k); x = np.r_[x/np.abs(x).max()*.7, np.zeros(int(.15*SR))]
    f = V.altura(x); vivo = f > 0; m = np.zeros(len(f))                                                                                         # curva de entonacao em oitavas ao redor do meio, sem pulos
    if vivo.sum() > 8: q = np.arange(len(f)); m = np.interp(q, q[vivo], np.log2(f[vivo]/np.median(f[vivo]))); j = np.hanning(15); m = np.convolve(np.pad(m, 7, 'edge'), j/j.sum(), 'valid')
    t = np.arange(len(m))*.01; curva = np.clip((c['melodia']-1)*np.clip(m, -.6, .6), -.42, .42)+c.get('treme', 0)/12*np.sin(2*np.pi*6.2*t); r = tom/g['garganta']*2**curva
    with tempfile.NamedTemporaryFile('w', suffix='.txt', delete=False) as a: a.write('\n'.join('%.4f rubberband pitch %.4f;' % (u/g['garganta'], v) for u, v in zip(t[::2], r[::2])))
    y = ff(x, 'asetrate=%d,aresample=%d,asetnsamples=n=512:p=0,asendcmd=f=%s,rubberband=tempo=%.4f:pitch=%.4f:formant=preserved:pitchq=consistency:transients=smooth:window=short' % (round(SR*g['garganta']), SR, a.name, pr/g['garganta'], r[0])); os.unlink(a.name)
    y = ff(y, 'highpass=f=110,'+g['eq']+',acompressor=threshold=-20dB:ratio=2:attack=10:release=140:makeup=1.5'); y *= .8/np.abs(y).max()
    vivo = np.flatnonzero(V.rms(y, 25) > .02); y = np.r_[y[max(0, vivo[0]-int(.02*SR)):vivo[-1]], np.zeros(int(.03*SR))]
    if rabo: V.S.r = np.random.default_rng(3); q = V.M.bicho({**V.GENTE[quem]['p'], 'f0': g['f0']}, g['rabo']); y = np.r_[y, q/np.abs(q).max()*.2]
    e = np.sqrt((y[np.abs(y) > .02]**2).mean()); y = y*.13*c.get('forca', 1)/e; pico = np.abs(y); teto = .75; ganho = np.minimum(1, teto/np.maximum(np.maximum.reduce([np.roll(pico, d) for d in range(-220, 221, 20)]), 1e-6)); j = np.hanning(441); return np.clip(y*np.convolve(ganho, j/j.sum(), 'same'), -.9, .9)   # abaixa o pico em vez de esmagar: grito nao estoura
def falas(x, quem): e = equaliza(x); return [veste(e[max(0, int((a-.08)*SR)):int((b+.14)*SR)], quem, c, i % 5 == 3) for i, ((a, b), c) in enumerate(zip(CORTES[quem], CENA[quem].split()))]
assert all(len(CORTES[q]) == len(CENA[q].split()) for q in GENTE)
if __name__ == '__main__':
    if len(sys.argv) != 3: raise SystemExit(__doc__)
    for q in GENTE:
        for i, y in enumerate(falas(V.le(os.path.join(sys.argv[1], q+'.wav')), q)): V.grava(os.path.join(sys.argv[2], 'Fala%s%02d.wav' % (q, i+1)), y)
        print(q, len(CORTES[q]))
