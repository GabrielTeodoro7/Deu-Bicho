# O cupom fiscal do canto da tela: papel termico amassado, picotado em cima. So numpy e PIL. Uso: python3 cupom.py <pasta>
import sys, numpy as np
from PIL import Image, ImageFilter
W, H = 472, 800
r = np.random.default_rng(96)
def suave(cel):   # ruido de valor, liso
    g = Image.fromarray((r.random((H//cel+2, W//cel+2))*255).astype('uint8')); return np.asarray(g.resize((W, H), Image.BICUBIC), float)/255
dobra = np.zeros((H, W)); y, x = np.mgrid[0:H, 0:W]
for _ in range(26):   # vincos: cada um e um plano que quebra a luz de um lado
    a = r.uniform(0, np.pi); d = (x-r.uniform(0, W))*np.cos(a)+(y-r.uniform(0, H))*np.sin(a); dobra += r.uniform(-.05, .05)*np.tanh(d/r.uniform(2, 9))*np.exp(-(d/r.uniform(60, 180))**2)
luz = .9+dobra+.06*(suave(90)-.5)+.05*(suave(12)-.5)+.03*(r.random((H, W))-.5)
luz *= 1-.18*np.exp(-x/9)-.18*np.exp(-(W-1-x)/9)
cor = np.clip(luz[..., None]*np.array([246, 240, 222]), 0, 255)
dente = 7+6*np.abs((x/11) % 2-1)+2*suave(40)   # serrilha da impressora
lado = 3+3*suave(30)
alfa = np.clip((y-dente)*1.2, 0, 1)*np.clip((x-lado)*1.2, 0, 1)*np.clip((W-1-x-lado)*1.2, 0, 1)
im = Image.fromarray(np.dstack([cor, alfa*255]).astype('uint8'), 'RGBA')
im.save(sys.argv[1]+'/MenuCupom.png')
