# vetoriza a logo da arte do Gabriel: mascara suave em 4x, cor chapada com textura de pincel
"""python3 logo.py arte_do_gabriel.jpg pasta_de_saida"""
import sys
import numpy as np, cv2
S=sys.argv[2]
im=cv2.imread(sys.argv[1]).astype(np.float32)/255
def recorta(x0,y0,x1,y1,k):
    c=im[y0:y1,x0:x1]; return np.clip(cv2.resize(c,None,fx=k,fy=k,interpolation=cv2.INTER_LANCZOS4),0,1)
K=5
c=cv2.GaussianBlur(recorta(322,872,762,1082,K),(0,0),1.6); b,g,r=c[...,0],c[...,1],c[...,2]
w=np.minimum(np.minimum(r,g),b)                                   # branco
v=r-np.maximum(g,b)                                               # vermelho
mw=np.clip((w-.50)*9+.5,0,1)*(np.abs(r-b)<.22); mr=np.clip((v-.30)*9+.5,0,1)
H,W=w.shape
yy,xx=np.mgrid[0:H,0:W]
# so o que e logo: joga fora o poste (canto esquerdo) e o guaxinim (canto de baixo)
fora=np.zeros((H,W),bool); fora|=(xx<14*K)&(yy<60*K); fora|=(yy>168*K)&(xx<48*K); fora|=(yy>177*K)&(xx<105*K); fora|=(yy>196*K)
mw[fora]=0; mr[fora]=0
def limpa(m,mini):
    n,l,s,_=cv2.connectedComponentsWithStats((m>.35).astype(np.uint8)); ok=np.zeros(n,bool); ok[1:]=s[1:,4]>=mini; return m*cv2.dilate(ok[l].astype(np.uint8),np.ones((5,5)))
mw=limpa(mw,60); mr=limpa(mr,60)
rng=np.random.default_rng(3); gr=cv2.GaussianBlur(rng.normal(size=(H,W)).astype(np.float32),(0,0),sigmaX=14,sigmaY=2); gr/=gr.std()
bra=np.float32([.93,.95,.96]); ver=np.float32([.105,.13,.86]) # bgr
a=np.maximum(mw,mr); cor=(bra*mw[...,None]+ver*mr[...,None])/np.maximum(mw+mr,1e-4)[...,None]; cor*=(1+.012*gr[...,None])
P=90; pad=lambda m:cv2.copyMakeBorder(m,P,P,P,P,cv2.BORDER_CONSTANT,value=0)
a=pad(a.astype(np.float32)); cor=np.dstack([pad(cor[...,i].astype(np.float32)) for i in range(3)])
# sombra preta embaixo, como na arte: garante leitura em qualquer fundo
s=cv2.dilate((a>.3).astype(np.float32),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(61,61))); s=cv2.GaussianBlur(s,(0,0),22)*.86
A=a+s*(1-a); C=cor*a[...,None]/np.maximum(A,1e-4)[...,None]
o=np.dstack([np.clip(C,0,1),A]); cv2.imwrite(S+'/MenuLogo.png',(o*255+.5).astype(np.uint8)); print(o.shape)
c=cv2.GaussianBlur(recorta(24,880,150,922,6),(0,0),1.6); w=np.clip((c.min(-1)-.5)*8+.5,0,1); t=np.clip((c[...,2]-c[...,1]-.25)*9+.5,0,1)
o=np.dstack([np.full_like(w,.96)*(1-t)+.1*t,np.full_like(w,.96)*(1-t)+.12*t,np.full_like(w,.97)*(1-t)+.85*t,np.maximum(w,t)]); cv2.imwrite(S+'/MenuGateon.png',(o*255).astype(np.uint8)); print(o.shape)
