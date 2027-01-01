"""Corta as gravacoes do autor ja com o timbre trocado (Saved/Vozes no PC, fora do Git) em Fala*.wav, agudas e no mesmo volume.
python3 trocadas.py pasta_com_mp3 cortes.json pasta_de_saida"""
import sys, json, subprocess, os, wave
import numpy as np
SR = 44100
GENTE = dict(Bandit=1.21, Chonky=1.25, Sneaky=1.13, Sparky=1.38)   # so toca mais rapido: tom, garganta e pressa sobem juntos, sem esticar o som (esticar e o que gaguejava)
def ff(x, af, ent=()):
    e = ['-i', ent] if len(ent) else ['-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-']
    r = subprocess.run(['ffmpeg', '-v', 'error', *e, '-af', af, '-ar', str(SR), '-ac', '1', '-f', 'f32le', '-'], input=None if len(ent) else x.astype('<f4').tobytes(), capture_output=True)
    if r.returncode: sys.exit(r.stderr.decode()[-400:])
    return np.frombuffer(r.stdout, '<f4').astype(float)
def agudo(x, q):                                   # o silencio em volta evita que o filtro coma a primeira silaba
    g = GENTE[q]; z = np.zeros(SR//4)
    y = ff(np.r_[z, x, z], 'highpass=f=110,asetrate=%d,aresample=%d,treble=g=-2:f=9000' % (round(SR*g), SR))
    k = np.flatnonzero(np.sqrt(np.convolve(y*y, np.ones(441)/441, 'same')) > .007*np.abs(y).max()); y = y[max(0, k[0]-1300):k[-1]+3000].copy(); n = 400; y[:n] *= np.linspace(0, 1, n); y[-1800:] *= np.linspace(1, 0, 1800)
    e = np.sqrt(np.convolve(y*y, np.ones(2205)/2205, 'same')); y *= .15/np.sqrt((y[e > .25*e.max()]**2).mean())
    return ff(y, 'alimiter=limit=0.85:attack=4:release=60:level=disabled')     # segura o pico sem esmagar
def grava(f, y):
    assert np.abs(y).max() < .95, f
    with wave.open(f, 'wb') as w: w.setparams((1, 2, SR, 0, 'NONE', '')); w.writeframes((y*32767).astype('<i2').tobytes())
if __name__ == '__main__':
    de, cortes, para = sys.argv[1:4]; os.makedirs(para, exist_ok=True)
    for q, L in json.load(open(cortes)).items():
        x = ff(None, 'volume=-7dB', os.path.join(de, q+'.mp3'))      # a troca sai acima do teto: abaixa antes de virar inteiro
        for i, (a, b) in enumerate(L, 1): grava(os.path.join(para, 'Fala%s%02d.wav' % (q, i)), agudo(x[max(0, int((a-.04)*SR)):int((b+.1)*SR)], q))
