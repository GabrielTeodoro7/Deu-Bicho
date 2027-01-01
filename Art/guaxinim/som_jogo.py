"""Sons do jogo, sintetizados (sem amostras de terceiros).  python3 som_jogo.py pasta"""
import numpy as np, sys, wave
from scipy.signal import butter, sosfilt
SR = 44100; r = np.random.default_rng(9); T_ = lambda s: np.arange(int(SR*s))/SR
bp = lambda x, a, b: sosfilt(butter(2, [a, b], 'band', fs=SR, output='sos'), x)
def laco(x, s=1.):                                 # emenda o fim no comeco para repetir sem clique
    k = int(s*SR); w = np.linspace(0, 1, k); y = x[:-k].copy(); y[:k] = y[:k]*np.sqrt(w)+x[-k:]*np.sqrt(1-w); return y
def salva(nome, x, g): x = x/np.abs(x).max()*g; w = wave.open('%s/%s.wav' % (sys.argv[1], nome), 'wb'); w.setparams((1, 2, SR, 0, 'NONE', '')); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
def bumbo(t, f=42): return np.sin(2*np.pi*(f*t+3*(1-np.exp(-t*20))))*np.exp(-t*9)
def poe(x, em, y, g=1.): i = int(em*SR); k = min(len(y), len(x)-i); x[i:i+k] += y[:k]*g
t = T_(17); x = .5*np.sin(2*np.pi*50*t)*(.7+.3*np.sin(2*np.pi*.11*t))+.3*np.sin(2*np.pi*53.1*t)+bp(r.normal(size=len(t)), 70, 220)*.9+bp(r.normal(size=len(t)), 3000, 5000)*.05*(np.sin(2*np.pi*120*t) > .6)
for em in (3.1, 7.7, 11.2, 14.6): q = T_(1.4); poe(x, em, np.sin(2*np.pi*r.uniform(300, 520)*q*(1+.02*np.sin(2*np.pi*5*q)))*np.exp(-q*5)+bp(r.normal(size=len(q)), 400, 2200)*np.exp(-q*30), .35)
salva('Ambiente', laco(x), .5)
t = T_(5); x = bp(r.normal(size=len(t)), 40, 120)*1.2
for b in np.arange(0, 5, .5): poe(x, b, bumbo(T_(.4)), 1.5); poe(x, b+.16, bumbo(T_(.4), 36), 1.)
for d in (1, 1.059, 1.414): x += .1*np.sin(2*np.pi*740*d*t+3*np.sin(2*np.pi*6*t))*(.6+.4*np.sin(2*np.pi*2*t))
salva('Perseguicao', laco(x), .8)
t = T_(1.5); f = 340+560*np.clip(t/.18, 0, 1)+70*np.sin(2*np.pi*31*t)+np.cumsum(r.normal(size=len(t)))*.12; p = 2*np.pi*np.cumsum(f)/SR; x = np.tanh(sum(np.sin(p*h+h)/h**.6 for h in (1, 1.51, 2, 2.97, 4.1, 5.3))*1.4+bp(r.normal(size=len(t)), 900, 5000)*1.6)*np.interp(t, [0, .04, .9, 1.5], [.2, 1, .9, 0]); salva('Grito', x, .95)
t = T_(.18); salva('Passo', bumbo(t, 70)*.8+bp(r.normal(size=len(t)), 300, 1800)*np.exp(-t*45), .5)
t = T_(.35); salva('Pega', np.sin(2*np.pi*(520+900*t)*t)*np.exp(-t*10)+bp(r.normal(size=len(t)), 2000, 6000)*np.exp(-t*25)*.5, .5)
t = T_(.45); salva('Baque', bumbo(t, 95)*.9+bp(r.normal(size=len(t)), 150, 900)*np.exp(-t*22), .8)
t = T_(.9); salva('Lata', sum(np.sin(2*np.pi*k*t)*np.exp(-t*(7+k/420))/(1+i*.4) for i, k in enumerate((610, 1430, 2270, 3190, 4710)))+bp(r.normal(size=len(t)), 1500, 7000)*np.exp(-t*40)*1.5, .75)
t = T_(4); x = bp(r.normal(size=len(t)), 250, 1500)*np.clip(np.sin(2*np.pi*t/2), 0, 1)**2+.45*bp(r.normal(size=len(t)), 120, 700)*np.clip(-np.sin(2*np.pi*t/2), 0, 1)**1.5*(1+np.sin(2*np.pi*27*t)); salva('Respiro', laco(x, .4), .7)
t = T_(1.6); x = np.zeros(len(t))
for em, f in ((0, 659.3), (.32, 523.3), (.64, 587.3)): q = T_(.9); poe(x, em, (np.sin(2*np.pi*f*q)+.35*np.sin(2*np.pi*f*2.01*q))*np.exp(-q*4.5))
x = bp(np.tanh(x*2.2), 420, 3200)+.03*bp(r.normal(size=len(t)), 800, 3000); salva('Chamada', x, .7)   # alto-falante rachado
# assobio do Acougueiro: valsa menor composta para o jogo, abafada pelo papel, com sopro e respiro no fim da frase
t = T_(14.4); f = np.zeros(len(t)); g = np.zeros(len(t)); em = 0.
for nota, dur in ((69, .6), (72, .3), (71, .3), (69, .6), (64, 1.2), (None, .6), (69, .6), (72, .3), (74, .3), (76, 1.2), (74, .6), (None, .6), (77, .6), (76, .3), (74, .3), (72, .6), (71, 1.2), (None, .6), (68, .6), (69, .3), (71, .3), (69, 1.8), (None, 1.2)):
    i, j = int(em*SR), int((em+dur)*SR); q = np.arange(j-i)/SR
    if nota: f[i:j] = 440*2**((nota+12-69)/12)*(1-.035*np.exp(-q*22)); g[i:j] = np.clip(q/.05, 0, 1)*np.clip((dur-q)/.09, 0, 1)
    else: f[i:j] = f[i-1]
    em += dur
f = sosfilt(butter(1, 14, 'low', fs=SR, output='sos'), f)*(1+.007*np.sin(2*np.pi*5.3*t)+.003*sosfilt(butter(1, 3, 'low', fs=SR, output='sos'), r.normal(size=len(t)))*20); p = 2*np.pi*np.cumsum(f)/SR; ar = bp(r.normal(size=len(t)), 900, 2600)
x = g*(np.sin(p)+.10*np.sin(2*p)+.20*ar); eco = np.zeros(len(t)); [np.add(eco, np.roll(x, int(d*SR))*k, out=eco) for d, k in ((.083, .30), (.151, .22), (.263, .15), (.41, .09))]; salva('Assobio', sosfilt(butter(2, 2600, 'low', fs=SR, output='sos'), x+eco), .55)
t = T_(.55); e = np.interp(t, [0, .06, .34, .55], [0, 1, .7, 0]); x = bp(r.normal(size=len(t)), 260, 1300)*(.6+.4*np.sin(2*np.pi*(34-22*t)*t))+.35*bp(r.normal(size=len(t)), 2200, 5200)*(np.sin(2*np.pi*61*t) > .3); salva('Arrasto', x*e, .6)   # bota molhada raspando no piso
