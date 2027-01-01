import cv2,numpy as np,subprocess,sys
V='/mnt/user-data/uploads/Deu_Bicho_V3-1_1.mp4';M='/mnt/user-data/outputs/DeuBicho/Modelos/';F=48;W,H=1920,1080
SEG=[(0,3967),(5582,5737),(3967,4686),(5016,5512),(4686,4990)]
TAIL,TIT=int(3.4*F),int(5.4*F)
N=sum(b-a for a,b in SEG); T0=N/F
prova=[float(x) for x in sys.argv[1:]]      # sem argumento: filme inteiro
def curva(g,s): return np.clip(((np.arange(256)/255)**g)*255*s,0,255).astype(np.uint8)
dentro,fora=curva(1.0,1.0),curva(1.1,1.0)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); d=np.hypot((xx-W/2)/W,(yy-H/2)/H)
vin=cv2.merge([np.clip(255*(1-.42*np.clip(d-.42,0,1)**1.3*2),0,255).astype(np.uint8)]*3)
rng=np.random.default_rng(7); graos=[cv2.merge([cv2.GaussianBlur(rng.normal(8,5,(H,W)).clip(0,30).astype(np.uint8),(3,3),0)]*3) for _ in range(6)]; meio=np.full((H,W,3),8,np.uint8)
def acaba(i,lut,k):
    i=cv2.resize(i,(W,H),interpolation=cv2.INTER_CUBIC) if i.shape[0]!=H else i
    i=cv2.addWeighted(i,1.35,cv2.GaussianBlur(i,(0,0),1.6),-.35,0)
    i=cv2.multiply(cv2.LUT(i,lut),vin,scale=1/255)
    return cv2.subtract(cv2.add(i,graos[k*5%6]),meio)
cap=cv2.VideoCapture(V)
def ler(f):
    if int(cap.get(cv2.CAP_PROP_POS_FRAMES))!=f: cap.set(cv2.CAP_PROP_POS_FRAMES,f)
    return cap.read()[1]
fim=None
def olho(i,x,y,r,f):
    g=np.zeros((H//4,W//4),np.float32); cv2.ellipse(g,(int(x/4),int(y/4)),(max(1,int(r/4*1.25)),max(1,int(r/4*f))),0,0,360,1,-1,cv2.LINE_AA)
    halo=cv2.GaussianBlur(g,(0,0),r/4*2.4)*1.6; nuc=cv2.GaussianBlur(g,(0,0),.7)
    return halo,nuc
def cauda(k):
    global fim
    if fim is None: fim=[ler(f) for f in range(4990,4998)]
    t=k/F; u=min(6.99,t/3.4*7); j=int(u); i=cv2.addWeighted(fim[j],1-(u-j),fim[j+1],u-j,0)
    i=cv2.resize(i,(W,H),interpolation=cv2.INTER_CUBIC); i=cv2.convertScaleAbs(i,alpha=1.0+t*.35)
    a=np.clip((t-1.0)/.7,0,1)*(0 if 1.95<t<2.05 or t>2.75 else 1); ab=.75 if t<2.05 else .5
    if a>0:
        ly=300-6*np.sin(t*1.3)
        for x in (W/2-37,W/2+37):
            h,n=olho(i,x,ly,11,ab); c=np.dstack([h*70+n*225,h*62+n*230,h*40+n*205])*a
            i=cv2.add(i,cv2.resize(np.clip(c,0,255).astype(np.uint8),(W,H)))
    if t>2.75: i=cv2.convertScaleAbs(i,alpha=max(0,1-(t-2.75)*9))
    return i
logo=cv2.imread(M+'MenuLogo.png',-1); L=860; logo=cv2.resize(logo,(L,L),interpolation=cv2.INTER_AREA).astype(np.float32); la=logo[...,3:]/255
def titulo(k):
    t=k/F; i=np.zeros((H,W,3),np.float32); p=1+.018*t/5.4; a=np.clip((t-.04)/.10,0,1)*np.clip((5.3-t)/.7,0,1)
    if .28<t<.36 or .52<t<.56: a*=.25                      # dois tropecos da lampada, como o letreiro
    s=int(L*p); lo=cv2.resize(logo,(s,s)); al=cv2.resize(la,(s,s))[...,None] if la.ndim==3 else la; y,x=(H-s)//2,(W-s)//2
    g=np.zeros((H//8,W//8),np.float32); cv2.ellipse(g,(W//16,H//16),(62,34),0,0,360,1,-1); g=cv2.resize(cv2.GaussianBlur(g,(0,0),16),(W,H)); i[...,2]=g*60*a; i[...,0]=g*8*a
    y0,x0=max(y,0),max(x,0); lo=lo[y0-y:y0-y+min(H,s),:];al=al[y0-y:y0-y+min(H,s),:]
    r=i[y0:y0+lo.shape[0],x0:x0+s]; r[:]=r*(1-al*a)+lo[...,:3]*al*a
    return np.clip(i,0,255).astype(np.uint8)
def quadro(k):
    if k<N:
        r=k
        for n,(a,b) in enumerate(SEG):
            if r<b-a: return acaba(ler(a+r),dentro if a==0 and a+r<3300 else fora,k)
            r-=b-a
    if k<N+TAIL: return acaba(cauda(k-N),fora,k)
    return cv2.subtract(cv2.add(titulo(k-N-TAIL),graos[k*5%6]),meio)
if __name__=='__main__':
    print('T0',T0,'total',(N+TAIL+TIT)/F)
    if prova:
        for t in prova: cv2.imwrite('p_%.2f.jpg'%t,cv2.resize(quadro(int(t*F)),(960,540),interpolation=cv2.INTER_AREA))
    else:
        o=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','v.mp4'],stdin=subprocess.PIPE)
        for k in range(N+TAIL+TIT): o.stdin.write(cv2.cvtColor(quadro(k),cv2.COLOR_BGR2RGB).tobytes())
        o.stdin.close(); o.wait()
