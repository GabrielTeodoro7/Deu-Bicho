"""Trilha sintetizada do susto (sem amostras de terceiros).  python3 som.py saida.wav"""
import numpy as np, sys, wave
from scipy.signal import butter, sosfilt
SR = 44100; T = 90/12+.6; n = int(SR*T); t = np.arange(n)/SR; r = np.random.default_rng(6); mix = np.zeros(n)
bp = lambda x, a, b, o=2: sosfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), x)
def poe(x, em, g=1.):
    i = int(em*SR); k = min(len(x), n-i); mix[i:i+k] += x[:k]*g
rampa = np.interp(t, [0, 1.1, 1.17, 4.2, 5.6, 5.7, 5.95, 7.3, 7.42, T], [.25, .3, .4, .6, .85, .02, .02, 1.3, 0, 0])
mix += rampa*(.16*np.sin(2*np.pi*36*t+2*np.sin(2*np.pi*.4*t))+.1*np.sin(2*np.pi*38.7*t)+bp(r.normal(size=n), 60, 180)*.35)
mix += rampa*bp(r.normal(size=n), 90, 130, 3)*.2*(1+np.sign(np.sin(2*np.pi*60*t)))*(np.random.default_rng(1).random(n//2205+1) > .3)[np.arange(n)//2205]     # lampada
sob = np.interp(t, [0, 1.2, 5.6, 5.65, T], [0, .02, .13, 0, 0]); f0 = 620+90*np.sin(2*np.pi*.13*t)
for d in (1, 1.059, 1.414, 1.498): mix += sob*np.sin(2*np.pi*np.cumsum(f0*d*(1+.004*np.sin(2*np.pi*(5+d)*t)))/SR)*.35
def estalo(k=9, dur=.22):
    x = np.zeros(int(SR*(dur+.08)))
    for _ in range(k): i = int(r.random()*dur*SR); m = int(SR*r.uniform(.004, .02)); x[i:i+m] += r.normal(size=m)*np.exp(-np.arange(m)/m*5)*r.uniform(.4, 1)
    return bp(x, 350, 4200)*2.2
for q, k, g in ((14, 7, 1.), (31, 5, .5), (34, 8, .8), (40, 5, .5), (45, 12, 1.), (51, 9, .9), (54, 14, 1.2), (73, 14, 1.2), (78, 6, .7)): poe(estalo(k), q/12, g)
def respira(d, f=1.): m = int(SR*d); e = np.sin(np.pi*np.linspace(0, 1, m))**1.5; x = r.normal(size=m); g = .6+.4*np.sign(np.sin(2*np.pi*np.cumsum(np.linspace(23, 31, m)*f)/SR)); return (bp(x, 280, 900)+.6*bp(x, 1300, 2600))*e*g
for em, d, g in ((.1, 1., .35), (1.5, 1.1, .4), (2.9, 1., .5), (4.75, .95, 1.), (5.72, .35, .9)): poe(respira(d), em, g)
for q in range(58, 67): poe(bp(r.normal(size=1400)*np.exp(-np.arange(1400)/260), 600, 3000), q/12+r.random()*.05, .5)                                   # unhas nos dentes
def grito(d):
    m = int(SR*d); q = np.arange(m)/SR; f = 340+520*np.clip(q/.2, 0, 1)+60*np.sin(2*np.pi*31*q)+np.cumsum(r.normal(size=m))*.12; fs = 2*np.pi*np.cumsum(f)/SR; x = sum(np.sin(fs*h+h)/h**.6 for h in (1, 1.51, 2, 2.97, 4.1, 5.3)); x = np.tanh(x*1.4+bp(r.normal(size=m), 900, 5000)*1.6); return x*np.interp(q, [0, .05, .3, d-.01, d], [.1, .45, 1, 1, 0])
poe(grito(7.42-6.62), 6.62, .75); b = np.arange(int(.9*SR))/SR
for em, g in ((14/12, .5), (72/12, .9), (81/12, .9)): poe(np.sin(2*np.pi*(38+50*np.exp(-b*18))*np.maximum(b, 0))*np.exp(-b*5), em, g)
x = np.tanh(mix*1.25); x[int(7.42*SR):] *= np.exp(-np.arange(n-int(7.42*SR))/900); x = x/np.abs(x).max()*.93
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
