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
